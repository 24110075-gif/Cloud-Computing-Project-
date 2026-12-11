# TÀI LIỆU THIẾT KẾ HỆ THỐNG & KIẾN THỨC AWS (TUẦN 1)

**Dự án:** Medical Appointment Scheduling System for a Clinic  
**Môn học:** Cloud Computing (Đợt 2) – HK1 2026–2027 | **GVHD:** Huỳnh Xuân Phụng  
**Thành viên:** Ca Ngọc Tân (TV1) & Phạm Phước Anh (TV2)  
**Tài khoản Learner Lab:** `0654-9484-4228` (Phạm Phước Anh) & `8517-2546-9257` (Ca Ngọc Tân) | **Region:** `us-east-1`

---

## 1. AWS Knowledge Summary & Permission Checklist

### 1.1. Tổng hợp kiến thức dịch vụ AWS (ACF, ACD, ALPCWAB, ALPMCPB)

| Dịch vụ AWS | Chức năng chính | Vai trò trong dự án | Lý do lựa chọn |
|---|---|---|---|
| **IAM (`LabRole`)** | Phân quyền giữa các dịch vụ AWS | Role thực thi cho Lambda, API Gateway, EventBridge, CloudFormation | Tuân thủ quy định Learner Lab (không tạo IAM User/Role mới) |
| **Amazon S3** | Object Storage, Static Hosting, Versioning | Host Booking Web Page (public) & lưu dữ liệu/export mô phỏng (private + Versioning + KMS) | Chi phí thấp, độ bền cao, hỗ trợ DR qua Versioning |
| **API Gateway (HTTP API)** | Quản lý & định tuyến REST/HTTP API | Tiếp nhận request từ web đặt lịch chuyển vào Lambda | Serverless, tự scale, hỗ trợ CORS |
| **AWS Lambda** | Serverless Compute | Xử lý nghiệp vụ (`/health`, `/doctors`, `/slots`, `/appointments`, `reminder`) | Tách nhỏ theo microservice-style, trả phí theo lần gọi |
| **Amazon DynamoDB** | NoSQL key-value/document độ trễ thấp | Lưu `Doctors`, `Slots`, `Appointments`; chống double booking bằng `TransactWriteItems` | Đảm bảo tính nguyên tử, hỗ trợ `PAY_PER_REQUEST` & PITR |
| **EventBridge Scheduler** | Lập lịch kích hoạt theo thời gian | Kích hoạt Lambda/SNS gửi nhắc lịch khám | Không cần server chạy nền |
| **Amazon SNS** | Pub/Sub Messaging | Gửi thông báo xác nhận/nhắc lịch & cảnh báo vận hành | Nhẹ, tách biệt tầng thông báo |
| **AWS KMS** | Quản lý khóa mã hóa | Mã hóa dữ liệu bệnh nhân mô phỏng (DynamoDB & S3) | Đáp ứng bảo mật dữ liệu y tế mô phỏng |
| **Amazon CloudWatch** | Logs, Metrics, Alarms & Dashboard | Giám sát Lambda errors/throttling, DynamoDB capacity, 1 Operations Dashboard | Phát hiện lỗi sớm khi vận hành & load test |
| **AWS SAM / CloudFormation** | Infrastructure as Code (IaC) | Quản lý môi trường `dev` / `prod` (dùng `LabRole`) + rollback | Triển khai đồng nhất, dễ dọn dẹp tài nguyên |

### 1.2. AWS Permission Checklist (Learner Lab – `us-east-1`)

| Dịch vụ / Quy định | Trạng thái | Lưu ý & Giới hạn thực tế |
|---|---|---|
| **Region** | Chỉ `us-east-1`, `us-west-2` | Đã chốt **`us-east-1`** |
| **IAM** | Dùng sẵn `LabRole` | Không tạo được IAM User/Role mới (chỉ tạo được service-linked role) |
| **Lambda** | Được phép (`LabRole`) | **Tối đa 10 concurrent execution environments** → có thể gây throttling khi load test 200 concurrent |
| **API Gateway, DynamoDB, S3, SNS, EventBridge, Backup, CloudFormation** | Được phép (`LabRole`) | Hoạt động bình thường trong `us-east-1` |
| **KMS** | Được phép (`LabRole`) | CMK tốn ~\$1/tháng → chỉ tạo khi test tích hợp |
| **CloudWatch & Budget** | Được phép | CloudTrail không bật được CW logging; Budget cập nhật mỗi **8–12 giờ** |

---

## 2. Phân tích nghiệp vụ & Sơ đồ luồng (Simulated Data Only)

### 2.1. Use Case chính
- **Bệnh nhân (Patient):** Xem danh sách bác sĩ, kiểm tra khung giờ trống (`AVAILABLE`), đặt lịch khám, xem chi tiết lịch hẹn, hủy lịch hẹn, nhận thông báo xác nhận/nhắc lịch.
- **Hệ thống / Quản trị (Admin/System):** Quản lý lịch bác sĩ/slot, gửi nhắc lịch tự động qua EventBridge + SNS, kiểm tra `/health` và giám sát qua CloudWatch.

