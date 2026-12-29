# Thanh Trúc · kiểm chứng Godot 4.8

Mục tiêu: một rig, ba Phong, nghề hái thuốc. Đã xem characters.png trên trái, style-board.png, qinglu-flat.png và ba front gốc. Ảnh mẫu không cho thấy lưng; theo brief dùng giỏ lưng thay vì ôm trước. [Bảng duyệt](asset-261229-1701-thanh-truc.png): trái lần lượt xanh ngọc, lam, nâu cam; hàng dưới là crop 1:1; phải là studio và preset cũ trước/sau.

## Tách commit

- ENGINE: `godot/character/inkwash.gdshader`, `godot/character/ink-line.gdshader`, `godot/tests/ink-fabric-test.gd`, `docs/agent-guide.md`.
- ASSET: `recipes/cultivation-together/ct-disciple-thanh-truc.json`, `plans/reports/asset-261229-1701-thanh-truc.md`, `plans/reports/asset-261229-1701-thanh-truc.png`.
- Đầu ra ASSET cục bộ: `results/ct-disciple-thanh-truc/` gồm `character.tscn`, `recipe.json`, `front.png`, `back.png`, `portrait.png`. Mang cùng `godot/character/` đã sửa dưới `res://character/`. `results/*/` bị Git bỏ qua; nếu cần đưa vào commit, chọn đích danh năm file. Không sửa hai đệ tử còn lại.

## Phiếu và bằng chứng

Các đường dẫn ảnh sau tính từ `results/ct-ink-evidence/`. `debug.log` ghi cả lần kiểm thử âm và lần chạy lại.

1. `paint.gd` đã gửi uniform nhưng `inkwash.gdshader` chỉ khai báo. Cùng rig trước sửa: `pre-fix/front-277568.png`, `pre-fix/front-426593.png`, `pre-fix/front-ae562e.png` giống từng byte. Phân vùng màu đỉnh tuyến tính của cả hai mặt dải vải và UV cổ giao lĩnh trước lớp thêu, chỉ khi có fabric. Sau: `front-277568.png`, `front-426593.png`, `front-ae562e.png`; thay tiền tố bằng `back`, `iso`, `play` để xem các góc. Chuyển màu rồi xóa fabric khôi phục ảnh không nhuộm trên cùng actor. `ink-before.png` và `ink-after.png` từ `--preset ink` giống từng byte (chính diện studio).
2. `before-thanh-truc.png`, `before-thien-kiem.png`, `before-huyen-co.png` là mốc đầu. Thay yếm bằng `ink-robe` hai lớp cổ, giữ tóc, `ink-ribbon`, `ink-herb-basket`, `ink-gourd` ở slot riêng. Cranium 1, Legs −1, cao 165 cm, 80 xương. Chiều cao lưới đầu theo scale 33,29 cm không tính búi, xấp xỉ 4,96 đầu. Màu cơ sở giấy #F5EDD6 và quần #263334 có biến thiên theo đậm nhạt và ánh sáng.
3. `pre-fix/iso-277568.png`: viền đảo mặt không nở khi chiếu trực giao, che giỏ và dải vải. `ink-line` dùng độ dày thế giới cho camera trực giao, giữ nguyên nhánh bóng đổ. `iso-277568.png` và `play-277568.png`: yaw 45°, nhìn xuống 45°, crop 512 px rộng 12,8 m tương đương 1920 px/48 m, thân chiếu 46,7 px chưa tính chiều sâu. Nhận ra màu đai và khối giỏ; giỏ trống, chưa có lá, hồ lô khó đọc ở zoom chơi. Búi sát mép trên ảnh studio. Chưa thử đám đông, mưa, đêm hoặc duyệt trong game đích.

## Tái hiện từ thư mục gốc

Godot 4.8.stable.mono.official.6b1d9928d, Forward+ Vulkan RTX 3060. `$G` là executable console 4.8 của CultivationTogether. Thư mục bằng chứng cần tồn tại.

```powershell
$name = 'ct-disciple-thanh-truc'
$src = (Resolve-Path "recipes/cultivation-together/$name.json").Path
$proof = (Resolve-Path 'results/ct-ink-evidence').Path
& $G --path godot --resolution 512x512 --audio-driver Dummy --script res://tests/ink-fabric-test.gd -- $src $proof
& $G --path godot --resolution 900x1100 --audio-driver Dummy -- --name $name --recipe $src
$recipe = (Resolve-Path "results/$name/recipe.json").Path
& $G --headless --path godot -- --qa $name --recipe $recipe
& $G --path godot --resolution 448x448 --audio-driver Dummy -- --qa $name --recipe $recipe --focus overview --force
& $G --headless --path godot --script res://tests/wardrobe-test.gd
& $G --headless --path godot --script res://tests/qa-test.gd
```

Mốc `baseline-qa.json` và `before.json`: 165 cm, 1,26 mm, 131483/18235 tam giác. Cuối `headless.json` measured, `gpu.json` review (đã xem `overview.png`), issues rỗng, 144 mẫu, sọ lệch 0 mm, Idle/Salute −0,32 mm, Walk −1,14 tới +1,24 mm. Wardrobe 5015/5015, QA 51/51, GPU ink-fabric failed=false. Không khẳng định tiếp đất tuyệt đối mọi khung.

`recipe.json`: 137303 gần, 18965 xa, vượt trần 8000/2000 khoảng 17,2×/9,5×. `godot/tools/detail.gd` sinh tối đa ba mức chỉ số mỗi surface với ngưỡng 10,5%; đã kiểm tra metadata LOD của áo, đai, ruy-băng và quần. `godot/agent/exporter.gd` cộng mức nhỏ nhất từng mesh, không phải thống kê draw tại 47 px. Cần mesh gameplay giảm lưới ở nguồn và LOD xa riêng, giữ skin và kiểm tra lại ở 40 px/m; chưa đạt ngân sách. Không bake lại thư viện.

Hoàn tác riêng: dùng công thức `before.json` xuất dưới tên mới với shader gốc từ revision trước thay đổi; không sửa scene bằng tay. Khi đổi bảng màu hoặc UV của thư viện, chạy lại phép thử GPU và duyệt vùng cổ, đai, tà, ruy-băng.
