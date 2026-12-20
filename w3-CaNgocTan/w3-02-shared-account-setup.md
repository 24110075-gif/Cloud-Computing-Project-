# HƯỚNG DẪN SETUP CÔNG VIỆC 2 (TUẦN 3) TRÊN TÀI KHOẢN CHUNG `065494844228`

> **Mục đích:** Hướng dẫn triển khai đồng bộ hạ tầng IaC Tuần 3 (**KMS + CloudWatch Alarms + Operations Dashboard**) lên cả 2 môi trường **`clinic-dev`** và **`clinic-prod`** trên **tài khoản AWS Academy Learner Lab chung (`0654-9484-4228`, Region `us-east-1`)**, seed dữ liệu test, kiểm tra `GET /health`, test Alarm → SNS và thu thập minh chứng.  
> **Đối chiếu:** [week_3.md](../week_3.md), [infra/template.yaml](../infra/template.yaml), [infra/samconfig.toml](../infra/samconfig.toml).

---

## 1. Điều kiện tiên quyết & Lưu ý quan trọng

1. **Pull code mới nhất:** Đảm bảo máy đang có bản [infra/template.yaml](../infra/template.yaml) đã tích hợp KMS, SNS Topic Policy, 3 CloudWatch Alarms và 1 Operations Dashboard.
2. **Tiết kiệm chi phí KMS (~\$1/tháng/key):**
   - Kiểm tra xem Thành viên 2 (Phạm Phước Anh) đã tạo sẵn KMS CMK cho bucket `clinic-booking-24110075` trên tài khoản `065494844228` hay chưa (`aws kms list-aliases`).
   - Nếu **đã có KMS Key** (hoặc dùng 1 key duy nhất tạo cho `dev`/`prod`), hãy truyền chung `KmsKeyArn` đó để không phát sinh thêm phí tạo nhiều KMS CMK.
3. **Lưu ý khi update `clinic-dev` đã có từ Tuần 2:**
   - Stack `clinic-dev` trên `065494844228` đã tạo bảng `clinic-appointments-dev` từ Tuần 2 (mã hóa mặc định). Khi update `clinic-dev`, **không truyền `KmsKeyArn`/`CreateKmsKey=true`** nếu không muốn CloudFormation thay thế/xóa dữ liệu bảng `dev` hiện có (chỉ bật KMS cho `clinic-prod`, hoặc nếu muốn bật KMS cho cả `dev` thì sao lưu/xóa bảng `dev` cũ trước).
4. **Giữ nguyên cấu hình Frontend đang chạy trên `dev`:**
   - File [frontend/config.json](../frontend/config.json) hiện đang trỏ tới `clinic-dev` trên `065494844228`. Khi deploy `clinic-prod`, luôn dùng cờ `-SkipFrontendConfig` (nếu chạy script) hoặc không ghi đè `frontend/config.json` lên `prod`.

---

## 2. Kết nối AWS CLI tới tài khoản chung `065494844228`

1. Bật **Start Lab** trên tài khoản AWS Academy **`0654-9484-4228`** (chờ đèn xanh) → bấm **AWS Details → AWS CLI: Show** → copy toàn bộ khối `[default]`.
2. Mở PowerShell tại thư mục gốc dự án, nạp `PATH` và cập nhật credentials:

```powershell
cd "D:\Moi_Truong_Lap_Trinh\VS_Code\Cloud-Computing-Project-"
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.aws" | Out-Null
notepad "$env:USERPROFILE\.aws\credentials"   # Ctrl+A, Delete, dán khối [default] của 065494844228 rồi Ctrl+S
```

3. Kiểm tra file `config` dùng `us-east-1` và xác nhận đúng Account ID `065494844228`:

```powershell
@'
[default]
region = us-east-1
output = json
'@ | Set-Content -Encoding ascii "$env:USERPROFILE\.aws\config"

aws sts get-caller-identity
aws iam get-role --role-name LabRole --query "Role.Arn" --output text
```
- **Kỳ vọng:** `"Account": "065494844228"` và `arn:aws:iam::065494844228:role/LabRole`.

---

## 3. Kiểm tra KMS Key hiện có trên `065494844228`

```powershell
aws kms list-aliases --query "Aliases[?starts_with(AliasName,'alias/clinic') || !starts_with(AliasName,'alias/aws/')].[AliasName,TargetKeyId]" --output table
```

- **Trường hợp A — Đã có KMS Key dùng chung của nhóm:** Lấy ARN của key đó gán vào biến `$KmsArn`:
  ```powershell
  $KmsArn = aws kms describe-key --key-id "<KeyId_hoac_AliasName>" --query "KeyMetadata.Arn" --output text
  Write-Host "KmsArn = $KmsArn"
  ```