### 2.2. Luồng đặt lịch & Chống Double Booking (Booking Flow)

```mermaid
sequenceDiagram
    actor Patient
    participant Web as S3 Booking Web Page
    participant API as API Gateway (HTTP API)
    participant Lambda as Appointments Lambda
    participant DDB as DynamoDB (ClinicTable)
    participant SNS as Amazon SNS

    Patient->>Web: Chọn bác sĩ, ngày, khung giờ
    Web->>API: POST /appointments
    API->>Lambda: Invoke create_appointment
    Lambda->>DDB: TransactWriteItems (Update Slot=BOOKED if AVAILABLE + Put Appointment)
    alt Slot còn trống (1 request thắng)
        DDB-->>Lambda: Transaction thành công
        Lambda->>SNS: Publish thông báo xác nhận
        Lambda-->>API: 201 Created (appointmentId, CONFIRMED)
        API-->>Web: Đặt lịch thành công
    else Slot đã bị đặt (199 requests còn lại)
        DDB-->>Lambda: TransactionCanceledException
        Lambda-->>API: 409 Conflict
        API-->>Web: Khung giờ đã có người đặt
    end
```

---

## 3. Kiến trúc tổng thể (Architecture Diagram)

```mermaid
flowchart LR
    User["Patient Browser"] --> S3Web["S3 Static Web Hosting<br/>(Public - No Patient PII)"]
    User --> APIGW["API Gateway<br/>(HTTP API: dev / prod)"]

    APIGW --> LHealth["Lambda: /health"]
    APIGW --> LDoc["Lambda: /doctors"]
    APIGW --> LSlot["Lambda: /slots"]
    APIGW --> LAppt["Lambda: /appointments"]

    LDoc --> DDB[("DynamoDB: clinic-appointments<br/>PK / SK / GSI1 + PITR")]
    LSlot --> DDB
    LAppt --> DDB

    LAppt --> SNS["Amazon SNS Topic"]
    EB["EventBridge Scheduler<br/>(LabRole)"] --> LRem["Lambda: reminder"]
    LRem --> DDB
    LRem --> SNS
    SNS --> PatientNotify["Simulated Notification<br/>(Email / SMS)"]

    KMS["AWS KMS"] -.->|"Encrypt Patient Data"| DDB
    KMS -.->|"SSE-KMS"| S3Data["S3 Patient Data Bucket<br/>(Private + Versioning)"]

    CW["CloudWatch<br/>(1 Dashboard + Alarms)"] -.->|"Monitor Errors/Throttle/Capacity"| LAppt
    CW -.-> DDB
```

### 3.2. Class Diagram

```mermaid
classDiagram
    class Doctor {
        +String doctorId
        +String name
        +String specialty
        +String workingHours
        +listDoctors()
    }

    class TimeSlot {
        +String doctorId
        +String date
        +String slotTime
        +String status
        +String appointmentId
        +listAvailableSlots()
        +lockSlot()
        +releaseSlot()
    }

    class Patient {
        +String patientName
        +String patientPhone
    }

    class Appointment {
        +String appointmentId
        +String doctorId
        +String date
        +String slot
        +String status
        +String createdAt
        +create()
        +cancel()
    }

    class AppointmentService {
        +createAppointment()
        +getAppointment()
        +cancelAppointment()
    }

    class NotificationService {
        +sendConfirmation()
        +sendReminder()
        +sendCancellation()
    }

    Doctor "1" --> "0..*" TimeSlot : has
    Patient "1" --> "0..*" Appointment : books
    TimeSlot "1" --> "0..1" Appointment : reserves
    AppointmentService ..> Appointment : manages
    AppointmentService ..> TimeSlot : TransactWriteItems
    AppointmentService ..> NotificationService : triggers SNS
```

---

## 4. Database & API Design

### 4.1. Database Design (Single-Table Design: `clinic-appointments-${Environment}`)
- **Billing Mode:** `PAY_PER_REQUEST` (On-Demand) | **Backup:** Point-in-Time Recovery (PITR) Enabled.
- **Khóa chính:** `PK` (Partition Key, String), `SK` (Sort Key, String).
- **GSI1:** `GSI1PK` (Partition Key, String, `ProjectionType: ALL`).

| Thực thể | `PK` | `SK` | `GSI1PK` | Thuộc tính chính |
|---|---|---|---|---|
| **Doctor** | `DOCTOR#<doctorId>` | `PROFILE` | `DOCTORS` | `name`, `specialty`, `workingHours` |
| **Time Slot** | `DOCTOR#<doctorId>#DATE#<YYYY-MM-DD>` | `SLOT#<HH:MM>` | — | `status` (`AVAILABLE`/`BOOKED`), `appointmentId`, `updatedAt` |
| **Appointment** | `APPT#<appointmentId>` | `METADATA` | `DATE#<YYYY-MM-DD>` | `appointmentId`, `doctorId`, `date`, `slot`, `patientName`, `patientPhone`, `status` (`CONFIRMED`/`CANCELLED`), `createdAt` |

