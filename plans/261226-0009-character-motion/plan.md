# Chuyển động cho nhân vật Aster

Đã triển khai và kiểm chứng 5 bước. [Bằng chứng, phạm vi duyệt và vấn đề còn mở](../reports/motion-261226-0009-character-motion.md). Đã rà các trường hợp đổi clip, nhập dữ liệu ngoài, trượt chân, chiều dài tay, quay nhân vật và scene xuất. Đã sửa và chạy lại bài kiểm tra sau khi phát hiện sai hướng FBX, thiếu khóa xương phụ và trượt pha trụ.
Mục đích là kiểm tra hình thể, lớp áo, vật cầm khi tạo nhân vật và dùng lại chính scene đó trong game Godot 4.8. Mẫu gốc results/soi-tuyet (176 cm, dao găm, khăn, đuôi) giữ nguyên. Đối chứng người trưởng thành, trẻ và già. Kiểm tra toàn thân ở cỡ chơi, cận bàn tay và đế chân. Không tự sinh sát thương hay di chuyển node điều hướng của game.

1. Ghi catalog, QA ban đầu và ca thiếu clip. Kiểm tra nguồn CC0, thử nhập SOMA77 cục bộ. Chỉ phân phối dữ liệu có quyền và đã kiểm tra.
2. Tạo chuyển động trên rig 44 xương, dùng lại bộ sinh thư viện. Tách nhịp chân, thân trên, tư thế chuẩn bị, tiếp xúc, thu thế. Clip lặp khép kín và clip một lần có khung cuối. Giữ ba clip và API cũ.
3. Cho phép chọn, phát lại, chuyển thế và phối lớp. Khớp tay phụ với cán, điều chỉnh theo chân và tuổi, giữ chuyển động phụ. Đưa danh sách và mốc vào catalog để agent và game cùng dùng.
4. Đo tư thế hữu hạn, lỗi tiếp đất, trượt khi trụ (<20 mm), sai tâm cầm cố định (<10 mm), mốc sự kiện và chuyển tiếp. Thử chuyển trang bị, nhiều chiều cao và kiểm tra hồi quy cũ. Xem ảnh và video trong Godot, chỉnh các lỗi thấy được.
5. Kiểm tra project sạch, đóng gói, ghi lệnh tái hiện và giới hạn từng nguồn. Đưa phần chưa đạt vào báo cáo, không gắn nhãn đã duyệt. Nếu cần quay lui, tạo lại motion.res từ phiên bản nguồn trước thay đổi và dùng cùng bản script/kit.

Việc huấn luyện mô hình và motion matching cần dữ liệu phù hợp, giấy phép, tiêu chí so sánh. Không đưa model nặng vào runtime nhân vật.
