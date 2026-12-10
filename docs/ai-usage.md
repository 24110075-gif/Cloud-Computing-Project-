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

---

## 2. Mẫu copy nhanh khi thêm dòng mới

```markdown
| <STT> | <YYYY-MM-DD> | Phạm Phước Anh | <Tên AI> | <Vấn đề mình đã làm và nhờ AI rà soát/gợi ý thêm> | <Gợi ý ngắn từ AI> | <Phần mình tự thiết kế, code, deploy trên AWS Learner Lab & kiểm chứng> |
```
