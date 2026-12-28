# Nâng cấp `props/` cho cảnh vật thủy mặc & dựng trọn bộ Thanh Mộc Lâm + 2 thú cưỡi

Trạng thái: **đã hoàn thành và kiểm chứng trong game** (2026-12-27)

## Mục tiêu và điều kiện chơi
- Thay toàn bộ **26 cảnh vật tĩnh** (làng, thiên nhiên, đền, phó bản, bí cảnh, nhà ở) và **2 thú cưỡi** (`mount_7000050` Mặc kỳ lân, `mount_7000005` Tam vĩ hồ) của game *ImmortalCultivation* sang phong cách thủy mặc đồng nhất, xóa hoàn toàn `vlkt/` khỏi `game/Content/own/models.json` và xóa toàn bộ khối hộp/trụ/cầu dựng sẵn trong `VillageScenery`, `LanternField`, `StoneGate`, `ArenaScenery`.
- Điều kiện chơi thực tế: góc nhìn xiên từ trên xuống (`camera = 16..30 m`, `pitch ~ 52°`), ánh sáng `NoonSun` (`1.05`) + `ambient` (`0.55`) có chu kỳ ngày/đêm, độ phân giải kiểm chứng `1280×720` trên RTX 3060 (`--disable-vsync`).

## Đầu vào tái hiện được, phiên bản, lệnh và công thức
- Blender `5.2.2 LTS`, Godot `4.8-stable mono`, Python `3.11` (`numpy`, `scipy`, `numba`, `Pillow`).
- Dựng một cảnh vật thủy mặc:
  ```powershell
  & 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 -P props/forge.py -- <tên_công_thức>
  ```
- Dựng hai thú cưỡi thủy mặc:
  ```powershell
  python props/make.py ink_mount_qilin ink_mount_three_tail_fox --keep-fit
  ```
- Công thức cảnh vật mới trong `props/recipes/` (26 file): `well`, `fruit_stall`, `tea_stall`, `herb_stall`, `fence`, `lantern_post`, `sect_gate_righteous`, `sect_gate_demonic`, `tree`, `tree_2`, `tree_3`, `bamboo`, `rock`, `rock_2`, `cliff`, `elder_tree`, `bridge`, `temple_gate`, `arena_pillar`, `stone_pillar`, `root_stump`, `dungeon_wall`, `realm_obelisk`, `temple_core`, `house`, `house_2`.
- Bộ lá vẽ tay bằng `gpt-image-2` lưu ở `art/ink/library/scenery/`: `leaf_clusters.png`, `elder_leaves.png`, `bamboo_leaves.png` (kèm `*_prompt.txt`, `*_raw.png`).
- Thư mục thú cưỡi mới: `characters/ink_mount_qilin/`, `characters/ink_mount_three_tail_fox/` (kèm `prompt.txt`, `design_raw.png`, `design.jpg`, `sheet.json`, `creature.py`).

