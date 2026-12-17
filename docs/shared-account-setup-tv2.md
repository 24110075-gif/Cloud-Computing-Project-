# HƯỚNG DẪN THÀNH VIÊN 2 (PHẠM PHƯỚC ANH) KẾT NỐI & DEPLOY LÊN TÀI KHOẢN CHUNG

> **Mục đích:** Giúp Thành viên 2 tự `git pull` toàn bộ code Backend/IaC do Thành viên 1 (Ca Ngọc Tân) hoàn thiện, tự deploy lên tài khoản AWS Learner Lab chung (`065494844228`, `us-east-1`), seed dữ liệu giả lập và nối `ApiUrl` vào `frontend/`.

---

## 1. Pull code mới nhất từ GitHub
```powershell
git pull origin main
```
*(Hoặc nhánh làm việc chung của nhóm nếu đang dùng nhánh `dev`.)*

---

## 2. Cấu hình AWS CLI với tài khoản chung (`065494844228`)
1. Đăng nhập AWS Academy Learner Lab tài khoản **`065494844228`** → bấm **Start Lab** → **AWS Details → AWS CLI: Show**.
2. Dán khối `[default]` (`aws_access_key_id`, `aws_secret_access_key`, `aws_session_token`) vào `$env:USERPROFILE\.aws\credentials`.
3. Kiểm tra `$env:USERPROFILE\.aws\config` có `region = us-east-1` và xác nhận:
   ```powershell
   aws sts get-caller-identity
   ```
   *(Phải thấy `"Account": "065494844228"`.)*

---

## 3. Tự Deploy Backend & Lấy cấu hình API (1 lệnh)
Chạy script [infra/deploy-shared.ps1](../infra/deploy-shared.ps1) tại thư mục gốc dự án:
```powershell
.\infra\deploy-shared.ps1
```
Script này sẽ tự động:
1. Xác nhận đúng tài khoản `065494844228` và lấy `LabRole` ARN.
2. Chạy `sam validate`, `sam build` và `sam deploy` stack `clinic-dev` (`API Gateway`, `5 Lambda`, `DynamoDB clinic-appointments-dev`, `SNS clinic-notifications-dev`).
3. Lưu cấu hình kết nối (gồm `apiUrl`, `tableName`, `notificationTopicArn`) ra file `frontend/config.json`.
4. Chạy smoke test `GET /health` xác nhận `"status": "healthy"`.

*(Nếu muốn chạy trên tài khoản khác để test thử, thêm cờ `-SkipAccountCheck` hoặc `-ExpectedAccountId <ACCOUNT_ID>`.)*

---

## 4. Seed dữ liệu mô phỏng vào DynamoDB
Chạy [backend/seed_data.py](../backend/seed_data.py) để nạp 3 bác sĩ mô phỏng (`DOC01`, `DOC02`, `DOC03`) và các khung giờ `AVAILABLE` (an toàn khi chạy lại nhiều lần, không ghi đè slot đã `BOOKED`):

```powershell
# Nếu chưa cài boto3 trên máy:
python -m pip install --user -r backend/requirements.txt

# Seed dữ liệu vào clinic-appointments-dev
python backend/seed_data.py --table clinic-appointments-dev --region us-east-1
```

---

## 5. Kết nối `frontend/` & Kích hoạt SNS Email
1. Trong `frontend/app.js`, đọc `apiUrl` từ `frontend/config.json` (hoặc lấy giá trị `apiUrl` trong `frontend/config.json` để gọi API `GET /doctors`, `GET /slots`, `POST /appointments`, `GET /appointments/{id}`, `DELETE /appointments/{id}`).
2. Vào **AWS Console (`065494844228`, `us-east-1`) → Amazon SNS → Topics → `clinic-notifications-dev`** → tạo Email Subscription và bấm **Confirm subscription** trong hộp thư.
3. Upload `frontend/` (kèm `frontend/config.json`) lên **S3 Static Web Hosting** và kiểm tra đặt lịch/hủy lịch từ trình duyệt.
