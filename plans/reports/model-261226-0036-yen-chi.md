# Yên Chi • Nữ kiếm khách

Dựa trên ảnh 864 × 1152 do người dùng cung cấp. Giữ trâm bạc, tóc buộc cao, áo chàm xanh, kiếm thẳng, đai và ngọc bội. Lưng và góc nghiêng được suy dựng. Ưu tiên thần thái và da ở cự ly chân dung.

| Vùng | Cần giữ | Quan sát | Nguồn xử lý |
|---|---|---|---|
| Mặt | Mí hẹp, da ấm, môi rõ | Bản đầu có vệt tóc in lên má, đã giới hạn vùng lấy màu. Da còn mịn và mí sắc hơn mẫu. | visage.py, sculpt.py |
| Tóc | Tóc đuôi ngựa, trâm bạc | Lọn còn dày và bóng, phần đỉnh tóc bị chia múi | wuxia.py |
| Tà và đai | Nhận ra ngọc và vỏ kiếm cả khi thu nhỏ | Thấy rõ khi đứng. Chưa kiểm tra xuyên vải ở mọi động tác | wuxia.py |

[Ảnh trước](../../logs/yen-chi/before.png) · [Kết quả](../../results/yen-chi/check.png) · [Mặt](../../results/yen-chi/face.png) · [Chuyển động](../../results/yen-chi/motion.png) · [Số đo](../../results/yen-chi/report.json)

Godot 4.8 stable, Vulkan Forward+ RTX 3060. Dựng lại từ công thức được 169 cm, 44 xương, 280312 tam giác gần và 42932 xa. Sai lệch tiếp sàn tối đa 1,30 mm trên 144 mẫu. Không suy ra FPS hay chất lượng mỹ thuật từ chỉ số này. Chạy headless trong sandbox có cảnh báo kho chứng chỉ Windows. Chạy GPU không báo lỗi. Đã kiểm tra scene, camera, đèn, phím F, Space, R và CRC gói.

## Tái hiện

Mở [project riêng](../../results/yen-chi/godot/project.godot) và nhấn F6 khi mở preview.tscn hoặc F5. Kéo chuột trái để xoay, dùng con lăn để zoom, F đổi cận mặt, Space đổi đứng và đi, R đặt lại. Dùng cả thư mục character của gói. Các ID dahlia, coiled, pins, silk, bells, lotus, greaves, saber và belt trỏ tới biến thể riêng trong gói. Không ghi đè thư viện chung.

Để dựng từ nguồn, dùng Godot 4.8 console theo docs/agent-guide.md. Từ gốc kho chạy các lệnh sau với biến $G đã thiết lập. File ảnh cắt chỉ dùng khi sinh màu đỉnh và không cần khi chạy game.

~~~powershell
python results/yen-chi/sculpt.py
& $G --headless --path logs/yen-chi/godot --script res://bake-custom.gd
& $G --headless --path logs/yen-chi/godot -- --qa yen-chi-replay --recipe "$pwd/results/yen-chi/godot/recipe.json"
& $G --path logs/yen-chi/godot --resolution 1080x1320 --audio-driver Dummy -- --name yen-chi --recipe "$pwd/results/yen-chi/godot/recipe.json"
~~~

Nhật ký nằm trong logs/yen-chi. Scene dựng lại nằm trong logs/yen-chi/results/yen-chi. Gói bàn giao giữ riêng bộ tài nguyên và trình xem. Chưa duyệt mỹ thuật trên máy đích.
