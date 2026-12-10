# NHẬT KÝ SỬ DỤNG AI (AI USAGE LOG)

**Dự án:** Medical Appointment Scheduling System for a Clinic  
**Nguyên tắc sử dụng AI (theo yêu cầu môn học):**  
> *LLM/AI (ChatGPT, Claude, Amazon Q Developer, ...) may be used for reference, code generation and debugging, but all resources must be actually deployed and run on AWS Learner Lab. State clearly which parts were AI-assisted; students must be able to explain every configuration/piece of code at the oral examination.*

---

## 1. Bảng ghi nhận chi tiết

| STT | Ngày | Thành viên | Công cụ AI | Nội dung đã hỏi (Prompt) | Gợi ý / Output từ AI | Phần sinh viên thực hiện, triển khai & kiểm chứng |
|---|---|---|---|---|---|---|
| 1 | 2026-12-10 | Phạm Phước Anh | Antigravity (Gemini 4 Hydrogen) | Mình đã tự soạn kế hoạch `week_1.md` và bản tự đánh giá tiến độ; nhờ AI đối chiếu thêm với đề bài GVHD và syllabus các khóa AWS Academy xem còn sót mục nào không | Chỉ ra vài điểm cần bổ sung (`AWS Permission Checklist`, công thức `Conflict Rate`, tách rõ phần thiết kế nâng cao so với triển khai) | Tự biên soạn toàn bộ nội dung chính của `week_1.md` và bản phản biện; tự chốt lộ trình IaC/CI-CD ở Tuần 3, chọn mô hình khóa DynamoDB chống double booking và hoàn thiện [week_1.md](../week_1.md) |
| 2 | 2026-12-10 | Phạm Phước Anh | Antigravity (Gemini 4 Hydrogen) | Mình đã tạo repo GitHub và cấu hình Git local; nhờ AI gợi ý nhanh các rule `.gitignore` tránh lộ key AWS và mẫu bố cục `README.md` | Gợi ý danh sách rule `.gitignore` cho AWS/Python/Node và khung mẫu `README.md`, `ai-usage.md` | Tự tạo repo, kết nối remote `origin`, kiểm tra và chỉnh sửa lại toàn bộ cấu trúc thư mục (`backend/`, `frontend/`, `infra/`, `tests/`, `docs/`), [.gitignore](../.gitignore) và [README.md](../README.md) |
| 3 | 2026-12-10 | Ca Ngọc Tân | Antigravity (Gemini 4 Hydrogen) | Mình đang triển khai phần việc Tuần 1 của Thành viên 1; nhờ AI rà soát nhanh checklist setup AWS Learner Lab và cách kiểm tra quyền `LabRole` | Gợi ý các bước cấu hình AWS CLI session token, lệnh kiểm tra `LabRole` và khung mục lục cho `docs/member1-guide.md` | Tự đối chiếu yêu cầu Tuần 1 trong [week_1.md](../week_1.md); tự cấu hình AWS CLI với temporary credentials trên Learner Lab, kiểm tra `sts get-caller-identity`, xác minh `LabRole` ARN và trust policy; trực tiếp test quyền tạo/chạy Lambda, API Gateway HTTP API, EventBridge Scheduler/Rule, chụp Evidence lưu vào [evidence/](evidence/) và hoàn thiện [member1-guide.md](member1-guide.md) |
| 4 | 2026-12-10 | Ca Ngọc Tân | Antigravity (Gemini 4 Hydrogen) | Mình đã thiết kế các REST endpoint (`/health`, `/doctors`, `/slots`, `/appointments`) và luồng chống double booking; nhờ AI gợi ý khung cấu trúc code Python, SAM và kịch bản test | Gợi ý cấu trúc helper Python `boto3`, khung `template.yaml` dùng `LabRoleArn` và mẫu test cơ bản | Tự thiết kế đặc tả API và luồng nghiệp vụ; tự kiểm tra, chỉnh sửa và hoàn thiện toàn bộ handler trong [backend/](../backend/) (áp dụng `TransactWriteItems` trả `201`/`409`), cấu hình `dev`/`prod` không tạo IAM Role mới trong [template.yaml](../infra/template.yaml) và [samconfig.toml](../infra/samconfig.toml), hoàn thiện workflow [ci-cd.yml](../.github/workflows/ci-cd.yml), bộ unit test và script `k6` trong [tests/](../tests/), kiểm tra cú pháp Python, cài dependencies và tự chạy kiểm chứng test/deploy trên AWS Learner Lab |
| 5 | 2026-12-11 | Phạm Phước Anh | Antigravity (Gemini 4 Hydrogen) | Mình đã tự kiểm tra Learner Lab (`0654-9484-4228`), đọc tài liệu giới hạn Learner Lab và tạo S3 bucket có Versioning/Tag; nhờ AI rà soát giúp phần tổng hợp tài liệu `system-design.md` khớp với code SAM/Lambda của Tân | Gợi ý gộp gọn tài liệu thành `system-design.md`, vẽ mẫu sơ đồ Mermaid và đối chiếu giới hạn 10 concurrent Lambda từ tài liệu Learner Lab | Tự thao tác toàn bộ trên AWS Console (`LabRole`, S3 bucket `clinic-booking-24110075`, tag `Project`/`Owner`), kiểm tra quyền các dịch vụ, đối chiếu số liệu Database/API trong [system-design.md](system-design.md) và hoàn thiện Weekly Worklog trong [week_1.md](../week_1.md) |

---

## 2. Mẫu copy nhanh khi thêm dòng mới

```markdown
| <STT> | <YYYY-MM-DD> | Phạm Phước Anh | <Tên AI> | <Vấn đề mình đã làm và nhờ AI rà soát/gợi ý thêm> | <Gợi ý ngắn từ AI> | <Phần mình tự thiết kế, code, deploy trên AWS Learner Lab & kiểm chứng> |
```
