# KẾ HOẠCH LÀM VIỆC TUẦN 3
## Dự án: Medical Appointment Scheduling System for a Clinic

**Môn học:** Cloud Computing (Đợt 2) – HK1 2026–2027  
**GVHD:** Huỳnh Xuân Phụng  
**Thời gian:** Tuần 3 (trong lộ trình 4 tuần)  
**Thành viên:** Ca Ngọc Tân (TV1) & Phạm Phước Anh (TV2)  
**Thời lượng mục tiêu:** 8–10 giờ/người/tuần (tối thiểu 8h/người)  
**Trọng tâm Tuần 3:** *Integration, Security, Monitoring (CloudWatch), Disaster Recovery Setup & IaC/CI-CD* (`KMS encryption`, `CloudWatch Alarms + Operations Dashboard`, `DynamoDB Backup / S3 Versioning`, `IaC dev/prod + CI/CD`).

---

## I. ĐIỀU CHỈNH RÚT KINH NGHIỆM TỪ NHẬN XÉT TUẦN 2 CỦA GVHD

1. **Phân bố commit đều trong tuần:** Không dồn nhiều commit vào cùng 1 ngày (như ngày 17/12 ở Tuần 2). Mỗi giai đoạn hoàn thành xong là commit ngay theo lịch rải đều từ Ngày 1 đến Ngày 7.
2. **Bổ sung bảng phân bổ số giờ theo từng thành viên trong báo cáo:** Trong `BaoCaoTuan3.docx` phải có bảng phân bổ thời gian rõ ràng cho từng đầu việc của **Ca Ngọc Tân** và **Phạm Phước Anh** (tổng ≥ 8h/người).
3. **Giữ nguyên link commit cho từng hạng mục:** Mọi hạng mục hoàn thành trong báo cáo Tuần 3 đều gắn link commit GitHub tương ứng.
4. **Cập nhật nhật ký AI đầy đủ:** Tiếp tục ghi nhận trung thực trong [docs/ai-usage.md](docs/ai-usage.md) và khai báo đúng mức độ sử dụng.

---

## II. MỤC TIÊU TUẦN 3

1. **KMS Encryption (Bảo mật dữ liệu bệnh nhân mô phỏng):**
   - Cấu hình **AWS KMS** (Customer Managed Key – CMK, dùng `LabRole`, gắn tag `Project`/`Owner`) mã hóa dữ liệu bệnh nhân mô phỏng trong **DynamoDB** (hoặc mã hóa field nhạy cảm/SSE-KMS) và **S3 patient data bucket (`clinic-booking-24110075`)**.
   - Kiểm tra chi phí KMS CMK (~\$1/tháng) để nằm gọn trong budget Learner Lab.
2. **Monitoring & Alerting (CloudWatch):**
   - Thiết lập **CloudWatch Alarms** cho:
     - Lambda Errors (`> 0`)
     - Lambda Throttles (`> 0`) — *đặc biệt quan trọng vì Learner Lab giới hạn 10 concurrent execution environments*
     - DynamoDB Consumed / Throttled Capacity (Read/Write)
   - Gắn Action của Alarm gửi cảnh báo về **Amazon SNS Topic**.
   - Xây dựng **1 Operations Dashboard** duy nhất trên CloudWatch tổng hợp metrics của API Gateway, Lambda, DynamoDB và `/health`.
3. **Disaster Recovery Setup (Backup & Versioning):**
   - Kiểm tra & cấu hình **Automated DynamoDB Backups** (PITR + AWS Backup plan định kỳ cho bảng `clinic-appointments`).
   - Xác nhận **S3 Versioning** hoạt động trên bucket dữ liệu bệnh nhân (`clinic-booking-24110075`) với ít nhất 2 phiên bản test file mô phỏng (chuẩn bị cho **Restore Drill đo RTO/RPO** ở Tuần 4).
4. **IaC (`dev` / `prod`) & CI/CD Pipeline:**
   - Đưa cấu hình **KMS, CloudWatch Alarms, Operations Dashboard, Backup** vào **IaC (`infra/template.yaml` & `samconfig.toml`)** hỗ trợ đồng bộ 2 môi trường **`dev`** và **`prod`** (dùng `LabRole`, không tạo IAM Role mới).
   - Hoàn thiện & chạy thực tế **CI/CD Pipeline (`.github/workflows/ci-cd.yml`)**: chạy test matrix (Python 3.12 / 3.13) trên mọi thay đổi, tự động deploy và kiểm chứng cơ chế **automated rollback** khi `/health` fail.

---

## III. LỊCH TRÌNH PHÂN BỐ COMMIT ĐỀU TRONG TUẦN 3

