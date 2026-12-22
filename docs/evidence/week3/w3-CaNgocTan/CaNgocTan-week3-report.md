# BÁO CÁO CÔNG VIỆC TUẦN 3 & HƯỚNG DẪN CHỈNH SỬA GITHUB SECRETS
**Thành viên thực hiện:** Ca Ngọc Tân (TV1 – IaC `dev`/`prod`, CI/CD & Automated Rollback)  
**Tài khoản AWS thử nghiệm:** `851725469257` (`us-east-1`, `LabRole`) | **Hướng dẫn đồng bộ tài khoản chung (`065494844228`):** [w3-02-shared-account-setup.md](w3-02-shared-account-setup.md)

---

## I. TỔNG HỢP CÔNG VIỆC ĐÃ HOÀN THÀNH (TUẦN 3)

| STT | Công việc | Kết quả & Kiểm chứng thực tế | Minh chứng trong `w3-CaNgocTan/` | Giờ |
|---|---|---|---|---:|
| 1 | **Chuẩn hóa IaC (`dev` & `prod`)** | Rà soát & nâng cấp [infra/template.yaml](../infra/template.yaml), [infra/samconfig.toml](../infra/samconfig.toml), [infra/deploy-shared.ps1](../infra/deploy-shared.ps1): tích hợp mã hóa **KMS** có điều kiện (`KmsKeyArn`/`CreateKmsKey`), **DynamoDB PITR**, `NotificationTopicPolicy`, **3 CloudWatch Alarms** (`LambdaErrors`, `LambdaThrottles`, `DynamoDBThrottledRequests` → SNS) và **1 Operations Dashboard** (`clinic-operations-${Environment}`). Chạy `sam validate`, `sam build` và 8/8 unit tests PASS. | [CaNgocTan-w3-sam-validate-build.png](CaNgocTan-w3-sam-validate-build.png)<br>[CaNgocTan-w3-unit-test-report.json](CaNgocTan-w3-unit-test-report.json) | 2.5h |
| 2 | **Triển khai & xác minh `dev` & `prod`** | Triển khai đồng thời `clinic-dev` (tạo 1 KMS CMK `alias/clinic-kms-dev`) và `clinic-prod` (dùng chung KMS key đó), giữ nguyên [frontend/config.json](../frontend/config.json) của nhóm. Seed dữ liệu mô phỏng cho cả 2 bảng (`3 doctors`, `63 slots`), cấu hình SNS Email Subscription cho `prod`, kiểm tra `GET /health` (`healthy`, `ACTIVE`) & `GET /doctors`, kích hoạt thử Alarm sang `ALARM` xác nhận cảnh báo qua SNS. *(Các stack được giữ nguyên trạng thái hoạt động, không xóa để phục vụ kiểm chứng liên tục.)* | [CaNgocTan-w3-cfn-dev-prod.png](CaNgocTan-w3-cfn-dev-prod.png)<br>[CaNgocTan-w3-dynamodb-kms.png](CaNgocTan-w3-dynamodb-kms.png)<br>[CaNgocTan-w3-cloudwatch-dashboard-ararms.png](CaNgocTan-w3-cloudwatch-dashboard-ararms.png)<br>[CaNgocTan-w3-test-alarms.png](CaNgocTan-w3-test-alarms.png)<br>[CaNgocTan-w3-health-dev-prod.json](CaNgocTan-w3-health-dev-prod.json)<br>[CaNgocTan-w3-infra-dev-prod.json](CaNgocTan-w3-infra-dev-prod.json)<br>[w3-02-shared-account-setup.md](w3-02-shared-account-setup.md) | 2.0h |
| 3 | **Hoàn thiện & chạy CI/CD Pipeline** | Nâng cấp [.github/workflows/ci-cd.yml](../.github/workflows/ci-cd.yml) chạy test matrix **Python 3.12 & 3.13** + `sam validate --region us-east-1`, tự giữ tham số KMS cho `dev`/`prod`, bổ sung `--capabilities CAPABILITY_IAM --no-fail-on-empty-changeset` và `workflow_dispatch`. Nạp đủ 4 Repository Secrets + Variable trên GitHub, chạy pass toàn bộ job `test` và `deploy-and-verify` (`Smoke test /health` trả `200`). | [CaNgocTan-w3-cicd-test-pass.png](CaNgocTan-w3-cicd-test-pass.png)<br>[CaNgocTan-w3-smoke-test.png](CaNgocTan-w3-smoke-test.png) | 2.0h |
| 4 | **Kiểm thử Automated Rollback** | Tạo nhánh `test` tách từ `main`, thêm biến môi trường lỗi tạm `TABLE_NAME: non-existent-table-for-rollback-test` vào `HealthFunction` để test pass qua job `test` và kích hoạt lỗi `503` sau deploy. Pipeline tự động checkout `backend/` và `infra/` về commit ổn định trước đó, redeploy lại stack và xác nhận `Post-rollback /health status: 200`. Kiểm chứng lại API trên AWS đã `healthy`, sau đó dọn sạch cấu hình tạm trong [infra/template.yaml](../infra/template.yaml) và [.github/workflows/ci-cd.yml](../.github/workflows/ci-cd.yml). | [CaNgocTan-w3-cicd-rollback.png](CaNgocTan-w3-cicd-rollback.png)<br>[CaNgocTan-w3-cicd-rollback log.txt](CaNgocTan-w3-cicd-rollback%20log.txt)<br>[CaNgocTan-w3-check-status-after-rollback.png](CaNgocTan-w3-check-status-after-rollback.png) | 1.5h |
| 5 | **Tài liệu, AI Log & Hướng dẫn bàn giao** | Cập nhật mục Tuần 3 trong [docs/ai-usage.md](../docs/ai-usage.md), tích checklist & điền bảng giờ trong [week_3.md](../week_3.md), lập báo cáo này kèm hướng dẫn cập nhật GitHub Secrets cho tài khoản chung/phiên Lab mới. | [docs/ai-usage.md](../docs/ai-usage.md)<br>[week_3.md](../week_3.md)<br>[CaNgocTan-week3-report.md](CaNgocTan-week3-report.md) | 1.0h |
| **Tổng** | | | | **9.0h** |

