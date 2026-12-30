# BÁO CÁO DIỄN TẬP KHÔI PHỤC THẢM HỌA (DISASTER RECOVERY RESTORE DRILL)

**Dự án:** Medical Appointment Scheduling System for a Clinic  
**Người thực hiện:** Phạm Phước Anh (TV2)  
**Tài khoản AWS:** `0654-9484-4228` | **Region:** `us-east-1` | **Ngày thực hiện:** `30/12/2026`

---

## 1. DynamoDB PITR Restore Drill

| Thông số | Giá trị đo thực tế |
|---|---|
| **Source table** | `clinic-appointments-dev` |
| **Restored table** | `clinic-appointments-restored` |
| **PITR Status** | `Enabled` (35 days retention) |
| **Restore point (PITR)** | `30/12/2026 18:21:50 (UTC+7)` |
| **Restore start (`T_start`)** | `30/12/2026 18:28:36 (UTC+7)` |
| **Restore Active (`T_end`)** | `30/12/2026 18:33:25 (UTC+7)` |
| **RTO thực tế (`T_end - T_start`)** | **4 phút 49 giây** *(Mục tiêu: ≤ 15 phút → **ĐẠT**)* |
| **RPO (PITR)** | **≤ 1 phút** *(PITR hỗ trợ khôi phục theo từng giây; mục tiêu: ≤ 5 phút → **ĐẠT**)* |
| **Data verification** | **Passed** (`50` items returned in Scan trên bảng khôi phục, khớp dữ liệu gốc) |

---

## 2. S3 Versioning Restore Drill

| Thông số | Giá trị đo thực tế |
|---|---|
| **Bucket** | `clinic-booking-24110075` (SSE-KMS `clinic-kms-dev`, Versioning `Enabled`) |
| **Object** | `patients-simulated.json` |
| **Version v1 (gốc)** | `74.0 B` (`22/12/2026 21:25:31 UTC+7`, ID: `1d0PZhD7ChZkzyXmR7e7QOaO_uhpvQRJ`) |
| **Version v2 (cập nhật)** | `79.0 B` (`22/12/2026 21:27:09 UTC+7`, ID: `dK.5uetcgMKPFb_f9pzc0RIZbME9VKwu`) |
| **Version v3 (khôi phục từ v1)** | `74.0 B` (`30/12/2026 18:41:58 UTC+7`, ID: `nLnvggwRO6ga9.jyogq9EGVXTlo...`) |
| **RPO / RTO (S3 Versioning)** | **RPO = 0**, **RTO < 1 phút** |
| **Verification** | **Passed** |

---

## 3. Minh chứng đính kèm

- [w4-01-dynamodb-restore-active.png](w4-01-dynamodb-restore-active.png) — Bảng `clinic-appointments-restored` trạng thái `Active` (`18:33 UTC+7`).
- [w4-02-dynamodb-restore-verify.png](w4-02-dynamodb-restore-verify.png) — Kiểm tra dữ liệu Scan trả về `50` items khớp bảng gốc.
- [w4-03-s3-version-restore.png](w4-03-s3-version-restore.png) — S3 Versioning hiển thị đủ 3 phiên bản (`v1`, `v2`, `v3` khôi phục từ `v1`).