- **Trường hợp B — Chưa có KMS Key nào:** Ở Bước 4.2 bên dưới, đặt `CreateKmsKey=true` khi deploy `clinic-prod` để IaC tạo 1 key `alias/clinic-kms-prod` (gắn `LabRole` và tag `Project`/`Owner`).

---

## 4. Build & Deploy song song `clinic-dev` và `clinic-prod`

> **Lưu ý PowerShell:** Dùng lệnh `sam` trực tiếp như bên dưới để không bị chặn bởi `ExecutionPolicy` đối với file `.ps1` (hoặc chạy `.\infra\deploy-shared.ps1` nếu máy đã mở `RemoteSigned`).

### 4.1. Validate & Build
```powershell
sam validate --template-file infra/template.yaml --region us-east-1
sam build --template-file infra/template.yaml
```

### 4.2. Deploy cập nhật `clinic-dev` (bổ sung Alarms + Operations Dashboard)
```powershell
sam deploy --config-file infra/samconfig.toml --config-env dev --capabilities CAPABILITY_IAM --no-confirm-changeset `
  --parameter-overrides Environment=dev LabRoleArn=arn:aws:iam::065494844228:role/LabRole ProjectTag=ClinicBooking OwnerTag=TeamDomainApps
```

### 4.3. Deploy môi trường `clinic-prod` (có KMS + Alarms + Operations Dashboard)
- **Nếu dùng Trường hợp A (đã có `$KmsArn`):**
  ```powershell
  sam deploy --config-file infra/samconfig.toml --config-env prod --capabilities CAPABILITY_IAM --no-confirm-changeset `
    --parameter-overrides Environment=prod LabRoleArn=arn:aws:iam::065494844228:role/LabRole ProjectTag=ClinicBooking OwnerTag=TeamDomainApps KmsKeyArn=$KmsArn
  ```
- **Nếu dùng Trường hợp B (tạo mới 1 KMS CMK trên `prod`):**
  ```powershell
  sam deploy --config-file infra/samconfig.toml --config-env prod --capabilities CAPABILITY_IAM --no-confirm-changeset `
    --parameter-overrides Environment=prod LabRoleArn=arn:aws:iam::065494844228:role/LabRole ProjectTag=ClinicBooking OwnerTag=TeamDomainApps CreateKmsKey=true
  ```

*(Nếu dùng script [infra/deploy-shared.ps1](../infra/deploy-shared.ps1) trên máy đã cho phép `.ps1`, nhớ truyền `-ExpectedAccountId 065494844228` cho cả 2 môi trường và thêm `-SkipFrontendConfig` khi chạy `prod` để giữ `frontend/config.json` trỏ về `dev`.)*

---

## 5. Seed dữ liệu `prod` & Kiểm tra `GET /health` cả 2 môi trường

### 5.1. Seed dữ liệu mô phỏng cho `clinic-appointments-prod`
*(Kiểm tra `clinic-appointments-dev` nếu cần seed bổ sung mà không ghi đè lịch đã đặt:)*
```powershell
.\.venv\Scripts\python.exe backend/seed_data.py --table clinic-appointments-dev  --region us-east-1
.\.venv\Scripts\python.exe backend/seed_data.py --table clinic-appointments-prod --region us-east-1
```

### 5.2. Lấy `ApiUrl` và kiểm tra `GET /health` + `GET /doctors`
Dùng Python `urllib` (tránh lỗi timeout của `Invoke-RestMethod` trên PowerShell 5.1) để gọi kiểm tra cả `dev` & `prod` và lưu kết quả JSON:

```powershell
$DevApi  = aws cloudformation describe-stacks --stack-name clinic-dev  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" --output text
$ProdApi = aws cloudformation describe-stacks --stack-name clinic-prod --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" --output text

@'
import json, sys, urllib.request
from datetime import datetime, timezone

dev_api, prod_api = sys.argv[1], sys.argv[2]

