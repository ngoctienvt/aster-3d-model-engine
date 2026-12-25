# Aster Atelier • Engine tạo nhân vật 3D cho AI Agent

**Aster Atelier giúp AI agent biến một ảnh hoặc một mô tả thành nhân vật 3D nguyên bản cho game Godot 4.8.** Người dùng nêu ý tưởng và đánh giá kết quả. Agent chủ động chọn hoặc tạo các bộ phận, mặc từng lớp đồ lên nhân vật, kiểm tra chuyển động, sửa lỗi và bàn giao scene có thể tích hợp. Ưu tiên nhân vật cách điệu, thao tác bằng lệnh cục bộ, tái hiện được và ít tốn ngữ cảnh.

**Mục tiêu dài hạn** là chất lượng mỹ thuật và kỹ thuật của nhân vật chính trong game AAA. Mỗi lần làm model cần để lại bằng chứng giúp đánh giá chất lượng. Khi phát hiện hạn chế có tính lặp lại, hãy cải thiện bộ sinh và kiểm tra lại trên nhân vật khác. Engine tiến bộ nhờ những thay đổi được kiểm chứng và lưu lại. Chạy thêm nhiều lần không tự huấn luyện mô hình.

**Giao việc cho agent mới** bằng cách mở thư mục gốc và gửi một yêu cầu như sau, kèm ảnh nếu có.

> Đọc [AGENTS.md](../AGENTS.md). Dùng Aster Atelier tạo một chiến binh sói tuyết trưởng thành cao 176 cm, khăn đỏ tháo được, cầm dao găm. Kiểm tra lúc đi và khi thay trang bị. Bàn giao scene Godot 4.8, công thức, ảnh kiểm chứng và những điểm còn lệch. Nếu gặp lỗi chung, sửa và kiểm tra lại trên mẫu khác.

## Chọn đúng điểm bắt đầu

| Tôi cần | Mở |
|---|---|
| Xem hoặc tự thay trang bị | [Ứng dụng Windows](../release/Aster-Atelier.exe) → chọn mẫu → xoay, phóng to, thử bước đi, tách lớp, lưu |
| Xem một mẫu khi chuyển động | [Video sói tuyết trong Godot](../release/Soi-Tuyet-Godot.mp4) · [Toàn thân](../results/soi-tuyet/front.png) · [Chân dung](../results/soi-tuyet/portrait.png) |
| Tạo nhân vật bằng lệnh, xem QA, lưu và nhập scene | [Hướng dẫn thao tác cho agent](agent-guide.md) |
| Sửa lỗi, thêm khả năng sinh hình, đánh giá mức hoàn thiện | [Cải tiến engine qua từng model](improve-engine.md) |
| Mở ví dụ đã sinh | [Công thức sói tuyết](../results/soi-tuyet/recipe.json) · [Scene](../results/soi-tuyet/character.tscn) · [Gói Godot](../release/Aster-Godot-4.8.zip) |

## Hiểu đúng khả năng hiện tại

- Bản thử nghiệm dùng lưới tạo bằng thuật toán, bộ phận lắp rời, biến dạng theo tham số và bộ xương chung. Hình thể, nét mặt và màu có thể thay đổi trong phạm vi bộ sinh hỗ trợ.
- Mô tả tiếng Việt hoặc tiếng Anh được phân tích theo cụm từ. Ảnh được dùng để ước lượng một số lựa chọn và màu trong thư viện. Một góc ảnh không xác định được mặt khuất, kích thước thật hoặc cấu trúc bên trong. Khi cần phom đồ hoặc loài mới, agent có thể phải bổ sung bộ sinh. Tạo vật thể 3D bất kỳ từ một ảnh nằm ngoài phạm vi bản thử nghiệm này.
- Chiều cao được đo từ sàn tới đỉnh sọ ở tư thế chuẩn. Tai, tóc, mũ và phụ kiện có thể vượt mốc này. Nhóm tuổi và chiều cao là hai tham số riêng. Giữ trang phục phù hợp với tuổi.
- Dùng ảnh và video tham khảo để xác định tỷ lệ, vật liệu, chuyển động và mức chi tiết. Ghi rõ khung hình đã xem và phần nào do agent tự thiết kế. Transcript chỉ mô tả quy trình. Không trích xuất tài sản game thương mại.

## Đầu ra có giá trị lâu dài

1. Người dùng nhận scene có thể mở cùng thư mục `res://character/`, công thức tái tạo và ảnh thật từ Godot.
2. Dự án giữ lại cách tạo có thể tái sử dụng, bài kiểm tra cho lỗi có thật và mô tả các giới hạn còn tồn tại.
3. Agent sau có thể tái hiện cùng đầu vào, thay một yếu tố, so sánh và quyết định bước tiếp theo mà không cần lịch sử trò chuyện.

Danh mục đang hỗ trợ do lệnh `--catalog` của bản đang chạy cung cấp. Khi tiếp quản một lỗi, tìm trong [các báo cáo thực nghiệm](../plans/reports/) theo tên mảnh hoặc triệu chứng rồi chạy lại ca nhỏ nhất. Ảnh đẹp đơn lẻ và báo cáo cũ chưa đủ để duyệt một bản mới.
