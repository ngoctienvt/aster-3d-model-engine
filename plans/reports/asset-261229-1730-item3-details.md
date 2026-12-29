# Mục 3 · Bao lúa và nền Thanh Lục — đã sửa và kiểm tra lại, 2 vòng tạo hình

- ENGINE: `props/kit.py` — `sack` thay tiết diện tròn bằng thân vuông mềm, đáy bè, nếp gấp, cổ lệch và dây tùy chọn. `stone_plinth` chia phiến vát góc, so le theo seed cố định, thêm cỏ và sỏi.
- ASSET: `props/recipes/ct_well.py`, `props/recipes/ct_stove.py`, `props/recipes/ct_store.py`. Bỏ đế liền; Kho bỏ đai hình trụ, hạ dáng bao ngoài. Không sửa mái, vật liệu hay check.py.
- [Mục 2](item2-roof-after.png) → [Mục 3](item3-details-after.png), đối chiếu assets.png và qinglu-flat.png: hai bao trái thang không còn vai tròn đều như chum. Vòng hai xoay dây về trước, hạ cỏ gần khe. Giếng mất đĩa tròn, Bếp/Kho mất viền thẳng liền khối. Cỏ còn thưa hơn mẫu, vân sợi và sỏi khó đọc ở ô 320 px. Chưa thử ghép sân game. Mặt đá cao khoảng 9/11 cm, đáy tại 0.

|Mẫu|Ô|Tam giác trước → sau|min_z m|grounded_ok / footprint_ok|issues|
|---|---|---|---|---|---|
|ct_well|1×1|2176 → 3391|0|true / true|[]|
|ct_stove|2×1|3042 → 4836|0|true / true|[]|
|ct_store|2×2|3583 → 7390|0|true / true|[]|
|frozen_pine_dead|—|1548 → 1548|-0.0017|— / —|[]|

Blender 5.2.2: `blender -b --factory-startup --python-exit-code 1 -P props/forge.py -- NAME` rồi `python props/check.py NAME` trong PowerShell có NumPy/Pillow. Xem `props/out/NAME/{report.json,check.json,NAME.glb}`, log `item3-details-build.log`. Cả bốn zero_area, open_edges, uv_overlap_px đều 0. Godot 4.8 Mono `iso-proof.gd` 1280×960: 3 cặp có/không mái, failed=false. Hoàn tác đồng bộ helper và ba công thức rồi dựng lại nếu cần.
