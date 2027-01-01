# KẾ HOẠCH LÀM VIỆC TUẦN 4 (TUẦN CUỐI)
## Dự án: Medical Appointment Scheduling System for a Clinic

**Môn học:** Cloud Computing (Đợt 2) – HK1 2026–2027  
**GVHD:** Huỳnh Xuân Phụng  
**Thời gian:** Tuần 4 (tuần cuối trong lộ trình 4 tuần)  
**Thành viên:** Ca Ngọc Tân (TV1) & Phạm Phước Anh (TV2)  
**Thời lượng mục tiêu:** 8–10 giờ/người/tuần (tối thiểu 8h/người)  
**Trọng tâm Tuần 4:** *Overall Testing (Load Test ≥ 200 concurrent), Disaster Recovery Restore Drill (RTO/RPO), Cost Optimization, Resource Cleanup, Final Report & Demo Video (≤ 10 phút).*

---

## I. YÊU CẦU TRỰC TIẾP TỪ GVHD CHO TUẦN 4

1. **Load Test ≥ 200 concurrent requests vào cùng 1 khung giờ:**
   - Chứng minh **0% double booking** bằng DynamoDB Conditional Writes / `TransactWriteItems`.
   - Ghi nhận số liệu thực tế vào repo (kỳ vọng: `1` thành công, `199` Conflict `409`, `0` đặt trùng; đồng thời báo cáo `Conflict Rate` và ghi chú nếu có Lambda throttling do giới hạn 10 concurrent execution environments của Learner Lab).
2. **Disaster Recovery Restore Drill (đo RTO/RPO):**
   - Thực hiện khôi phục bảng DynamoDB từ **PITR / On-demand Backup** (`clinic-dev-w3-backup`), xác minh dữ liệu sau khôi phục và so sánh **RPO / RTO thực tế** với mục tiêu **5 phút / 15 phút**.
   - Kiểm chứng khôi phục phiên bản file dữ liệu mô phỏng từ **S3 Versioning** (`clinic-booking-24110075`).
3. **Báo cáo & Minh chứng:**
   - Đưa **kết quả chính của từng hạng mục** (số liệu Load Test, RTO/RPO, Final Cost, link Video Demo) trực tiếp vào nội dung nộp trên web, kèm bản đầy đủ trong `BaoCaoTuan4.docx`.
   - Rải commit đều trong tuần, hoàn tất mọi commit **trước giờ nộp** và cập nhật đầy đủ [docs/ai-usage.md](docs/ai-usage.md) + bảng phân bổ giờ.
4. **Tối ưu chi phí, Báo cáo Final Cost & Tắt/Xóa tài nguyên sau nghiệm thu:**
   - Quay xong **Video Demo (≤ 10 phút)** và chụp ảnh **Final Cost** xong thì tiến hành xóa các stack/bucket/tài nguyên không còn dùng để bảo toàn budget Learner Lab.

---

## II. LỊCH TRÌNH PHÂN BỐ COMMIT ĐỀU TRONG TUẦN 4

| Mốc thời gian | Giai đoạn | Công việc & Mục tiêu Commit | Người thực hiện |
|---|---|---|---|
| **Ngày 1 (28/12)** | Giai đoạn 1: Kế hoạch & Chuẩn bị Load Test | Chốt kế hoạch `week_4.md`; chuẩn bị dữ liệu slot & kiểm tra `k6` (`tests/load_test_double_booking.js`) → **Commit #1** | TV2 + TV1 |
| **Ngày 2–3 (29–30/12)** | Giai đoạn 2: Chạy Load Test 200 concurrent & Restore Drill | Chạy Load Test ≥ 200 concurrent vào cùng 1 slot + kiểm tra CloudWatch Dashboard/Alarms; thực hiện Restore Drill DynamoDB (PITR/Backup) & S3 Versioning, đo RTO/RPO → **Commit #2 & #3** | TV1 (Load Test) + TV2 (Restore Drill) |
| **Ngày 4–5 (31/12–01/01)** | Giai đoạn 3: Video Demo & Dọn dẹp tài nguyên | Quay & dựng **Video Demo ≤ 10 phút** (toàn bộ luồng web, chống double booking, SNS, CloudWatch, CI/CD, DR); kiểm tra **Final Cost** & dọn tài nguyên sau nghiệm thu → **Commit #4** | Cả 2 TV |
| **Ngày 6 (02/01)** | Giai đoạn 4: Báo cáo tổng kết & Chốt sổ | Cập nhật `docs/ai-usage.md`, bảng phân bổ số giờ trong `week_4.md` và hoàn thiện `docs/BaoCaoTuan4.docx` → **Commit #5** | Cả 2 TV |

