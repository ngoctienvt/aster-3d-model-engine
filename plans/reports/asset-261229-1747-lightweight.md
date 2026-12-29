# Thanh Trúc · xuất scene nhẹ

ENGINE: `godot/tools/export_game.gd`, `godot/tools/cultivation-export.gd`, `godot/tests/cultivation-export-test.gd`, `docs/agent-guide.md`.

ASSET: `results/ct-disciple-thanh-truc-game/` (bị gitignore: near.scn, far.scn, report.json); `plans/reports/item5-lightweight-after.png` và phiếu này. Dùng `res://character/` cùng phiên bản. Không tạo đệ tử khác.

|Scene|Tam giác toàn bộ|Xương|
|---|---:|---:|
|Gốc|124426|80|
|near.scn|7837|80|
|far.scn|1973|80|

Mốc `recipes/cultivation-together/ct-disciple-thanh-truc.json`. LOD tự sinh làm mất tay và rách biên tà; profile gộp cạnh theo sai lệch mặt phẳng và biên, giữ riêng hai mặt lá, lấy đồng bộ chỉ số morph và skin. Chạy mục 5 agent-guide rồi `& $G --path godot --resolution 448x448 --audio-driver Dummy --script res://tests/cultivation-export-test.gd -- $src $out.FullName`.

Godot 4.8 stable Forward+ RTX 3060, nạp lại từng scene; 12 mẫu mỗi Idle/Walk/Slash, 4 trọng số/đỉnh, kiểm tra bind và tổng. Đổi fabric 277568, 426593, ae562e cùng instance từng mức. Iso 45°/45°, 40 px/m, crop không phóng; Reinhardt white 2 exposure 0.62, đèn 1.4. Không kiểm tra mọi khung hình hoặc máy khác. Chi tiết mặt, lá và thêu giảm ở xa. GLB mặc định trước/sau 59496 tris, trùng byte.

```text
Godot Engine v4.8.stable.official.6b1d9928d - https://godotengine.org

body cloth 4392 -> 540 target 540
body ink-skin 9192 -> 779 target 780
arms ink-cloth 6952 -> 939 target 940
back ink-prop 6000 -> 949 target 950
back ink-cloth 216 -> 100 target 100
belt ink-cloth 4032 -> 189 target 190
belt ink-prop 1280 -> 94 target 95
boots ink-cloth 952 -> 410 target 410
fringe ink-hair 2766 -> 339 target 340
hair ink-hair 15016 -> 560 target 560
head ink-face 41920 -> 1050 target 1050
head ink-skin 4320 -> 200 target 200
jewels ink-cloth 1664 -> 138 target 140
skirt ink-cloth 11648 -> 810 target 810
top ink-cloth 14076 -> 740 target 740
GAME_EXPORT near triangles=7837
Godot Engine v4.8.stable.official.6b1d9928d - https://godotengine.org

body cloth 4392 -> 145 target 145
body ink-skin 9192 -> 165 target 165
arms ink-cloth 6952 -> 244 target 245
back ink-prop 6000 -> 280 target 280
back ink-cloth 216 -> 39 target 40
belt ink-cloth 4032 -> 54 target 55
belt ink-prop 1280 -> 29 target 30
boots ink-cloth 952 -> 112 target 112
fringe ink-hair 2766 -> 84 target 85
hair ink-hair 15016 -> 135 target 135
head ink-face 41920 -> 180 target 180
head ink-skin 4320 -> 50 target 50
jewels ink-cloth 1664 -> 39 target 40
skirt ink-cloth 11648 -> 219 target 220
top ink-cloth 14076 -> 198 target 200
GAME_EXPORT far triangles=1973
Godot Engine v4.8.stable.official.6b1d9928d - https://godotengine.org
Vulkan 1.4.341 - Forward+ - Using Device #0: NVIDIA - NVIDIA GeForce RTX 3060

full triangles=124426 bones=80 weight_error=0.00004581618123
full Idle max_rad=0.17778590321541
full Walk max_rad=0.91129887104034
full Slash max_rad=1.78392004966736
near triangles=7837 bones=80 weight_error=0.00004578870721
near Idle max_rad=0.17778590321541
near Walk max_rad=0.91129887104034
near Slash max_rad=1.78392004966736
far triangles=1973 bones=80 weight_error=0.00004576519132
far Idle max_rad=0.17778590321541
far Walk max_rad=0.91129887104034
far Slash max_rad=1.78392004966736
Godot Engine v4.8.stable.official.6b1d9928d - https://godotengine.org

  ink-face 41920 -> 10480
  ink-skin 4320 -> 4320
  ink-hair 62314 -> 7788
  ink-cloth 130396 -> 32598
  ink-prop 25888 -> 2418
GAME_EXPORT {"bind_height":1.66420711207195,"bind_low":0.0,"faces":[],"file":"D:\\3D Model Engine\\results\\item5-after.glb","triangles":59496}
Default GLB identical SHA256 5fdcbfeef34c816937c39938f25735c085c641d4d5a2cce49ba6d81cf9e81a43
Peak RGB 253
```
