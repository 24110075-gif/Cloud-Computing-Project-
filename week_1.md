# KẾ HOẠCH LÀM VIỆC TUẦN 1
## Dự án: Medical Appointment Scheduling System for a Clinic

**Môn học:** Cloud Computing (Đợt 2) – HK1 2026–2027  
**GVHD:** Huỳnh Xuân Phụng  
**Thời gian:** Tuần 1 (trong lộ trình 4 tuần)  
**Thành viên:** 2 người  
**Thời lượng mục tiêu:** 8–10 giờ/người/tuần  
**Nguyên tắc thực hiện:**  
- Làm chắc **Phần Cơ bản (dễ)** trước, **Phần Nâng cao (khó)** ở Tuần 1 chỉ dừng ở mức **thiết kế & chọn phương án**, chưa triển khai code phức tạp.  
- Lộ trình 4 tuần: **Tuần 1** (Thiết kế & Chuẩn bị) → **Tuần 2** (Triển khai chức năng lõi) → **Tuần 3** (Bảo mật, Monitoring, DR, IaC & CI/CD) → **Tuần 4** (Load Test 200 concurrent, Restore Drill RTO/RPO, Cost Optimization, Cleanup, Report & Demo).

---

## I. MỤC TIÊU TUẦN 1

### 1. Mục tiêu Cơ bản (Thực hiện trước)
1. Hệ thống hóa kiến thức từ **AWS Academy Cloud Foundations (ACF)**, **Cloud Developing (ACD)**, và định hướng từ 2 Lab Project (**ALPCWAB**, **ALPMCPB**).
2. Kiểm tra **AWS Academy Learner Lab**: chốt 1 Region (`us-east-1` hoặc `us-west-2`), kiểm tra quyền từng dịch vụ với `LabRole` (**AWS Permission Checklist**), chụp ảnh Evidence.
3. Phân tích nghiệp vụ & luồng hệ thống (Use Case, Data Flow / Booking Flow) — chỉ sử dụng **simulated data**.
4. Thiết kế kiến trúc tổng thể, Database (`Doctors`, `Appointments`/`Slots`, Access Patterns) và danh sách REST API cốt lõi.
5. Tạo S3 Bucket (gắn tag `Project`, `Owner`), lập dự toán chi phí ban đầu và khởi tạo **Git Repository**.

### 2. Mục tiêu Nâng cao (Chỉ dừng ở mức Thiết kế & Chọn phương án trong Tuần 1)

| Hạng mục Nâng cao | Việc làm ở Tuần 1 (Thiết kế / Chọn phương án) | Tuần triển khai thực tế |
|---|---|---|
| **Load Test ≥ 200 concurrent & 0% Double Booking** | Thiết kế PK/SK + `ConditionExpression` (hoặc `TransactWriteItems`), chốt công thức tính `Conflict Rate` vs `Double Booking Rate`, chọn công cụ load test | Tuần 4 (chạy test & báo cáo) |
| **Monitoring & Alerting** | Bổ sung `GET /health` vào API Design; xác định metrics/alarms (Lambda errors, throttling, DynamoDB capacity) & phác thảo 1 Operations Dashboard | Tuần 3 |
| **KMS & Bảo mật dữ liệu** | Tách rõ S3 Web Hosting (public, không chứa PII) vs dữ liệu bệnh nhân (DynamoDB + S3 riêng mã hóa KMS); chốt mô hình mã hóa KMS | Tuần 2–3 |
| **Disaster Recovery (DR)** | Chọn phương án DynamoDB Automated Backup/PITR, xác định dữ liệu cần S3 Versioning, đặt mục tiêu RTO/RPO và phác thảo quy trình Restore Drill | Tuần 3 (bật backup) & Tuần 4 (Restore Drill) |
| **IaC (`dev`/`prod`) & CI/CD** | Chọn công cụ IaC (AWS SAM / Terraform dùng `LabRole`), thống nhất cấu trúc Git hỗ trợ `dev`/`prod` và phác thảo pipeline có test matrix + automated rollback | Tuần 3 |

---

## II. LỘ TRÌNH THỰC HIỆN TRONG TUẦN 1 (DỄ TRƯỚC – KHÓ SAU)

