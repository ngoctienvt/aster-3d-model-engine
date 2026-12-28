# Linh Tiêu • Tiên tử Chibi (`xian`)

Trạng thái: **đã sửa và kiểm tra lại** (mẫu hoàn thiện trên mã nguồn Godot 4.8 Forward+, chưa duyệt mỹ thuật trên máy đích).

## Mục tiêu và điều kiện chơi
- Tạo nhân vật 3D chibi tiên tử từ ảnh tham khảo (`media_1798222271635_05660d3e.jpg`) bằng Aster Atelier, **loại bỏ hoàn toàn các phụ kiện/đạo cụ đi kèm ngoài thân** (kiếm bay phát sáng, pháp trận, dải lụa bay lơ lửng, đế tượng tròn).
- Giữ ngôn ngữ tạo hình chibi (~2.4–2.6 đầu, chiều cao sọ 68 cm, `Junior=1.0`, `Cranium=1.0`, `Legs=-0.42`): đầu tròn má phúng phính, mắt hổ phách lớn có viền đỏ đuôi mắt, hoa điền 5 cánh đỏ giữa trán, tóc đen búi cao kèm bím tóc hai bên, hai lọn mái bạc trắng chẻ ngôi giữa, tóc sau buông dài, Hán phục giao lĩnh xanh chàm thêu phượng/vân vàng, áo lót kem xếp ly, tay áo rộng lót kem, đai đỏ thắt nơ khóa vàng, hài thêu vân.
- Các món trang sức gắn trên trang phục (`jewels="lotus-pin"` trâm liên hoa + khuyên tai; `pouch="jade-pendant"` ngọc bội + tua đỏ) được tách vào đúng slot tháo lắp độc lập để có thể tháo rời bằng `actor.equip("jewels", "")` / `actor.equip("pouch", "")` khi cần.
- Phần khuất (lưng áo, tóc sau, gót hài, biên hoa văn lưng váy) được suy dựng đồng bộ với ngôn ngữ mặt trước.

## Đầu vào tái hiện và phiên bản
- Engine: Godot `4.8.stable.official.6b1d9928d` (Vulkan 1.4.341 Forward+, NVIDIA GeForce RTX 3060).
- Công thức: `results/linh-tieu/recipe.json` · Scene: `results/linh-tieu/character.tscn` · Tài nguyên: `godot/character/` (đồng bộ 78 mảnh, 44 xương).
- Lệnh dựng lại từ nguồn:
  ```powershell
  python forge/xian_tex.py
  & $G --headless --path godot --script res://tools/bake_xian_tex.gd
  python forge/build.py
  & $G --headless --path godot --script res://tools/bake.gd
  & $G --path godot --resolution 900x1100 --audio-driver Dummy -- --name linh-tieu --preset xian
  ```

## Vấn đề đã phát hiện, nguyên nhân và sửa ở nguồn
1. **Chưa hỗ trợ tỷ lệ chibi sâu khi mặc Hán phục (`godot/character/stature.gd`, `godot/character/slots.gd`)**
   - Trước: `Stature` bỏ qua `Cranium`/`Legs` khi `Junior=1.0` (`head_ratio` tối đa 1.78), và `CHILD_OPTIONS` không cho phép mặc Hán phục.
   - Sửa: cho phép `Cranium` và `Legs` điều biến cả nhóm `child` (giữ nguyên 100% giá trị cũ khi bằng `0`), bổ sung 4 món Hán phục kín đáo (`hanfu`, `drape`, `cloud-skirt`, `slippers`) vào `CHILD_OPTIONS`.
2. **Thiếu shader bán thực cách điệu bề mặt sứ/gấm/ngọc (`godot/character/stylized.gdshader`, `godot/character/paint.gd`, `godot/character/wardrobe.gd`)**
   - Bổ sung nhóm vật liệu `CHIBI` ở cuối `Slots.MATERIALS` (`porcelain`, `chibi-skin`, `chibi-eye`, `brocade`, `tress`, `jade`) cùng bản đồ 1024×1024 nén (`xian-face.res`, `xian-robe.res`) cho hoa điền, viền mắt đỏ, hoa văn phượng/mây kim loại vàng và đồng bộ màu da cổ/tay qua `_match_complexion()`.
3. **Lỗi hình học qua 3 vòng kiểm tra trực tiếp trên Godot GPU (`forge/xian.py`, `forge/xian_tex.py`)**
   - Vòng 1 → 2: Sửa lỗi broadcast UV gây lỗi import GLTF (`_const_uv`), sửa ngọc bội xuyên vạt váy bằng cách neo trực tiếp trên hàm `_chibi_drape(..., offset=6.4)`, đảo lại bố cục phượng hoàng nổi bật đúng chiều ở vạt trước, thu gọn bím tóc ôm sát da đầu, bỏ đầu ống cụt ở mái tóc và bỏ mảng cam đặc trên cổ tay áo.
   - Vòng 2 → 3: Thay cánh trâm dựng đứng thành vương miện liên hoa uốn sợi mảnh ôm lấy viên ngọc bích, hạ búi tóc vừa khung hình, bỏ tấm tóc phẳng cắt ngang sau lưng và thay bằng 2 lớp lọn tóc uốn so le tự nhiên.

## Bằng chứng đo và kiểm thử
- Ảnh cuối (Vòng 3): [Toàn thân](../../results/linh-tieu/front.png) · [Chân dung](../../results/linh-tieu/portrait.png) · [Mặt sau](../../results/linh-tieu/back.png) · [Cận mặt & chớp mắt](../../logs/qa/linh-tieu/face.png) · [Chuyển động](../../logs/qa/linh-tieu/motion.png).
- Số đo QA (`linh-tieu-replay`): `height_cm = 68.0`, `skull_error_mm = 0.0`, `worst_foot_mm = 0.48` trên 144 khung hình (`Idle`/`Walk`/`Salute`), `160.666` tam giác gần / `28.416` tam giác xa, 44 xương, 102 animation clip.
- Đối chứng nhân vật khác (`--text "Tiên tử chibi mặc giao lĩnh cao 80 cm"`): `height_cm = 80.0`, `worst_foot_mm = 0.57`, không lỗi.
- Kiểm thử hồi quy toàn bộ engine:
  - `python forge/verify.py`: 78 mảnh, 353 blend shapes, tiếp đất đạt chuẩn (`Walk` max `1.33 mm`).
  - `motion-test`: `failures=0` · `contact-test`: `errors=0` · `qa-test`: `checked=48 failed=0` · `wardrobe-test`: `passed=2522 failed=0` · `fit-test`: `failures=0` · `dynamics-test`: `checked=8838 failed=0` · `portrait-test`: `failures=0`.

## Điểm còn yếu / chưa kiểm tra
- Chưa đo tốc độ khung hình (FPS/draw call) trong dự án game sạch với nhiều nhân vật cùng lúc và chưa đóng gói lại bản EXE/ZIP phát hành (`release/`).
- Bộ nhận dạng ảnh (`recognise.gd`) chưa được huấn luyện thêm nhãn cho bộ `xian` mới; khi tạo bằng lệnh dùng `--preset xian`, `--recipe results/linh-tieu/recipe.json` hoặc `--text "Tiên tử chibi ..."`.
- Ở các động tác chiến đấu gập gối/nằm mạnh (ví dụ `Dodge`, `Death`, `Sitting`), vạt váy rộng chưa có mô phỏng vải động (cloth sim) nên có thể có xuyên nhẹ ở góc gập cực đại.
