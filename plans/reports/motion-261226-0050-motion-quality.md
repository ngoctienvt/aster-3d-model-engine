# Kiểm định chuyển thế, bước chạy, đòn đánh và tay cầm cốc

Đã sửa và kiểm tra lại trên Godot 4.8 stable, Windows, Forward+, RTX 3060. Ưu tiên [20 clip thường dùng](../../logs/qa/audit-after/common.jpg). [Lệnh tái hiện](../../docs/motion.md) · [kế hoạch](../261226-0050-motion-quality/plan.md).

## So sánh

Mốc đầu dùng bản ZIP trước sửa trong .build/action-check vì thời điểm đó mã chân dung đang thiếu shader. Bản cuối dùng trực tiếp dự án sau khi shader đã có. Cùng script đo, mẫu wolf, warden, tiny và sage, dao găm trừ StaffGuard dùng trượng, tay phụ trống. [Trước](../../logs/qa/audit-before/motion.json) · [Sau](../../logs/qa/audit-after/motion.json) · [So sánh](../../logs/qa/audit-after/review.json).

- 101 clip, 4 vóc dáng, 38.652 mẫu mỗi lượt. 91 cặp clip và vóc dáng vượt ngưỡng chuyển tiếp, 21 cặp vượt ngưỡng xoay, sau sửa cả hai về 0. Mỗi cặp kiểm tra hai hướng với Idle, lấy khung đầu sau 1/60 s. Không suy ra mọi cặp chuyển đều đạt.
- Sói Tuyết rời Guard, khớp dịch nhiều nhất từ 609,71 xuống 1,65 mm ở khung đầu. Rời StaffGuard từ 502,98 xuống 1,71 mm. Nguyên nhân là bỏ ngay IK khi đổi tên clip. [Bộ phối](../../godot/character/pose-blend.gd) bắt đầu từ tư thế nhìn thấy. Đã chỉnh độ tăng tốc đầu pha sau khi so sánh phát hiện 33 trường hợp dịch nhiều hơn dù dưới ngưỡng.
- Cổ tay đổi chiều khi lưỡi kiếm đối hướng. Chỉnh quỹ đạo ở [contacts.gd](../../godot/character/contacts.gd). Thử phân bố lại thời gian trên 9 đòn nhanh ở [motion-refine.gd](../../godot/tools/motion-refine.gd). Giữ các mốc và so góc lớn nhất giữa hai mẫu liên tiếp trên 15 khớp. Slash từ 174,83° xuống 24,36°, Combo từ 160,16° xuống 30,78° trên wolf. [Ảnh chiến đấu](../../logs/qa/everyday-wolf/combat.png) · [QA](../../logs/qa/everyday-wolf/report.json).
- Khi xoay tại chỗ, chân trụ mẫu nền dịch trên 50 mm. [Footwork](../../godot/character/footwork.gd) giải khớp gối và bù hông theo pha trụ khi chạy. Bài contact-test đo 31 mốc mỗi chân trong cửa sổ trụ quy định. Sai số XZ cổ chân của Run, Jog và quay hai hướng dưới 1 mm trên bốn mẫu. Phép đo chạy cộng quãng đường theo tốc độ công bố, không đại diện ma sát ngón chân hoặc toàn bộ chu kỳ.
- [Tương tác cốc](../../godot/character/prop-contact.gd) điều khiển tay trái và cốc. Đo tâm nắm và vành với mốc môi khai báo dưới 1 mm. Đã thử xoay, ngắt, vật ngoài tầm, thứ tự grasp, sip, release và trả về bàn. Vị trí môi ước lượng theo xương đầu và kiểu mõm. Không đo được xuyên từng ngón tay.

## Bằng chứng và phạm vi

[Video](../../release/Soi-Tuyet-Everyday.mp4) 809 khung 960×600, 30 hình/giây, dùng [công thức gốc](../../results/soi-tuyet/recipe.json). [Khung hình đã xem](../../logs/qa/audit-after/everyday.jpg) ở 126, 180, 201, 236, 269, 292, 338, 384, 417, 494, 553, 658, 689, 720, 753, 796. Phân biệt được thế thủ và pha vung dao ở góc chéo. Cốc theo tay lên mõm rồi về bàn. [Tổng quan toàn thư viện](../../logs/qa/audit-after/library.jpg) từ 303 ảnh lấy mẫu. Các clip chuyên biệt chỉ được quét tự động, chưa duyệt mỹ thuật từng clip. Công cụ so sánh và chỉnh nhịp dùng quy tắc định lượng. Agent vẫn cần xem hình và quyết định chấp nhận.

Sáu bộ contact, motion, qa, fit, wardrobe, dynamics đạt. 48 kiểm tra QA, 2.310 kiểm tra trang bị và giao diện, 8.838 kiểm tra chuyển động phụ. Dự án sạch qua 9 scene gồm một scene lưu bằng EXE. Nhật ký logs/audit-after.log, logs/contact-test.log, logs/clean-everyday-exe.log. [Ứng dụng](../../release/Aster-Atelier.exe) · [bộ Godot](../../release/Aster-Godot-4.8.zip) · [scene](../../results/soi-tuyet-everyday/character.tscn) · [công thức](../../results/soi-tuyet-everyday/recipe.json). Nếu quay lui dùng đồng bộ EXE và ZIP trong .build/motion-pre-audit.

Còn mở việc duyệt nhịp trực tiếp trong game, vật thể hình dạng khác, địa hình dốc, ngón tay và va chạm mềm. Không có xác nhận mỹ thuật hay số đo hiệu năng trên game đích.