| Mốc thời gian | Giai đoạn | Công việc & Mục tiêu Commit | Người thực hiện |
|---|---|---|---|
| **Ngày 1–2** | Giai đoạn 1: Security (KMS) & Backup/Versioning | Chốt kế hoạch `week_3.md`; cấu hình KMS encryption cho DynamoDB/S3 (`clinic-booking-24110075`), kiểm tra S3 Versioning (2 versions) & DynamoDB Automated Backup/PITR → **Commit #1 & #2** | TV2 (chính) + TV1 |
| **Ngày 3–4** | Giai đoạn 2: Monitoring (CloudWatch) | Tạo CloudWatch Alarms (Lambda Errors, Throttles, DynamoDB Capacity → SNS) và 1 Operations Dashboard; test kích hoạt thử Alarm → **Commit #3 & #4** | TV2 + TV1 |
| **Ngày 5–6** | Giai đoạn 3: IaC (`dev`/`prod`) & CI/CD Rollback | Cập nhật `infra/template.yaml` (gom KMS, Alarms, Dashboard), deploy thử cả `dev` và `prod`; chạy CI/CD test matrix + test kịch bản automated rollback → **Commit #5 & #6** | TV1 (chính) + TV2 |
| **Ngày 7** | Giai đoạn 4: Kiểm tra chi phí, Evidence & Báo cáo | Kiểm tra Cost Explorer/Billing, dừng/xóa tài nguyên test dư thừa (`prod` nếu chưa dùng ngay); cập nhật `docs/ai-usage.md`, Worklog, `BaoCaoTuan3.docx` (có bảng phân bổ giờ & link commit) → **Commit #7** | Cả 2 TV |

---

## IV. PHÂN CHIA CÔNG VIỆC CHI TIẾT (CÂN BẰNG 2 THÀNH VIÊN)

### THÀNH VIÊN 1 – CA NGỌC TÂN (IaC `dev`/`prod`, CI/CD & BACKEND INTEGRATION)

**Thời gian dự kiến: 8–10 giờ**

| STT | Công việc | Nội dung thực hiện | Giờ dự kiến |
|---|---|---|---|
| 1 | Chuẩn hóa IaC cho `dev` & `prod` | Rà soát `infra/template.yaml` & `samconfig.toml`; tích hợp tài nguyên KMS, CloudWatch Alarms & Operations Dashboard vào SAM template (dùng `LabRoleArn`, gắn tag `Project`/`Owner`) | 2.5h |
| 2 | Triển khai & xác minh môi trường `prod` | Deploy song song `clinic-dev` và `clinic-prod` trên tài khoản chính `0654-9484-4228`, seed dữ liệu test & kiểm tra `GET /health` trên cả 2 môi trường | 2.0h |
| 3 | Hoàn thiện & chạy CI/CD Pipeline | Đồng bộ Python version trong `.github/workflows/ci-cd.yml` (test matrix), cấu hình Secrets, chạy pipeline trên GitHub Actions khi push/PR | 2.0h |
| 4 | Kiểm thử Automated Rollback | Tạo kịch bản giả lập lỗi `/health` (hoặc cấu hình lỗi tạm thời) để chứng minh pipeline tự động rollback stack CloudFormation và lưu log/ảnh Evidence | 1.5h |
| 5 | Cập nhật tài liệu & AI Log | Cập nhật phần việc trong `docs/ai-usage.md`, bảng phân bổ giờ & rà soát `BaoCaoTuan3.docx` | 1.0h |

### THÀNH VIÊN 2 – PHẠM PHƯỚC ANH (KMS, CLOUDWATCH, BACKUP/VERSIONING & BÁO CÁO)

**Thời gian dự kiến: 8–10 giờ**

| STT | Công việc | Nội dung thực hiện | Giờ dự kiến |
|---|---|---|---|
| 1 | Triển khai KMS Encryption | Tạo/cấu hình KMS Key (`LabRole`), bật SSE-KMS cho S3 bucket dữ liệu bệnh nhân (`clinic-booking-24110075`) & mã hóa dữ liệu bệnh nhân mô phỏng trên DynamoDB; chụp Evidence | 2.0h |
| 2 | Kiểm tra Backup & S3 Versioning | Bật & xác minh DynamoDB PITR / AWS Backup plan tự động; upload 2 phiên bản file dữ liệu mô phỏng lên `clinic-booking-24110075` để xác minh S3 Versioning | 1.5h |
| 3 | Thiết lập CloudWatch Alarms | Tạo Alarms cho Lambda Errors, Lambda Throttles và DynamoDB Capacity, nối SNS Alerting; test kích hoạt trạng thái `ALARM` để kiểm chứng gửi cảnh báo | 2.0h |
| 4 | Xây dựng CloudWatch Operations Dashboard | Tạo **1 Operations Dashboard** duy nhất hiển thị API Gateway (Latency/4xx/5xx), Lambda (Invocations/Errors/Throttles/Duration), DynamoDB (Read/Write/Throttles); chụp Evidence | 1.5h |
| 5 | Quản lý chi phí, Evidence & Báo cáo Tuần 3 | Kiểm tra Cost trên Learner Lab, tổng hợp minh chứng vào `docs/evidence/week3/`, cập nhật `docs/ai-usage.md`, lập bảng phân bổ giờ & viết `docs/BaoCaoTuan3.docx` | 2.0h |