| Giai đoạn | Mức độ | Nội dung thực hiện | Thời gian dự kiến |
|---|---|---|---|
| **Giai đoạn 1** | Dễ (Nền tảng) | Hệ thống hóa kiến thức AWS Academy + Kiểm tra Learner Lab, lập **AWS Permission Checklist** theo từng dịch vụ (`LabRole`, Region), chụp Evidence | 2–3h |
| **Giai đoạn 2** | Trung bình (Nghiệp vụ & Setup) | Vẽ Use Case & Booking/Data Flow (simulated data), tạo S3 Bucket (tag `Project`/`Owner`), khởi tạo Git Repository | 2h |
| **Giai đoạn 3** | Thiết kế Cốt lõi | Thiết kế Database chi tiết (PK/SK/GSI + Access Patterns), API Design (gồm `GET /health`), Architecture Diagram & Initial Cost Estimate | 2–3h |
| **Giai đoạn 4** | Thiết kế Nâng cao | Chốt cơ chế Conditional Write & công thức `Conflict Rate`; chốt phương án KMS, CloudWatch, DR (RTO/RPO), cấu trúc IaC `dev`/`prod` + CI/CD | 2h |
| **Tổng** | | | **8–10h/người** |

---

## III. PHÂN CHIA CÔNG VIỆC CHI TIẾT (CÂN BẰNG 2 THÀNH VIÊN)

Hai thành viên có mảng phụ trách chính riêng nhưng **cùng review Architecture, Database Design và hiểu toàn bộ luồng hệ thống** để chuẩn bị vấn đáp.

### THÀNH VIÊN 1 – BACKEND, API, IaC/CI-CD & LOAD TEST

**Thời gian dự kiến: 8–10 giờ**

| STT | Mức độ | Công việc | Nội dung thực hiện | Thời gian |
|---|---|---|---|---|
| 1 | Cơ bản | Hệ thống hóa kiến thức | Ôn IAM (`LabRole`), Region/AZ, Lambda, API Gateway, SDK (ACF M3–M7; ACD M2, M6–M7) | 1.5h |
| 2 | Cơ bản | Phân tích nghiệp vụ & Luồng | Vẽ **Use Case Diagram** và **Booking / Data Flow** (đặt lịch, kiểm tra trống, xác nhận, hủy, nhắc hẹn) | 1.5h |
| 3 | Cơ bản | Thiết kế REST API | Xác định endpoint (`doctors`, `slots`, `appointments`, `GET /health`), HTTP method, input/output | 1.5h |
| 4 | Cơ bản | Git Repository | Tạo Git Repo, thống nhất cấu trúc thư mục (`backend/`, `frontend/`, `infra/`, `tests/`, `docs/`) | 1h |
| 5 | Cơ bản | Kiểm tra quyền AWS | Phối hợp kiểm tra quyền API Gateway, Lambda, EventBridge Scheduler trên Learner Lab | 1h |
| 6 | Nâng cao (Thiết kế) | Thiết kế IaC, CI/CD & Load Test | Chọn công cụ IaC (`dev`/`prod` dùng `LabRole`), phác thảo CI/CD rollback (ACD M13, ALPMCPB) và chọn công cụ load test ≥ 200 concurrent | 2h |

### THÀNH VIÊN 2 – DATABASE, BẢO MẬT, MONITORING & DR

**Thời gian dự kiến: 8–10 giờ**

| STT | Mức độ | Công việc | Nội dung thực hiện | Thời gian |
|---|---|---|---|---|
| 1 | Cơ bản | Hệ thống hóa kiến thức | Ôn VPC/SG, S3, DynamoDB, SNS, EventBridge, CloudWatch, Pricing (ACF M2, M4, M8–M10; ACD M3, M5, M10) | 1.5h |
| 2 | Cơ bản | Thiết kế Database chi tiết | Thiết kế `Doctors`, `Appointments` (hoặc `Slots`), **PK/SK, GSI, Access Patterns** | 2h |
| 3 | Cơ bản | Chuẩn bị S3 & Permission Checklist | Lập **AWS Permission Checklist** (DynamoDB, S3, SNS, KMS, CloudWatch), tạo S3 Bucket Web Hosting gắn tag `Project`/`Owner`, chụp Evidence | 1.5h |
| 4 | Cơ bản | Kiến trúc & Dự toán chi phí | Phối hợp vẽ **Architecture Diagram** (Well-Architected) và lập **Initial Cost Estimate** (AWS Pricing Calculator / ALPCWAB) | 1.5h |
| 5 | Nâng cao (Thiết kế) | Chống Double Booking & Security | Chốt **Conditional Write (`ConditionExpression` / `TransactWriteItems`)**, công thức `Conflict Rate`, và **Security Design** (tách S3 public vs dữ liệu bệnh nhân mã hóa KMS) | 1.5h |
| 6 | Nâng cao (Thiết kế) | Phương án Monitoring & DR | Xác định CloudWatch metrics/alarms/dashboard; chọn phương án DynamoDB Backup, S3 Versioning và mục tiêu RTO/RPO | 1h |