### 4.2. Access Patterns & Cơ chế chống Double Booking
1. **Xem khung giờ trống theo bác sĩ & ngày:** `Query` theo `PK = DOCTOR#<id>#DATE#<date>` và `SK begins_with("SLOT#")`.
2. **Xem chi tiết lịch hẹn:** `GetItem` theo `PK = APPT#<id>`, `SK = METADATA`.
3. **Truy vấn lịch hẹn theo ngày (cho Reminder):** `Query` trên `GSI1` với `GSI1PK = DATE#<date>`.
4. **Đặt lịch nguyên tử (Atomic Conditional Write):** Dùng `TransactWriteItems` gồm 2 thao tác:
   - `Update` item Slot với `ConditionExpression: "#st = :avail"` (`:avail = "AVAILABLE"` → chuyển thành `"BOOKED"`).
   - `Put` item Appointment với `ConditionExpression: "attribute_not_exists(PK)"`.
5. **Chỉ số đo Load Test (dự kiến Tuần 4 – 200 concurrent requests vào cùng 1 slot):**
   - Thành công: `1` | Conflict (`409`): `199` | Double Booking: `0`
   - $\text{Conflict Rate} = \frac{199}{200} \times 100\% = 99.5\%$ | $\text{Double Booking Rate} = 0\%$

### 4.3. Danh sách REST API (HTTP API)

| Method | Path | Lambda Handler | Chức năng |
|---|---|---|---|
| `GET` | `/health` | `handlers.health.lambda_handler` | Health-check hệ thống & kết nối DynamoDB |
| `GET` | `/doctors` | `handlers.doctors.lambda_handler` | Lấy danh sách bác sĩ |
| `GET` | `/slots` | `handlers.slots.lambda_handler` | Lấy khung giờ khám theo bác sĩ/ngày |
| `POST` | `/appointments` | `handlers.appointments.lambda_handler` | Đặt lịch khám (trả `201` hoặc `409 Conflict`) |
| `GET` | `/appointments/{id}` | `handlers.appointments.lambda_handler` | Xem thông tin lịch hẹn |
| `DELETE` | `/appointments/{id}` | `handlers.appointments.lambda_handler` | Hủy lịch hẹn và mở lại slot |

---

## 5. Security, Monitoring, Disaster Recovery & Cost Estimate

### 5.1. Security Design (KMS & Phân tách S3)
- Chỉ sử dụng **dữ liệu mô phỏng (Simulated data only)**.
- **S3 Web Hosting:** Bucket công khai chỉ chứa static HTML/CSS/JS, **không** lưu thông tin bệnh nhân.
- **S3 Patient Data (`clinic-booking-24110075`):** Bucket riêng tư, bật **Versioning**, mã hóa **SSE-KMS**, gắn tag `Project=ClinicBooking`, `Owner=PhamPhuocAnh`.
- **DynamoDB:** Mã hóa dữ liệu bệnh nhân (`patientName`, `patientPhone`) bằng KMS.

### 5.2. Monitoring & Alerting Plan (Triển khai Tuần 3)
- Endpoint `GET /health` kiểm tra tình trạng API & bảng DynamoDB.
- **1 CloudWatch Operations Dashboard** duy nhất theo dõi toàn hệ thống.
- **CloudWatch Alarms:** Lambda Errors (`> 0`), Lambda Throttles (`> 0`), DynamoDB Consumed/Throttled Requests.

### 5.3. Disaster Recovery Plan (Triển khai Tuần 3–4)
- **DynamoDB:** Bật Automated Backup / Point-in-Time Recovery (PITR).
- **S3:** Bật **Bucket Versioning** để khôi phục phiên bản file bị xóa/ghi đè nhầm.
- **Mục tiêu Restore Drill (Tuần 4):**
  - **RPO mục tiêu:** ≤ 5 phút (với DynamoDB PITR) / 0 với S3 Versioning.
  - **RTO mục tiêu:** ≤ 15 phút (khôi phục bảng DynamoDB từ PITR/Backup và xác minh dữ liệu).

### 5.4. Initial Cost Estimate (AWS Pricing Calculator – Mức thử nghiệm sinh viên)

| Dịch vụ | Ước tính sử dụng / tháng | Chi phí dự kiến (USD/tháng) |
|---|---|---|
| **API Gateway (HTTP API)** | ~10,000 requests | ~\$0.01 (Free Tier / rất thấp) |
| **AWS Lambda** | ~20,000 invocations (256MB, 200ms) | \$0.00 (nằm trong Free Tier) |
| **Amazon DynamoDB** | On-Demand (< 1GB, < 50k R/W, PITR) | ~\$0.00 – \$0.25 |
| **Amazon S3** | < 100MB storage + Versioning | ~\$0.01 |
| **SNS & EventBridge** | < 1,000 notifications/schedules | \$0.00 (Free Tier) |
| **AWS KMS (CMK)** | 1 Customer Managed Key (tạo khi test) | ~\$1.00 |
| **CloudWatch** | 1 Dashboard + 3 Alarms cơ bản | ~\$0.00 – \$0.30 |
| **Tổng ước tính** | | **~\$1.00 – \$1.60 / tháng** |