---

## III. PHÂN CHIA CÔNG VIỆC CHI TIẾT (CÂN BẰNG 2 THÀNH VIÊN)

### THÀNH VIÊN 1 – CA NGỌC TÂN (LOAD TEST 200 CONCURRENT, CI/CD VERIFY & DEMO KỸ THUẬT)

**Thời gian dự kiến: 8–10 giờ**

| STT | Công việc | Nội dung thực hiện | Giờ dự kiến |
|---|---|---|---|
| 1 | Chuẩn bị & chạy Load Test ≥ 200 concurrent | Seed slot test trên `clinic-dev`, chạy `k6` ([tests/load_test_double_booking.js](tests/load_test_double_booking.js)) bắn 200 VUs cùng 1 slot; xuất log JSON kết quả (`201`, `409 Conflict`, `Conflict Rate`, `0` double booking) | 2.5h |
| 2 | Đối chiếu DynamoDB & CloudWatch sau Load Test | Kiểm tra bảng `clinic-appointments-dev` (chứng minh chỉ 1 item appointment cho slot đó) và chụp biểu đồ CloudWatch Dashboard/Alarms lúc tải cao | 1.5h |
| 3 | Phối hợp quay Video Demo (≤ 10 phút) | Quay phần Demo API, Load Test 200 concurrent, CI/CD Pipeline & Automated Rollback | 2.5h |
| 4 | Dọn tài nguyên & Rà soát tổng thể | Hỗ trợ xóa stack/tài nguyên trên AWS sau nghiệm thu; rà soát git repo, `ai-usage.md` & bảng giờ | 2.0h |

### THÀNH VIÊN 2 – PHẠM PHƯỚC ANH (RESTORE DRILL RTO/RPO, FINAL COST, CLEANUP & BÁO CÁO)

**Thời gian dự kiến: 8–10 giờ**

| STT | Công việc | Nội dung thực hiện | Giờ dự kiến |
|---|---|---|---|
| 1 | Lập kế hoạch Tuần 4 & Chuẩn bị DR | Hoàn thiện `week_4.md`, chuẩn bị kịch bản Restore Drill đo thời gian thực tế cho DynamoDB (PITR/Backup) & S3 Versioning | 1.5h |
| 2 | Thực hiện Restore Drill & Đo RTO/RPO | Khôi phục `clinic-appointments-dev` từ Backup/PITR sang bảng `clinic-appointments-restored`, xác minh dữ liệu bệnh nhân/lịch hẹn; khôi phục v1 từ S3 Versioning (`clinic-booking-24110075`); ghi log & chụp ảnh đo RPO/RTO thực tế | 2.5h |
| 3 | Tối ưu chi phí, Final Cost & Resource Cleanup | Tổng hợp **Final Cost** từ AWS Billing/Cost Explorer; xóa bảng restored, stack `clinic-dev`, S3 buckets & lên lịch xóa KMS key sau khi quay xong Demo; chụp ảnh xác nhận đã dọn sạch | 2.0h |
| 4 | Quay Demo & Hoàn thiện `BaoCaoTuan4.docx` | Quay phần Demo Web Booking trên S3, KMS, CloudWatch, Restore Drill; cập nhật `docs/ai-usage.md`, bảng phân bổ giờ & viết `docs/BaoCaoTuan4.docx` | 3.0h |

---

## IV. CHECKLIST CÔNG VIỆC TUẦN 4

### 1. Load Test ≥ 200 Concurrent Requests
- [x] Chạy `k6` bắn ≥ 200 concurrent requests vào cùng 1 slot trên `clinic-dev`.
- [x] Ghi nhận số liệu vào repo (`docs/evidence/week4/`): tổng request `200`, số `201` (`1`), số `409 Conflict` (`199`), `Conflict Rate = 99.5%`, và **0 double booking** trong DynamoDB.
- [x] Chụp ảnh CloudWatch Operations Dashboard / Alarms ghi nhận lưu lượng lúc Load Test.