---

## IV. CÁC ĐIỂM KỸ THUẬT CẦN THỐNG NHẤT TRONG TUẦN 1

### 1. Thiết kế Database & Chống Double Booking
- Tránh tách 2 bảng ghi độc lập mà không đồng bộ. Chọn 1 trong 2 mô hình:
  - **Mô hình 1 (Single-item lock):** Mỗi slot là 1 item (`PK = DOCTOR#<id>#DATE#<yyyy-mm-dd>`, `SK = SLOT#<hh:mm>`), dùng `PutItem` với `ConditionExpression: "attribute_not_exists(PK)"` (hoặc `UpdateItem` kiểm tra `status = AVAILABLE`).
  - **Mô hình 2 (Tách `Slots` và `Appointments`):** Bắt buộc dùng **DynamoDB `TransactWriteItems`** để cập nhật slot và tạo appointment trong cùng 1 transaction nguyên tử.
- **Công thức đo Load Test (chuẩn bị cho Tuần 4):** Với 200 concurrent requests vào cùng 1 slot:
  - Thành công: `1` | Conflict (HTTP 409): `199` | Double Booking: `0`
  - $\text{Conflict Rate} = \frac{199}{200} \times 100\% = 99.5\%$
  - $\text{Double Booking Rate} = 0\%$

### 2. Phân tách Dữ liệu & Bảo mật (KMS + S3)
- **Chỉ sử dụng dữ liệu mô phỏng (Simulated data only).**
- **S3 Web Hosting:** Chỉ chứa HTML/CSS/JS tĩnh của trang đặt lịch — **tuyệt đối không lưu thông tin bệnh nhân**.
- **Dữ liệu bệnh nhân mô phỏng:** Lưu trong DynamoDB (và S3 bucket/prefix riêng nếu có file) được **mã hóa bằng KMS** và bật **S3 Versioning** để phục vụ DR.

### 3. Quy chuẩn bắt buộc của AWS Learner Lab & GVHD
- **Region:** Chỉ dùng `us-east-1` hoặc `us-west-2` (chốt 1 Region duy nhất).
- **IAM:** Chỉ dùng **`LabRole` / `LabInstanceProfile`**, không tạo IAM User/Role mới.
- **Giới hạn tài nguyên (nếu dùng EC2/EBS):** EC2 `nano`–`large`, ≤ 9 instances, ≤ 32 vCPU/region; EBS ≤ 100 GB (`gp2`/`gp3`).
- **Tagging & Cost:** Gắn tag `Project` và `Owner`; dừng/xóa tài nguyên sau mỗi phiên nếu phát sinh phí; theo dõi chi phí để báo cáo **Final Cost**.
- **Evidence & AI:** Chụp ảnh Console/CLI thấy rõ **Account ID, Region, và Thời gian**; ghi rõ phần nào có **AI hỗ trợ** trong Worklog để phục vụ vấn đáp.

---

## V. CHECKLIST CÔNG VIỆC TUẦN 1

### A. Phần Cơ bản (Hoàn thành trước)
- [x] Tổng hợp kiến thức ACF & ACD (lập `AWS Knowledge Summary`).
- [x] Chốt Region (`us-east-1` hoặc `us-west-2`) và hoàn thành **AWS Permission Checklist** cho 8 dịch vụ (`API Gateway`, `Lambda`, `DynamoDB`, `EventBridge Scheduler`, `SNS`, `KMS`, `S3`, `CloudWatch`).
- [x] Tạo S3 Bucket (gắn tag `Project`, `Owner`) và chụp Evidence (Account ID, Region, Time).
- [x] Hoàn thành **Use Case Diagram** và **Booking / Data Flow** (simulated data).
- [x] Hoàn thành **Architecture Diagram** và **Initial Cost Estimate**.
- [x] Hoàn thành **Database Design** (PK, SK, GSI, Access Patterns) và **API Design**.
- [x] Khởi tạo Git Repository và thống nhất cấu trúc thư mục.