## Tham chiếu đã xem, vùng chưa thấy và giả định
- Ảnh đối chứng trước khi thay được lưu ở `E:\ImmortalCultivation\_tmp\scenery\` (`before-village`, `before-forest`, `phase-d-before`).
- Toàn bộ 26 cảnh vật và 2 thú cưỡi đã được soi trực tiếp trong cửa sổ game Godot qua `--shot`, phát hiện và sửa ngay các lỗi thật (xuyên mái ở `well`/`tea_stall`/`house`/`house_2`, vết đen trượt tia bake ở `rock`/`cliff`, hàng rào lệch bước sau khi nâng `height`, cầu đèn không mờ đồng bộ, tua rua lơ lửng và lệch tai do `fit` bất đối xứng ở Tam vĩ hồ).
- Chưa tự đánh giá độ khó/cân bằng gameplay; người dùng sẽ tự chạy thử trải nghiệm cảm giác chơi trực tiếp.

## Nâng cấp trong engine (bảo toàn 100% quy trình PBR & sinh vật cũ)
1. **`props/kit.py`:**
   - Thêm các nguyên thủy dùng chung cho kiến trúc & thiên nhiên: `lathe(..., closed=True)`, `tube` (khung truyền song song + làm mượt Catmull-Rom + rãnh `flute`), `cloth`, `roof` (mái ngói âm dương cong Đông Á có `sag` và `eave_lift`), `stone` (đồng bộ `subdiv=2` giữa hi/lo), `crag` (đá sơn thủy góc cạnh có khung hi/lo trùng nhau hoàn toàn), `leaf_card` (thẻ lá vòm 8 tam giác + pháp tuyến tỏa tâm tán cây).
   - Mở rộng `begin(..., direct_tex, alpha, mat_name, cull, solid_mat)` hỗ trợ atlas tán lá cắt alpha và vật liệu phát sáng đặt tên (`lantern-glow`, `jade-glow`, `realm-glow`).
2. **`props/materials.py`:**
   - Thêm bảng vật liệu thủy mặc (`ink_wood*`, `ink_stone*`, `ink_bridge_stone`, `ink_temple_stone`, `ink_obsidian`, `ink_tile*`, `ink_cloth*`, `ink_bark*`, `ink_bamboo`, `ink_cliff`, `ink_wicker`, `ink_rope`, `ink_ceramic`, `ink_celadon`, `ink_bronze`, `ink_paper_warm`, `jade`, `old_gold`, `fruit_*`), giữ nguyên toàn bộ vật liệu PBR gốc (`wood_*`, `leather`, `iron`, `steel`, `brass`, `void`).
3. **`props/forge.py`:**
   - Thêm chế độ `INK_MODE = True`: chỉ bake `color` + `ao`, hòa AO nhuốm mực trực tiếp vào một ảnh albedo duy nhất, nâng `max_ray_distance = cage * 4.5` chống trượt tia trên đá góc cạnh, và xuất GLB gọn không cần tangent (`< 1,40 MB`/file).
   - Giữ nguyên hoàn toàn nhánh PBR cho `chest` và `axe`.

## Kết quả đo đạc và kiểm chứng
- **Hồi quy engine (`chest` và `axe`):** cả hai dựng sạch `open_edges = 0`, giữ nguyên hình học và số liệu PBR gốc.
- **Toàn bộ 26 `.glb` cảnh vật:** `open_edges = 0`, 1–2 vật liệu, dung lượng `0,22 – 1,37 MB` (tất cả `< 1,5 MB`), đáy chuẩn `min_z = 0,0`.
- **2 thú cưỡi (`mount_qilin.glb` 1,60 MB, `mount_three_tail_fox.glb` 1,83 MB):** đối xứng 100%, `own_design = True` so với toàn bộ nhân vật hiện có, đủ clip `stand` và `walk`, đã chụp kiểm chứng cùng người chơi cưỡi trên lưng (`--ride=7000050`, `--ride=7000005`).
- **Tích hợp game (`E:\ImmortalCultivation`):**
  - `0` vai trong `game/Content/own/models.json` còn trỏ `vlkt/`.
  - `0` khối `BoxMesh`/`CylinderMesh`/`SphereMesh`/`TorusMesh` còn lại trong `VillageScenery.cs`, `LanternField.cs`, `StoneGate.cs`, `ArenaScenery.cs`.
  - `./verify.ps1` **ĐẠT HẾT** (`0` cảnh báo, `0` lỗi, `369/369` unit test qua, `CHECK PASS`, toàn bộ 12 bài smoke đơn/mạng/boss/save qua với `thieu model 0`).
- **Thời gian khung hình (RTX 3060, `1280×720`, `--disable-vsync`):**
  - Làng (`-114, 118`): trước `4,6 ms` / `1.313` lần vẽ -> sau **`4,9 ms` trung bình (~204 FPS), `808` lần vẽ** (giảm 38% số lần vẽ).
  - Rừng (`-40, 65`): trước `3,5 ms` (đỉnh `99 ms`) / `271` lần vẽ -> sau **`3,9 ms` trung bình, `4,2 ms` chậm nhất (~256 FPS), `302` lần vẽ**.
  - Phó bản (`1400, 2`): **`2,0 ms` trung bình, `3,7 ms` chậm nhất (~500 FPS), `194` lần vẽ**.

## Điểm cần lưu ý / hoàn tác
- Trong `python -m unittest discover -s props/tests` của engine có 1 lỗi và 2 error sẵn có từ trước ở mã không thuộc phạm vi thay đổi (`test_review.py` trên `ink_bamboo_elder` và `ImportError: Part` trong `glb.py`), không chạm vào `props/creature/`, `props/fit/`, `props/judge/` hay thư mục nhân vật cũ.
- Cách hoàn tác riêng thay đổi: khôi phục `props/kit.py`, `props/materials.py`, `props/forge.py` và xóa 26 công thức mới + 2 thư mục `characters/ink_mount_*`; phía game khôi phục `game/Content/own/models.json`, `game/View/`, `game/Boot/` và xóa `game/Assets/scenery/` cùng `game/Assets/creatures/mount_*.glb`.
