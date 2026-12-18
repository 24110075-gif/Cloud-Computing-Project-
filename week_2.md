# KẾ HOẠCH LÀM VIỆC TUẦN 2
## Dự án: Medical Appointment Scheduling System for a Clinic

**Môn học:** Cloud Computing (Đợt 2) – HK1 2026–2027  
**GVHD:** Huỳnh Xuân Phụng  
**Thời gian:** Tuần 2 (trong lộ trình 4 tuần)  
**Thành viên:** Ca Ngọc Tân (TV1) & Phạm Phước Anh (TV2)  
**Thời lượng mục tiêu:** 8–10 giờ/người/tuần (tối thiểu 8h/người)  
**Trọng tâm Tuần 2:** *Implement the core features on AWS and test each component* (Triển khai các tính năng lõi lên AWS Learner Lab và kiểm thử từng thành phần).

---

## I. MỤC TIÊU TUẦN 2

1. **Thống nhất môi trường triển khai chung:** Chọn **1 tài khoản AWS Learner Lab** duy nhất cho cả nhóm (`us-east-1`, dùng sẵn `LabRole`, gắn tag `Project` & `Owner`).
2. **Triển khai Backend & Database lõi lên AWS:**
   - Deploy API Gateway (HTTP API), AWS Lambda (`/health`, `/doctors`, `/slots`, `/appointments`, `reminder`) và DynamoDB (`clinic-appointments-dev`).
   - Seed dữ liệu mô phỏng (**simulated data only**) cho `Doctors` (gắn `GSI1PK = "DOCTORS"`) và `TimeSlots` (`AVAILABLE`).
3. **Triển khai luồng nhắc lịch & thông báo:**
   - Cấu hình **Amazon SNS Topic** + Subscription (email mô phỏng) cho xác nhận, nhắc lịch và hủy lịch.
   - Triển khai & kiểm thử **EventBridge Scheduler** kích hoạt nhắc lịch hẹn tự động.
4. **Xây dựng & host Booking Web Page:**
   - Phát triển giao diện đặt lịch tĩnh trong `frontend/` (xem bác sĩ, xem khung giờ trống, đặt lịch, tra cứu & hủy lịch).
   - Deploy lên **S3 Static Web Hosting** (tách biệt khỏi dữ liệu bệnh nhân) và kết nối với API Gateway (CORS).
5. **Kiểm thử từng thành phần (Component Testing):**
   - Chạy unit tests, kiểm tra từng endpoint API (`200`, `201`, `400`, `404`, `409 Conflict` khi đặt trùng slot), kiểm tra SNS & EventBridge, kiểm tra giao diện web.
   - Chụp đầy đủ ảnh **Evidence** (Account ID, Region `us-east-1`, Thời gian) và theo dõi chi phí sau mỗi phiên.

*(Lưu ý phân kỳ: Các hạng mục nâng cao ở mức hệ thống như **KMS CMK encryption chuyên sâu**, **CloudWatch Dashboard & Alarms**, **Disaster Recovery Restore Drill (RTO/RPO)**, **Load test ≥ 200 concurrent** và **CI/CD automated rollback** sẽ hoàn thiện và tích hợp ở **Tuần 3–4**.)*

---

## II. LỘ TRÌNH THỰC HIỆN TRONG TUẦN 2 (DỄ TRƯỚC – KHÓ SAU)

| Giai đoạn | Nội dung thực hiện | Thời gian dự kiến |
|---|---|---|
| **Giai đoạn 1** (Nền tảng & Deploy lõi) | Chốt 1 tài khoản Learner Lab chung; chạy unit tests local; deploy SAM stack `dev` (`LabRole`, `us-east-1`); kiểm tra `GET /health` | 2h |
| **Giai đoạn 2** (Dữ liệu & API cơ bản) | Viết & chạy script seed dữ liệu mô phỏng (`Doctors`, `TimeSlots`); kiểm thử `GET /doctors` và `GET /slots` | 2h |
| **Giai đoạn 3** (Nghiệp vụ & Nhắc lịch) | Kiểm thử `POST /appointments` (kể cả `409 Conflict` chống double booking), `GET/DELETE /appointments/{id}`; cấu hình SNS + EventBridge Scheduler | 2–3h |
| **Giai đoạn 4** (Frontend, E2E & Chốt sổ) | Code `frontend/` (Booking Web Page), host lên S3 Static Web Hosting, test đặt lịch từ web; chụp Evidence, kiểm tra chi phí, cập nhật `ai-usage.md` & `BaoCaoTuan2.docx` | 2–3h |
| **Tổng** | | **8–10h/người** |

---

## III. PHÂN CHIA CÔNG VIỆC CHI TIẾT (CÂN BẰNG 2 THÀNH VIÊN)