### B. Phần Nâng cao (Hoàn thành phần Thiết kế / Chọn phương án)
- [x] Chốt thiết kế **Conditional Write** (hoặc `TransactWriteItems`), công thức `Conflict Rate` và công cụ load test (triển khai Tuần 4).
- [x] Bổ sung `GET /health` vào API Design và xác định danh sách CloudWatch Alarms + Dashboard (triển khai Tuần 3).
- [x] Hoàn thành **Security Design** (phân tách S3 Web Hosting vs dữ liệu bệnh nhân mã hóa KMS).
- [x] Xác định phương án **DynamoDB Backup**, **S3 Versioning** và mục tiêu **RTO/RPO** (triển khai Tuần 3–4).
- [x] Chốt công cụ IaC (`dev`/`prod` dùng `LabRole`) và phác thảo pipeline **CI/CD** có test matrix + automated rollback (triển khai Tuần 3).

---

## VI. KẾT QUẢ CẦN ĐẠT SAU TUẦN 1 (GỘP GỌN THÀNH 6 ĐẦU RA)

1. **AWS Knowledge Summary & Permission Checklist:** Tổng hợp vai trò các dịch vụ + bảng kiểm tra quyền thực tế trên Learner Lab (xem [docs/system-design.md](docs/system-design.md)).
2. **System Design Document:** Gộp Use Case Diagram, Data/Booking Flow, Architecture Diagram, Security Design (KMS/S3), Monitoring/DR Plan và Initial Cost Estimate (xem [docs/system-design.md](docs/system-design.md)).
3. **Database & API Design:** PK/SK/GSI, Access Patterns, Conditional Write Design và danh sách REST API (bao gồm `GET /health`).
4. **AWS Environment & Evidence:** Learner Lab, `LabRole`, S3 Bucket (có tag) kèm ảnh chụp đủ Account ID, Region, Thời gian trong [docs/evidence/](docs/evidence/).
5. **Git Repository:** Đã khởi tạo trên GitHub với cấu trúc thư mục chuẩn.
6. **Weekly Worklog:** Ghi nhận công việc, vai trò, số giờ thực tế (≥ 8h/người), khó khăn và **các phần có AI hỗ trợ**.

---

## VII. WEEKLY WORKLOG TUẦN 1

| Thành viên | Vai trò | Công việc đã thực hiện | Số giờ | Khó khăn / Lưu ý | Phần có AI hỗ trợ |
|---|---|---|---:|---|---|
| **Ca Ngọc Tân** (TV1) | Backend, API, IaC & CI/CD | Ôn tập ACF/ACD; kiểm tra Learner Lab (`us-east-1`, `LabRole`) & tạo S3 bucket `cloudcompute-finalproject`; thiết kế API (`/health`, `/doctors`, `/slots`, `/appointments`), viết sẵn khung Lambda handlers (`TransactWriteItems`), SAM template (`dev`/`prod`), CI/CD workflow & unit/load tests; lưu Evidence | 9.0h | Session token Learner Lab hết hạn sau mỗi phiên khi cấu hình CLI/CI-CD | Xem STT 3–4 trong [docs/ai-usage.md](docs/ai-usage.md) |
| **Phạm Phước Anh** (TV2) | Database, Bảo mật, Hạ tầng AWS & Tài liệu | Ôn tập ACF/ACD/ALPCWAB/ALPMCPB; kiểm tra Learner Lab (`0654-9484-4228`, `us-east-1`, `LabRole`), đối chiếu tài liệu giới hạn Learner Lab (10 concurrent Lambda), tạo S3 bucket `clinic-booking-24110075` (Versioning + tag `Project`/`Owner`); hoàn thiện [docs/system-design.md](docs/system-design.md) (Knowledge, Permission Checklist, Architecture, Database, Security, DR, Cost) & [week_1.md](week_1.md) | 9.0h | Learner Lab giới hạn 10 concurrent Lambda execution environments (cần lưu ý cho Load Test); CMK KMS tốn phí ~\$1/tháng | Xem STT 1–2, 5 trong [docs/ai-usage.md](docs/ai-usage.md) |