---

## II. HƯỚNG DẪN CHỈNH SỬA / CẬP NHẬT SECRETS & VARIABLES TRÊN GITHUB

> **Lưu ý đặc thù của AWS Academy Learner Lab:** Session credentials (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`) hết hạn sau **~4 giờ**. Mỗi khi bật lại Lab hoặc chuyển sang **tài khoản chung `065494844228`**, cần cập nhật lại Secrets trước khi chạy GitHub Actions.

### 1. Đường dẫn mở trang cấu hình
Trên GitHub Repository:  
**Settings → Security → Secrets and variables → Actions**

### 2. Cập nhật tab `Secrets` (mục *Repository secrets*)
Bấm biểu tượng cây bút (**Update secret**) ở từng dòng để dán giá trị mới (hoặc **New repository secret** nếu chưa có):

| Tên Secret | Lấy giá trị ở đâu? | Ghi chú khi dán |
|---|---|---|
| `AWS_ACCESS_KEY_ID` | Learner Lab → **AWS Details → AWS CLI: Show** → dòng `aws_access_key_id=...` | Chỉ dán chuỗi giá trị bên phải dấu `=` (bắt đầu bằng `ASIA...`) |
| `AWS_SECRET_ACCESS_KEY` | Learner Lab → **AWS Details → AWS CLI: Show** → dòng `aws_secret_access_key=...` | Chỉ dán chuỗi giá trị bên phải dấu `=` |
| `AWS_SESSION_TOKEN` | Learner Lab → **AWS Details → AWS CLI: Show** → dòng `aws_session_token=...` | Dán nguyên một dòng, không xuống dòng/khoảng trắng thừa |
| `LAB_ROLE_ARN` | Chạy `aws iam get-role --role-name LabRole --query "Role.Arn" --output text` | - Tài khoản cá nhân: `arn:aws:iam::851725469257:role/LabRole`<br>- Tài khoản chung: `arn:aws:iam::065494844228:role/LabRole` |
| `KMS_KEY_ARN` *(Tùy chọn cho `main`/`prod`)* | Chạy `aws kms describe-key --key-id <KeyId_hoac_Alias> --query "KeyMetadata.Arn" --output text` | Nếu không đặt, workflow tự tìm `KmsKeyArn` đang gắn trên `clinic-prod` hoặc `alias/clinic-kms-dev` |

### 3. Cập nhật tab `Variables` (mục *Repository variables*)

| Tên Variable | Khi chạy trên tài khoản cá nhân `851725469257` | Khi chuyển sang tài khoản chung `065494844228` |
|---|---|---|
| `CREATE_KMS_KEY` | `true` *(giữ nguyên KMS key đã tạo trên `clinic-dev`)* | `false` hoặc **xóa** variable *(để không thay thế bảng `clinic-appointments-dev` đã có từ Tuần 2)* |

### 4. Cách chạy lại GitHub Actions sau khi cập nhật Secrets (không cần tạo commit mới)
1. Vào tab **Actions → Serverless CI/CD**.
2. Chọn lần chạy muốn chạy lại và bấm **Re-run failed jobs** (hoặc **Re-run all jobs**), **hoặc** bấm **Run workflow** ở góc phải → chọn nhánh (`main` cho `prod` / `dev` cho `dev`) → **Run workflow**.
