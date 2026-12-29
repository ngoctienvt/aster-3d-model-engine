# Chuyển động dùng chung cho Three.js

## Đã làm
- `three/motion/`: đọc 84 clip UAL, retarget theo tên xương, 17 động tác và 4 thế đứng, chạy dựng bằng thế chính, IK chân và tay cầm, khựng, giật mình, nhìn theo, lò xo tóc/vải.
- `character.js`, `studio.js`, `preview.mjs`: trình xem chọn và phát được các chuyển động này.
- `export.mjs`: chép sang dự án khác. Coop RPG đang dùng.

## Bằng chứng
- `motion.test.mjs` + `character.test.mjs`: 19/19.
- Trình xem: nhân vật do engine sinh (80 xương) phát được `blades.1` và Sprint Loop, không lỗi console.
- Xem ảnh từng khung: Iuno, Augusta, Shorekeeper (Biped), Denia (MMD).
- Trong Coop RPG: khoảng 60 FPS, 1 người, 2 quái.

## Giới hạn
- Godot chưa đổi và chưa kiểm lại.
- Lò xo không va chạm với thân: tóc, váy có thể xuyên nhẹ.
- Rig Mixamo và Humanoid chỉ nhận theo tên xương, chưa thử với model thật.
