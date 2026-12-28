# Nâng cấp thân dùng chung (`body`), shader da anime, mũ `tide-veil`, tư thế `Idle` và mật độ lưới

Trạng thái: **đã sửa và kiểm tra lại** trên Godot `4.8-stable` Forward+ (NVIDIA GeForce RTX 3060).

- **Mục tiêu và điều kiện chơi:** Khắc phục 5 điểm yếu đo/quan sát được trên mẫu `shorekeeper` (`tide-*` + đầu `anime` + tóc `anime-mist`, 168 cm) ở góc nhìn toàn thân, cận cảnh, mặt sau và chuyển động (`Idle`, `Walk`, `Salute`, `Run`, `Cast`), đồng thời giữ tương thích ngược cho toàn bộ thư viện nhân vật cũ.
- **Đầu vào tái hiện:** Preset `--preset shorekeeper`, công thức trong [report.json](../../results/shorekeeper-review/final/report.json), ảnh mốc trước lưu riêng tại `results/shorekeeper-review/before-upgrade/`.
- **Các sửa đổi dùng chung tại nguồn:**
  1. [forge/anatomy.py](../../forge/anatomy.py): Tăng mật độ vòng lưới quanh khớp gối (`y=42..56.5`) và khuỷu tay (`y=105..117`), điêu khắc khối giải phẫu an toàn theo hướng thu vào trong giới hạn quần áo (xương bánh chè, hốc khoeo, thuôn đùi trong, thon cẳng/bắp tay, bàn tay và ngón tay mảnh có độ cong tự nhiên giữ nguyên độ rộng `tube` 8/9 cho `grasp.py`), bổ sung đổ bóng đỉnh cho vùng đùi dưới váy, đầu gối, khuỷu tay và xương quai xanh. **Hưởng lợi:** mọi nhân vật dùng `body`.
  2. [godot/character/toon.gdshader](../../godot/character/toon.gdshader): Trong nhánh `anime_style && layer==3` (da thân anime), bổ sung khối trụ mềm, dải chuyển sáng–tối ấm (SSS coral-peach), viền sáng rim light tách nền và cho phép bóng đổ định hướng (`self_shadow`) thể hiện rõ hơn. Nhân vật không bật `anime_style` giữ nguyên.
  3. [forge/tide_veil.py](../../forge/tide_veil.py): Hàn pháp tuyến mượt dọc đường sống lưng mũ (`u=1`) giữa hai vạt `PEARL` và `INDIGO`, cân chỉnh chuyển sắc vùng lưng mũ để không gãy mảng đen–trắng, kéo đường viền bạc dọc trọn sống lưng mũ.
  4. [forge/tide_veil.py](../../forge/tide_veil.py), [forge/tide_wings.py](../../forge/tide_wings.py), [forge/tide_coat.py](../../forge/tide_coat.py), [forge/tide_gown.py](../../forge/tide_gown.py), [forge/mist.py](../../forge/mist.py): Tối ưu phân chia lưới thừa trên 9 mảnh `tide-*` và `anime-mist` mà vẫn giữ sắc nét đường viền.
  5. [godot/tools/motion.gd](../../godot/tools/motion.gd): Thả lỏng tư thế đứng mặc định `Idle` (hạ nhẹ vai `Clavicle`, khép nhẹ cánh tay vào thân, tăng nhẹ độ gập khuỷu và cổ tay mềm; giữ nguyên `Walk` và `Salute`). **Hưởng lợi:** mọi nhân vật dùng `motion.res`.
- **Số đo trước / sau và kiểm thử:**
  - Tổng số tam giác `shorekeeper` (đo headless QA): `171.984` → **`102.924`** (**-40,2% / -69.060 tam giác**), `foot_mm = 1.28 mm`, `height_cm = 168.0 cm`, thời gian đo `76 ms` → `60 ms`.
  - Chi tiết mảnh chính: `tide-veil` `30.622` → `12.650`, `anime-mist` `28.000` → `13.024`, `tide-silk` `19.400` → `9.500`, `tide-hem` `16.056` → `7.452`, `tide-sleeves` `12.124` → `6.284`, `tide-shoes` `10.352` → `5.992`.
  - Đối chứng: `upgrade-control-wolf` (`foot_mm = 1.4 mm`, `176.0 cm`), `upgrade-control-anime` (`foot_mm = 1.25 mm`, `163.0 cm`).
  - Kiểm thử đã chạy đều đạt `0` lỗi: `forge/verify.py` (196 GLB, 634 blend shape), `motion-test` (`failures=0`), `contact-test` (`errors=0`), `fit-test` (`failures=0`), `wardrobe-test` (`passed=4907, failed=0`), `dynamics-test` (`checked=8838, failed=0`), `qa-test` (`checked=48, failed=0`), `anime-light-test` GPU (`tracked=4/4, checked=45, failed=0`), `shorekeeper.gd final` GPU (`views=14, failed=0`).
- **Ảnh kiểm chứng cùng điều kiện:** [So sánh trước/sau](../../results/shorekeeper-review/upgrade-compare.png) (hàng trên: trước, hàng dưới: sau) và [Bảng 7 góc sau nâng cấp](../../results/shorekeeper-review/upgrade-sheet.png).
- **Điểm chưa đạt hoặc chưa kiểm tra:**
  - Chưa thêm xương ngón tay riêng vào rig 44 xương (bàn tay hiện thon hơn và vẫn dùng morph `GripL`/`GripR` khi cầm đồ).
  - Chưa giảm tam giác trên đầu `anime` (`23.552` tam giác) để tránh đụng UV/SDF đã chốt; tổng mẫu `shorekeeper` hiện `102.9k` gần camera và dùng LOD xa khi lùi.
  - Chưa đóng gói lại `release/Aster-Atelier.exe` / `release/Aster-Godot-4.8.zip` và chưa đo FPS nhiều nhân vật đồng thời trong scene game.