---

## V. CHECKLIST CÔNG VIỆC TUẦN 3

### 1. Security & Disaster Recovery Setup (`us-east-1`, `LabRole`)
- [x] Cấu hình **KMS Encryption** cho dữ liệu bệnh nhân mô phỏng (DynamoDB & S3 `clinic-booking-24110075`), gắn tag `Project`/`Owner`.
- [x] Xác minh **S3 Versioning** trên `clinic-booking-24110075` (có ít nhất 2 version test file mô phỏng).
- [x] Xác minh **Automated DynamoDB Backups** (PITR Enabled + On-demand backup `clinic-dev-w3-backup`).

### 2. Automated Monitoring & Alerting (CloudWatch)
- [x] Kiểm tra endpoint `GET /health` hoạt động ổn định trên cả `dev` và `prod`.
- [x] Tạo **CloudWatch Alarms**: Lambda Errors, Lambda Throttles, DynamoDB Capacity (nối SNS).
- [x] Tạo **1 Operations Dashboard** duy nhất trên CloudWatch tổng hợp toàn hệ thống.
- [x] Test kích hoạt thử ít nhất 1 Alarm và chụp ảnh minh chứng.

### 3. IaC (`dev`/`prod`) & CI/CD Pipeline
- [x] Refactor toàn bộ KMS, CloudWatch Alarms, Dashboard, Backup vào IaC (`infra/template.yaml`).
- [x] Deploy & kiểm chứng cả 2 môi trường `dev` và `prod` bằng IaC.
- [x] Chạy **CI/CD pipeline** với test matrix trên GitHub Actions thành công.
- [x] Kiểm chứng & lưu log/ảnh **Automated Rollback** khi deploy lỗi.

### 4. Quy chuẩn, Commit & Báo cáo
- [x] Phân bố commit đều từ Ngày 1 đến Ngày 7 (không dồn 1 ngày).
- [x] Chụp đầy đủ Evidence (Account ID `0654-9484-4228` & `8517-2546-9257`, Region `us-east-1`, Thời gian) vào `docs/evidence/week3/`.
- [x] Kiểm tra chi phí AWS Learner Lab cuối tuần (dùng chung 1 KMS CMK cho S3 & `prod` để tối ưu chi phí).
- [x] Cập nhật [docs/ai-usage.md](docs/ai-usage.md) và hoàn thiện `docs/BaoCaoTuan3.docx` (**có bảng phân bổ số giờ từng thành viên** và **link commit cho từng hạng mục**).

---

## VI. BẢNG PHÂN BỔ SỐ GIỜ & WEEKLY WORKLOG TUẦN 3

| Thành viên | Vai trò | Hạng mục công việc thực tế | Số giờ | Tổng giờ | Link Commit GitHub |
|---|---|---|---:|---:|---|
| **Ca Ngọc Tân** (TV1) | IaC (`dev`/`prod`), CI/CD & Rollback | 1. Chuẩn hóa IaC KMS/Alarms/Dashboard (`2.5h`)<br>2. Deploy & kiểm chứng `clinic-dev` & `clinic-prod` (`2.0h`)<br>3. Hoàn thiện & chạy CI/CD matrix 3.12/3.13 (`2.0h`)<br>4. Kiểm thử Automated Rollback & phục hồi `/health` (`1.5h`)<br>5. Cập nhật AI Log, báo cáo & hướng dẫn Secrets/Shared (`1.0h`) | 2.5h + 2.0h + 2.0h + 1.5h + 1.0h | **9.0h** | `8480b02`, `b01dd2e`, `d8f7966`, `92e37d7`, `22f565d`, `18a8059`, `697f7be` |
| **Phạm Phước Anh** (TV2) | KMS, CloudWatch, Backup/Versioning & Báo cáo | 1. Tạo KMS CMK (`clinic-kms-dev`), bật SSE-KMS cho S3 `clinic-booking-24110075` (`2.0h`)<br>2. Xác minh S3 Versioning (2 phiên bản) & DynamoDB PITR + Backup `clinic-dev-w3-backup` (`1.5h`)<br>3. Deploy `dev`/`prod` dùng chung KMS Key lên tài khoản chính `0654-9484-4228`, seed `prod` & kiểm tra Operations Dashboard (`2.0h`)<br>4. Kiểm tra 6 CloudWatch Alarms & test kích hoạt `ALARM` gửi cảnh báo SNS (`1.5h`)<br>5. Sắp xếp Evidence, cập nhật `ai-usage.md`, bảng giờ & hoàn thiện `BaoCaoTuan3.docx` (`2.0h`) | 2.0h + 1.5h + 2.0h + 1.5h + 2.0h | **9.0h** | `47f3f21`, `e4dc602`, `dcc8b6c` |
