# Medical Appointment Scheduling System for a Clinic

**Môn học:** Cloud Computing (Đợt 2) – HK1 2026–2027  
**GVHD:** Huỳnh Xuân Phụng  
**Nhóm:** Domain Apps (2 thành viên)  
**Nền tảng:** AWS Academy Learner Lab (`us-east-1` / `us-west-2`, sử dụng `LabRole`)

---

## 1. Giới thiệu dự án

Hệ thống đặt lịch khám bệnh cho phòng khám theo kiến trúc **Serverless** trên AWS, sử dụng dữ liệu mô phỏng (**simulated data only**), bao gồm:
- Quản lý bác sĩ và khung giờ khám (`Doctors`, `Time Slots`).
- Đặt lịch khám, kiểm tra lịch trống, xác nhận và hủy lịch với **DynamoDB Conditional Writes** để đảm bảo **0% double booking** (kể cả khi load test ≥ 200 concurrent requests).
- Tự động nhắc lịch hẹn qua **EventBridge Scheduler** + **SNS**.
- Bảo mật dữ liệu bệnh nhân mô phỏng bằng **AWS KMS** và **S3 Versioning**.
- Giám sát vận hành bằng **CloudWatch Dashboard & Alarms** và endpoint `/health`.
- Hạ tầng **IaC (`dev` / `prod`)**, **CI/CD** tự động chạy test matrix + rollback, và diễn tập **Disaster Recovery (RTO/RPO)**.

---

## 2. Cấu trúc thư mục

```text
.
├── backend/              # AWS Lambda functions (doctors, slots, appointments, reminders, health)
├── frontend/             # Booking Web Page (static HTML/CSS/JS host trên S3)
├── infra/                # Infrastructure as Code (AWS SAM / Terraform cho dev & prod, dùng LabRole)
├── tests/                # Unit tests, integration tests & load test scripts (200+ concurrent)
├── docs/
│   ├── ai-usage.md       # Nhật ký sử dụng AI (Prompt đã dùng, kết quả nhận được, phần tự kiểm chứng)
│   └── evidence/         # Ảnh chụp Console/CLI (có Account ID, Region, Thời gian)
├── week_1.md             # Kế hoạch làm việc Tuần 1
├── .gitignore
└── README.md
```

---

## 3. Lộ trình thực hiện (4 Tuần)

- **Tuần 1:** Hệ thống hóa kiến thức AWS Academy, kiểm tra Learner Lab (`AWS Permission Checklist`), thiết kế kiến trúc, Database, API, Security, DR Plan & dự toán chi phí. (Xem [week_1.md](./week_1.md))
- **Tuần 2:** Triển khai các thành phần lõi trên AWS (API Gateway, Lambda, DynamoDB, S3 Web Hosting, EventBridge Scheduler, SNS).
- **Tuần 3:** Bảo mật KMS, Monitoring (CloudWatch Dashboard & Alarms, `/health`), Backup/Versioning, IaC (`dev`/`prod`) & CI/CD.
- **Tuần 4:** Load test ≥ 200 concurrent requests, Restore Drill đo RTO/RPO, tối ưu chi phí, dọn dẹp tài nguyên, viết báo cáo & quay video demo (≤ 10 phút).

---

## 4. Quy chuẩn bắt buộc (Learner Lab)

- **Region:** Chỉ dùng `us-east-1` hoặc `us-west-2` (thống nhất 1 Region xuyên suốt).
- **IAM:** Chỉ sử dụng `LabRole` / `LabInstanceProfile` có sẵn, không tạo IAM User/Role mới.
- **Tagging:** Gắn tag `Project` và `Owner` cho toàn bộ tài nguyên.
- **Dữ liệu & Chi phí:** Chỉ dùng dữ liệu mô phỏng; dừng/xóa tài nguyên sau mỗi phiên và báo cáo Final Cost cuối đợt.
- **Minh bạch AI:** Mọi phần có sử dụng AI hỗ trợ phải được ghi lại đầy đủ trong [docs/ai-usage.md](./docs/ai-usage.md) và hiểu rõ để trả lời vấn đáp.
