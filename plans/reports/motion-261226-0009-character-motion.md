# Chuyển động, trượt chân và cầm trượng

Đã sửa và kiểm tra lại trên Windows, Godot 4.8 stable Forward+, RTX 3060. Mục tiêu là dùng một bộ xương 44 khớp khi thay trang bị và xuất sang game. Giữ mẫu gốc [Sói Tuyết](../../results/soi-tuyet/recipe.json) cao 176 cm, dao găm bên phải, khăn và đuôi. [Kế hoạch](../261226-0009-character-motion/plan.md) · [Cách chạy](../../docs/motion.md).

## Phát hiện và kiểm tra

Trước khi sửa chỉ có Idle, Walk và Salute. Thử phát Run, Guard, Slash, Thrust, Cast, Dodge, Hit, Combo, Carry, Drink đều thiếu. Bản mới có 101 clip gồm 3 clip nền, 84 động tác Quaternius Standard 1 và 2 chuyển rig, 14 biến thể dựng hoặc phối trong Aster. Không tính hai tư thế chuẩn. Nguồn CC0 trong hai gói đã được kiểm tra. [QA trước](../../logs/qa/motion-before/report.json) và [QA sau](../../logs/qa/motion-after/report.json) đều báo sai số tiếp đất tối đa 1,4 mm cho ba clip nền. Phép đo này không bắt được trượt ngang.

**Cổ chân trụ khi Walk.** Hông lắc và góc xoay đùi làm bàn chân dịch ngang. Sửa ở [bộ sinh bước](../../godot/tools/motion.gd), thêm tốc độ cho game. Đo lại thư viện cũ 61.434 byte và bản mới ở cùng tốc độ walk_speed(), 49 mốc mỗi nửa chu kỳ mỗi bên, tính khoảng cách lớn nhất trên XZ tới điểm đầu pha trụ, tính bằng mm.

| Mẫu | Trước | Sau |
|---|---:|---:|
| Sói Tuyết | 25,49 | 1,78 |
| Vệ Binh | 28,35 | 3,15 |
| Tí Hon | 7,98 | 1,33 |
| Lão giả | 24,66 | 2,74 |

**Điểm nắm thứ hai.** Khi khoảng vươn trượng cố định, Tí Hon thiếu 18,36 mm. [IK hai đoạn](../../godot/character/contacts.gd) tính lại theo tầm tay và trục cán. Sai số tâm khớp mục tiêu dưới 0,01 mm ở cả bốn mẫu. Số này đo hình học xương, không đo độ xuyên ngón tay. Thêm góc chuẩn bị, hướng mũi khi đâm và giới hạn hướng chúc xuống. Đã thử 3.900 mẫu vị trí đầu lưỡi cho 3 chiều dài, 5 clip và 4 vóc dáng. Mốc chém theo tốc độ tay, cần đối chiếu hitbox thật khi tích hợp game.

**Đổi tư thế.** Khóa lại xương phụ khi phối, chiếu đoạn khăn và đuôi lên mặt phẳng đỡ khi lăn. Điều chỉnh tay trái lúc uống, tầm tay tụ phép, tư thế thủ và chuyển trọng tâm. [Ảnh tiếp xúc](../../logs/qa/motion-after/contact.jpg) cho thấy đoạn cuối đuôi đã nằm trên sàn khi lăn. Khăn sát sàn, tay uống còn cách mõm và chưa có cốc. [Ảnh chiến đấu](../../logs/qa/motion-after/combat.png) · [Các khung video](../../logs/qa/motion-after/reel.jpg). Đã xem các khung 12, 68, 96, 118, 144, 163, 178, 202, 268, 329, 371, 411 ở 30 Hz. Nhận ra thế thủ, vung dao, tay phóng phép và trượng chéo. Một số góc thẳng trục lưỡi làm dao găm bị ngắn trên hình.

**Kiểm tra kỹ thuật.** [Số đo](../../logs/motion-metrics.json) ghi 2.747 mẫu mỗi vóc dáng cho 101 clip, ngoài lượt đo bước và mũi kiếm. Kiểm tra hữu hạn, trụ cố định, tiếp đất trên nhóm áp dụng và sự kiện Combo phát lại. Phép đo mặt phẳng tại runtime dùng cùng hàm tính đế, không độc lập. [Kiểm tra lưới riêng](../../logs/fit.json) trên giày greaves cho Walk từ -1,17 tới 1,33 mm. Kiểm tra 67 GLB, 299 blend shape, 48 QA, 2.221 kiểm tra trang bị, 8.838 kiểm tra động lực học và fit-test đều qua. Bản EXE trả 101 clip. Gói sạch mở 8 mẫu và scene mới do EXE lưu. Nhật ký cục bộ logs/motion-test.log, logs/clean-exe-actions.log, logs/actions-export.log.

## Bàn giao và giới hạn

[Scene](../../results/soi-tuyet-motion/character.tscn) · [Công thức](../../results/soi-tuyet-motion/recipe.json) · [Kit](../../release/Aster-Godot-4.8.zip) · [EXE](../../release/Aster-Atelier.exe) · [Video](../../release/Soi-Tuyet-Actions.mp4). Dùng cùng thư mục character. Bản phát hành cũ giữ cục bộ trong .build/motion-original. Để quay lui dùng đồng bộ EXE và ZIP cũ.

Đã thử 5 NPZ Kimodo, luồng FBX qua Blender 5.2 bằng dữ liệu Quaternius và video tự render. Đoạn cũ quay nhiều góc 239/300 khung bị từ chối, đoạn toàn thân cố định 85/85 khung tạo được VideoPose. Chưa có FBX Mixamo thật để xác nhận. Các nguồn riêng không đóng gói. Chưa kiểm chứng đầy đủ tốc độ chơi, độ trượt khi chạy hoặc đổi hướng, dốc, xuyên vải, tương tác vật lý với cốc, bao kiếm và đối thủ, hoặc duyệt mỹ thuật mọi clip. Chưa có motion matching, huấn luyện riêng hoặc ngân sách khung hình của game đích.