### THÀNH VIÊN 1 – CA NGỌC TÂN (BACKEND, API, EVENTBRIDGE & SNS)

**Thời gian dự kiến: 8–10 giờ**

| STT | Công việc | Nội dung thực hiện | Thời gian |
|---|---|---|---|
| 1 | Chạy & hoàn thiện Unit Tests | Chạy `tests/test_appointments.py`, `tests/test_handlers.py`; sửa lỗi nếu có trước khi deploy | 1–1.5h |
| 2 | Deploy Backend & API lên Learner Lab | Cấu hình AWS CLI session token cho tài khoản chung; deploy `infra/template.yaml` (`dev`) dùng `LabRoleArn`; xác nhận `ApiUrl` & `GET /health` | 2h |
| 3 | Hoàn thiện EventBridge Scheduler & SNS | Cấu hình SNS subscription test; bổ sung/nâng cấp cơ chế **EventBridge Scheduler** (tạo lịch nhắc hẹn tự động gắn `LabRole` gọi `ReminderFunction` / SNS) | 2.5h |
| 4 | Kiểm thử từng API Endpoint | Test `POST /appointments`, `GET /appointments/{id}`, `DELETE /appointments/{id}` và test trùng slot trả về `409 Conflict` bằng `curl`/script; chụp ảnh CLI/Console | 1.5–2h |
| 5 | Phối hợp & Tài liệu | Hỗ trợ nối CORS giữa API Gateway và S3 Web Hosting; cập nhật `docs/ai-usage.md` & Worklog | 1h |

### THÀNH VIÊN 2 – PHẠM PHƯỚC ANH (DATABASE, S3 WEB HOSTING, FRONTEND & TESTING)

**Thời gian dự kiến: 8–10 giờ**

| STT | Công việc | Nội dung thực hiện | Thời gian |
|---|---|---|---|
| 1 | Kiểm tra & Seed DynamoDB | Kiểm tra bảng `clinic-appointments-dev` (PK/SK/GSI1/Tags) trên Console; viết script seed dữ liệu giả lập (`Doctors` có `GSI1PK="DOCTORS"`, `TimeSlots` trạng thái `AVAILABLE`) | 2h |
| 2 | Xây dựng Booking Web Page (`frontend/`) | Tạo trang web đặt lịch (`index.html`, `style.css`, `app.js`): chọn bác sĩ, xem slot trống, điền thông tin bệnh nhân mô phỏng, đặt lịch & hủy lịch | 3h |
| 3 | Triển khai S3 Static Web Hosting | Cấu hình S3 bucket hosting (tách khỏi bucket dữ liệu riêng tư), gắn tag `Project`/`Owner`, upload `frontend/` và kết nối `ApiUrl` | 1.5h |
| 4 | Kiểm thử thành phần & Luồng Web | Test toàn bộ thao tác từ trình duyệt (đặt lịch thành công, đặt trùng báo lỗi conflict, nhận email SNS, hủy lịch mở lại slot) | 1.5h |
| 5 | Evidence, Chi phí & Báo cáo Tuần 2 | Chụp đủ ảnh Evidence (Account ID, Region, Time), kiểm tra Cost/Billing trên Lab, tổng hợp Worklog, cập nhật `docs/ai-usage.md` & viết `BaoCaoTuan2.docx` | 1.5h |

---

## IV. CHECKLIST CÔNG VIỆC TUẦN 2

### 1. Triển khai Core Services trên AWS (`us-east-1`, `LabRole`)
- [x] Thống nhất 1 tài khoản AWS Learner Lab chung cho cả nhóm (`0654-9484-4228`).
- [x] Deploy thành công SAM stack `clinic-dev` (`API Gateway`, `Lambda`, `DynamoDB`, `SNS`).
- [x] Gắn đầy đủ tag `Project` và `Owner` cho các tài nguyên mới phát sinh.
- [x] Seed dữ liệu mô phỏng (`Doctors`, `TimeSlots`) vào DynamoDB (`GSI1PK = "DOCTORS"`).
- [x] Cấu hình **SNS Topic & Subscription** (nhận thông báo xác nhận/nhắc lịch/hủy lịch).
- [x] Triển khai & kích hoạt **EventBridge Scheduler** (`LabRole`) cho luồng nhắc lịch hẹn.
- [x] Hoàn thiện `frontend/` (Booking Web Page) và host lên **S3 Static Web Hosting** (`clinic-web-24110075`).

