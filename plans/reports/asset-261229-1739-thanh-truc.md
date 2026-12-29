# Thanh Trúc · 29/12/2026 · hai vòng

Mốc `asset-261229-1701-thanh-truc.png` → `item4-thanh-truc-after.png` (đã mở): từ trái sang phải 277568, 426593, ae562e trên **một** actor; hàng trước, sau, pitch/yaw 45°, 40 px/m. Dùng camera và đèn của ink-fabric-test, không tô lại ảnh. Không xuất hai nhân vật khác.

- Búi hai tầng, mái ngang → `ink-hair-bui-nho` + `ink-fringe-hai-loc-dai`, hai dây mảnh. Cổ chéo và đai cũ đổi màu đồng bộ với dây, tay và tà.
- Tay hẹp và ủng thêu vàng → tay chuông viền Phong, quần phồng, giày thấp đế sáng. Dùng UV ngoài vùng thêu, không sửa shader. Vòng hai tránh vùng UV cổ áo gây sọc giữa tà sau và thêm nhánh lá phía trước.
- Giỏ trống → 23 lá nhô trên vành, thấy ở góc 45°. Khác tranh trên trái: vẫn đeo lưng thay vì ôm hông, tóc mai thẳng hơn, cổ chéo dạng X; không đổi tư thế cầm. Chưa duyệt mọi hoạt ảnh hay đo phần trăm kim tuyến.

## ENGINE
- `forge/build.py`, `forge/ink_field.py`, `forge/ink_outfits.py`, `forge/morph.py`, `godot/character/slots.gd`, `docs/agent-guide.md`.
- `models/parts.json`, `models/ink-field-*.glb`, `godot/character/parts/ink-field-*.res` (basket, shoes, skirt, sleeves, ties). Bake/measure cũng ghi `godot/character/lyra.tscn`, `logs/poses.json` — kiểm riêng khi tách commit.

## ASSET
- `recipes/cultivation-together/ct-disciple-thanh-truc.json`, `plans/reports/item4-thanh-truc-after.png`, báo cáo này.
- `results/ct-disciple-thanh-truc/`: character.tscn, recipe.json, front.png, back.png, portrait.png. Dùng cùng res://character/ đã bake. Bằng chứng cục bộ `results/item4/debug.log` và ảnh từng góc.

## Kiểm chứng
- `python forge/build.py --only ink-field-sleeves ink-field-skirt ink-field-shoes ink-field-ties ink-field-basket` → bake.gd → measure.gd (144 mẫu hữu hạn) → forge/verify.py: 207 GLB, 664 blend shapes. Verify đo greaves; số giày mới lấy từ QA riêng.
- Godot 4.8 stable mono, Vulkan RTX 3060. Wardrobe 5105/5105, QA 51/51, ink-fabric failed=false (đổi rồi bỏ màu). `--preset ink` trước/sau bằng nhau toàn bộ metrics: 168 cm, 266922 tam giác, lệch chân 1,27 mm. Không khẳng định pixel tuyệt đối.
- `logs/qa/ct-disciple-thanh-truc/report.json`: review, issues rỗng; 165 cm, đầu 33,29 cm (4,96 đầu), sọ 0 mm; Idle/Salute −0,32 mm, Walk −1,14…+1,24 mm, 144 mẫu. Đế gốc Y=0, không đúng 0 tuyệt đối khi chạy. Mốc 137303/18965 → 124426/17480 tam giác gần/xa; vẫn vượt ngân sách 8000/2000.