def fetch(url):
    with urllib.request.urlopen(url, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

report = {
    "timestamp": datetime.now(timezone.utc).astimezone().isoformat(),
    "accountId": "065494844228",
    "region": "us-east-1",
    "dev": {"apiUrl": dev_api, "health": fetch(f"{dev_api}/health"), "doctors": fetch(f"{dev_api}/doctors")["count"]},
    "prod": {"apiUrl": prod_api, "health": fetch(f"{prod_api}/health"), "doctors": fetch(f"{prod_api}/doctors")["count"]},
}
with open("w3-CaNgocTan/w3-02-shared-health-dev-prod.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
print(json.dumps(report, indent=2, ensure_ascii=False))
'@ | .\.venv\Scripts\python.exe - $DevApi $ProdApi
```
- **Kỳ vọng:** `dev.health.status = "healthy"`, `prod.health.status = "healthy"`, `dynamodb = "ACTIVE"`, `doctors = 3`.
- *(Nếu mạng bị nghẽn tuyến tới `execute-api.us-east-1.amazonaws.com` và timeout, thử kiểm tra bằng `curl.exe -4 -v --max-time 15 "$DevApi/health"` hoặc chuyển qua mạng 4G rồi chạy lại.)*

---

## 6. Kiểm chứng SNS Alarm, CloudWatch Dashboard & Xuất JSON hạ tầng

### 6.1. Gắn Email Subscription cho `clinic-notifications-prod` & test Alarm
```powershell
# Thay email nhóm/cá nhân để nhận cảnh báo test, sau đó vào hộp thư bấm Confirm subscription
aws sns subscribe `
  --topic-arn "arn:aws:sns:us-east-1:065494844228:clinic-notifications-prod" `
  --protocol email `
  --notification-endpoint "email-cua-nhom@gmail.com"
```
Sau khi subscription ở trạng thái `Confirmed`, chạy kích hoạt thử Alarm:
```powershell
# Gọi vài request để Dashboard có metric
curl.exe -4 -s "$ProdApi/slots?doctorId=DOC01&date=2026-12-20" | Out-Null
curl.exe -4 -s "$ProdApi/health" | Out-Null

# Test chuyển trạng thái Alarm -> ALARM để xác nhận SNS gửi email
aws cloudwatch set-alarm-state `
  --alarm-name clinic-appointments-errors-prod `
  --state-value ALARM `
  --state-reason "Week 3 shared account alarm verification"
```

### 6.2. Xuất JSON xác minh Stacks, Alarms & KMS
```powershell
@{
  timestamp = (Get-Date).ToString("o")
  accountId = "065494844228"
  region    = "us-east-1"
  stacks    = (aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE --query "StackSummaries[?starts_with(StackName,'clinic-')].{Name:StackName,Status:StackStatus}" | ConvertFrom-Json)
  alarms    = (aws cloudwatch describe-alarms --alarm-name-prefix clinic- --query "MetricAlarms[].{Name:AlarmName,State:StateValue,Metric:MetricName}" | ConvertFrom-Json)
  kmsKeys   = (aws kms list-aliases --query "Aliases[?starts_with(AliasName,'alias/clinic')].{Alias:AliasName,KeyId:TargetKeyId}" | ConvertFrom-Json)
} | ConvertTo-Json -Depth 5 | Out-File -Encoding utf8 w3-CaNgocTan/w3-02-shared-infra-dev-prod.json

Get-Content w3-CaNgocTan/w3-02-shared-infra-dev-prod.json
```

---

## 7. Checklist Minh chứng cần chụp trên tài khoản chung (`065494844228`)

*(Lưu vào `docs/evidence/week3/` hoặc `w3-CaNgocTan/` theo thống nhất của nhóm; mọi ảnh phải thấy rõ **Account ID `0654-9484-4228`**, **Region `us-east-1`**, và **Thời gian**).*

- [ ] `w3-02-shared-health-dev-prod.json` & `w3-02-shared-infra-dev-prod.json`
- [ ] Ảnh CloudFormation Console thấy cả `clinic-dev` và `clinic-prod` (`COMPLETE`)
- [ ] Ảnh DynamoDB `clinic-appointments-prod` → *Additional settings* thấy KMS Encryption + PITR `Enabled`
- [ ] Ảnh CloudWatch Dashboard `clinic-operations-prod` (đủ 4 widget) & danh sách 6 Alarms
- [ ] Ảnh email cảnh báo SNS nhận được từ `clinic-appointments-errors-prod`
- [ ] Kiểm tra lại [frontend/config.json](../frontend/config.json) vẫn trỏ đúng `clinic-dev` trên `065494844228` (không bị đổi nhầm sang `prod`)

---

## 8. Lưu ý dọn tài nguyên cuối Tuần 3 (tối ưu chi phí)
Theo [week_3.md](../week_3.md), sau khi đã chụp đủ minh chứng `prod` và test xong CI/CD, nếu chưa cần giữ `clinic-prod` chạy xuyên tuần tới Tuần 4:
```powershell
sam delete --stack-name clinic-prod --region us-east-1
```
*(Giữ lại `clinic-dev` và KMS key đang dùng chung với TV2 cho tới khi hoàn thành Load Test & Restore Drill ở Tuần 4.)*
