# ct_store — Kho lương 2×2 | 29/12/2026

ASSET: chỉ sửa `props/recipes/ct_store.py`. ENGINE: không đổi, giữ nguyên `props/check.py`.
Mốc: [hai ô dưới trái](ct-sample-baseline-iso.png). [Sau lượt 1](ct_store-after.png) · [Godot JSON](ct_store-after.png.json) · [chuẩn bếp/giếng](ct_stove-after.png).

- Mái: đầu hồi đặc xuyên mặt cong ở mốc cũ. Thay bằng giằng xiên và trụ giữa trong `roof`; ảnh mới không còn đầu gỗ lộ trên ngói. Dùng lại sóng ngói `ql_tile`.
- Cắt mái: bỏ thân hộp và đai xuyên phòng, dựng bốn vách ván, sàn nâng, cửa đôi, hai bao và một thùng trong kho. Ngoài có bậc gỗ, hai bao buộc trái, ba thùng nẹp phải và bó lúa. Vách gần vẫn che một phần sàn và bao thứ hai ở góc 45°; chưa thử hạ tường/chọn NPC trong game.
- Vật liệu: cột vuông kê đá, sân lát 6×6, atlas 768 → 2304. Đối chiếu trực quan với `assets.png` góc trên phải và bếp/giếng; mặt sau không có ảnh mẫu.

Blender 5.2.2 LTS → `python props/check.py ct_store` → Godot 4.8 stable mono Forward+ RTX 3060, `iso-proof.gd` 1280×960, 6 ô, `failed=false`. Godot nhận `body`, `roof`, min_y = 0.

`props/out/ct_store/check.json`: 1.304 → 3.295 tam giác; 0,5/0,6/0,6 → 1,5/1,5/1,6 px/cm. UV dùng 53,6%, chồng 0 px, cạnh hở 0, mặt rỗng 0, `issues: []`, grounded và footprint đạt.
`props/out/ct_store/report.json`: min_z = 0; 2×2 ô × 1,5 m; thân 2,940 × 2,941 m, mái 3,341 × 2,763 m, nhô tối đa khoảng 0,171 m mỗi bên so với lưới 3 m (giới hạn 0,375 m).
Đầu ra: `props/out/ct_store/ct_store.glb` (4,65 MB), `props/out/ct_store/ct_store_color.png`; log `props/out/ct_store/store-pass1.log`.