### 2. Kiểm thử từng thành phần (Component Testing)
- [x] Unit tests (`python -m unittest discover -s tests`) pass 100% (8/8 PASS).
- [x] `GET /health` trả về `200 OK` và trạng thái DynamoDB `ACTIVE`.
- [x] `GET /doctors` và `GET /slots` trả về đúng dữ liệu bác sĩ & khung giờ đã seed.
- [x] `POST /appointments` trả về `201 Created` lần đầu và **`409 Conflict`** khi đặt lại cùng slot.
- [x] `GET /appointments/{id}` và `DELETE /appointments/{id}` hoạt động đúng (hủy xong slot mở lại `AVAILABLE`).
- [x] EventBridge Scheduler + SNS gửi được thông báo nhắc lịch thành công (`sent: 1`).
- [x] Booking Web Page trên S3 gọi được API Gateway (không lỗi CORS) và hiển thị đúng kết quả.

### 3. Quy chuẩn & Minh chứng (Evidence & Cost)
- [x] Chụp ảnh Console/CLI (thấy rõ **Account ID, Region, Thời gian**) cho API Gateway, Lambda, DynamoDB, EventBridge, SNS, S3 Web Hosting và kết quả test → lưu vào `docs/evidence/week2/` và `w2-CaNgocTan/`.
- [ ] Kiểm tra chi phí trên Learner Lab, tắt/xóa tài nguyên dư thừa nếu có *(nhớ bấm End Lab sau phiên)*.
- [x] Cập nhật [docs/ai-usage.md](docs/ai-usage.md) và hoàn thành Weekly Worklog + Báo cáo Tuần 2 (`docs/BaoCaoTuan2.docx`).

---

## V. KẾT QUẢ CẦN ĐẠT SAU TUẦN 2

1. **Hệ thống lõi chạy thật trên AWS Learner Lab (`dev`):** API Gateway + Lambda + DynamoDB + EventBridge Scheduler + SNS + S3 Booking Web Page hoạt động thông suốt với dữ liệu mô phỏng.
2. **Script Seed Data & Frontend Code:** Có đầy đủ trong `backend/` (hoặc `scripts/`) và `frontend/` trên GitHub.
3. **Kết quả kiểm thử từng thành phần:** Có log/ảnh chụp test từng API, test chống trùng slot (`409`), test SNS/EventBridge và test Web UI.
4. **Evidence & Cost Check:** Ảnh chụp đạt chuẩn (Account ID, Region, Time) trong `docs/evidence/`.
5. **Báo cáo Tuần 2 & Nhật ký AI:** `docs/BaoCaoTuan2.docx`, Weekly Worklog (≥ 8h/người) và `docs/ai-usage.md`.

---

## VI. WEEKLY WORKLOG TUẦN 2

| Thành viên | Vai trò | Công việc thực tế đã làm | Số giờ | Khó khăn / Lưu ý | Phần có AI hỗ trợ |
|---|---|---|---:|---|---|
| **Ca Ngọc Tân** (TV1) | Backend, API, EventBridge & SNS | Chạy unit test (8/8 PASS); sửa `template.yaml` (`Runtime: python3.13`, `Role: !Ref LabRoleArn`), deploy `clinic-dev` trên `851725469257` test `GET /health`, SNS, EventBridge Scheduler (`sent: 1`), các endpoint API (`201`/`409 Conflict`/CORS); hoàn thiện `infra/deploy-shared.ps1`, `backend/seed_data.py` & hướng dẫn kết nối tài khoản chung cho TV2 | 9.5h | Lỗi `Globals.Function.Role` trong SAM, PowerShell 5.1 lột ngoặc kép JSON, token Learner Lab hết hạn theo phiên | Xem STT 6–7 trong [docs/ai-usage.md](docs/ai-usage.md) |
| **Phạm Phước Anh** (TV2) | Database, S3 Web Hosting, Frontend & Testing | Thống nhất tài khoản chính `0654-9484-4228`; cài AWS CLI & SAM CLI, chạy `deploy-shared.ps1` deploy `clinic-dev`, chạy `seed_data.py` nạp 3 bác sĩ & khung giờ vào `clinic-appointments-dev`; cấu hình SNS Email (`Confirmed`), tạo bucket `clinic-web-24110075` (Static Website Hosting + Bucket Policy + Tag), hoàn thiện `frontend/` (`index.html`, `style.css`, `app.js`), test đặt/hủy lịch, email SNS & `409 Conflict`, lưu đủ minh chứng vào `docs/evidence/week2/` và viết `BaoCaoTuan2.docx` | 9.5h | Lỗi `NoCredentials` khi tạo `.aws/credentials` trên Windows; tách riêng bucket public hosting (`clinic-web-24110075`) với bucket dữ liệu (`clinic-booking-24110075`) | Xem STT 8–9 trong [docs/ai-usage.md](docs/ai-usage.md) |