### 2. Disaster Recovery Restore Drill (RTO/RPO)
- [x] Khôi phục bảng DynamoDB từ PITR (`clinic-appointments-dev` → `clinic-appointments-restored`), xác minh dữ liệu khôi phục khớp 100% (`50` items Scan).
- [x] Đo & ghi lại **RPO thực tế** (`≤ 1 phút` với PITR, mục tiêu ≤ 5 phút) và **RTO thực tế** (`4 phút 49 giây`, mục tiêu ≤ 15 phút).
- [x] Khôi phục phiên bản cũ (`v1`) của `patients-simulated.json` trên S3 Versioning (`clinic-booking-24110075` → `v3`, RPO = 0).

### 3. Cost Optimization, Resource Cleanup & Video Demo
- [x] Chụp ảnh & ghi nhận **Final Cost** trên AWS Billing/Cost Explorer (`$1.21` MTD, dự báo `$1.28/tháng`).
- [x] Quay **Video Demo ≤ 10 phút** (rõ nét, có đủ luồng Booking Web, 409 Conflict, SNS, EventBridge, KMS, CloudWatch, CI/CD, Restore Drill): https://drive.google.com/drive/folders/1s4sx9xNiQ3_nn8MjZNkwojIGRDRdapFR?usp=sharing
- [x] Xóa tài nguyên sau nghiệm thu (bảng restored, CloudFormation stack `DELETE_COMPLETE`, S3 objects/buckets, schedule xóa KMS key) và chụp ảnh xác nhận cleanup.

### 4. Báo cáo & Quy chuẩn cuối kỳ
- [x] Rải commit đều trong tuần, hoàn tất mọi commit **trước giờ nộp**.
- [x] Cập nhật [docs/ai-usage.md](docs/ai-usage.md) và bảng phân bổ số giờ từng thành viên (≥ 8h/người).
- [x] Hoàn thiện `docs/BaoCaoTuan4.docx` và đưa **kết quả chính từng hạng mục** trực tiếp vào text nộp bài.

---

## V. BẢNG PHÂN BỔ SỐ GIỜ & WEEKLY WORKLOG TUẦN 4

| Thành viên | Vai trò | Hạng mục công việc thực tế | Số giờ | Tổng giờ | Link Commit GitHub |
|---|---|---|---:|---:|---|
| **Ca Ngọc Tân** (TV1) | Load Test 200 concurrent, CI/CD & Demo | 1. Chuẩn bị & chạy Load Test `k6` 200 concurrent (`1` thành công, `199` Conflict, `0` double booking) (`2.5h`)<br>2. Đối chiếu DynamoDB & chạy unit tests 8/8 PASS (`2.0h`)<br>3. Viết hướng dẫn CloudWatch & phối hợp kịch bản Demo (`2.0h`)<br>4. Cập nhật `ai-usage.md` & rà soát tài liệu Tuần 4 (`2.0h`) | 2.5h + 2.0h + 2.0h + 2.0h | **8.5h** | `fa600f1`, `0e32a96`, `999f467` |
| **Phạm Phước Anh** (TV2) | Restore Drill (RTO/RPO), Cost/Cleanup, Demo & Báo cáo | 1. Lập kế hoạch `week_4.md` & chuẩn bị thư mục minh chứng (`1.5h`)<br>2. Chạy `k6` đẩy metric CloudWatch `0654-9484-4228` & Restore Drill (DynamoDB PITR `RTO 4m49s`/`RPO ≤ 1m`, S3 Versioning `RPO=0`) (`2.5h`)<br>3. Cập nhật GitHub Secrets chạy xanh CI/CD, seed lịch & quay Video Demo ≤ 10 phút (`3.0h`)<br>4. Chụp Final Cost (`$1.21`), dọn tài nguyên (`DELETE_COMPLETE`), cập nhật `ai-usage.md` & viết `BaoCaoTuan4.docx` (`2.0h`) | 1.5h + 2.5h + 3.0h + 2.0h | **9.0h** | `b591d8b`, `5be6b33`, `69598f9`, `1f0b95b` |
