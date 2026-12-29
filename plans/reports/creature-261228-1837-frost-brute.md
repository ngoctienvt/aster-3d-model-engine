# Giáp Sương · bản thử Three.js

- [Ảnh duyệt](../../characters/frost_brute/design.jpg) và [ảnh kiểm tra](../../props/out/frost_brute/next/game/review.jpg). Giữ nắm tay phải, vai lệch, lõi đá tối, vòm thánh đường và gai xiên. Mặt dưới giáp suy ra từ dáng ngoài.
- [GLB](../../props/out/frost_brute/next/game/frost_brute.glb) hướng +Z, Y lên. 24.928 tam giác, 17 xương, 11 mesh, 1.218.472 byte, cao 2,70074 m. Ba atlas 256 × 256 cho màu, phát sáng và ORM. Gán lại shader theo tên body, ice.
- Từ gốc chạy lần lượt `python characters/frost_brute/creature.py`, `python characters/frost_brute/audit.py`, `node characters/frost_brute/check.mjs`. Cần gói trong three và Chrome. Bộ xuất riêng glacier.py giữ pivot của từng mesh. Lệnh props/make.py mặc định dùng rig Blender một thân, không xuất được cấu trúc này.
- [Kiểm tra Aster](../../props/out/frost_brute/next/report.json) dùng measure, judge.faults và compare.alike trên tọa độ bind đã cộng transform node và thu đồng tỉ lệ về khung đo cao 1,35 m. Không đo độ dày SDF hay lông. 319 khối kín, không cạnh hở hoặc tam giác lật. So ink_stone_giant trước 65,5%, nghiêng 55,3%, 45° 74,6%.
- Trước sửa, đường viền trước/nghiêng/sau 75,84/66,51/72,70%. Chỉnh cổ tay, vai, độ sâu giáp và thêm mẫu màu bóng băng để không gán bóng xám thành tím. Sau sửa 85,72/85,87/83,48%. [Ảnh chồng](../../props/out/frost_brute/next/fit.png) theo thứ tự trên, đỏ thiếu, cyan thừa.
- [Validator](../../props/out/frost_brute/next/game/validation.json) 0 lỗi và 0 cảnh báo. Godot 4.8 headless chạy verify.gd với đường dẫn tuyệt đối của GLB sau dấu --, nhận 10 mảnh và thử 0,1 s của mỗi clip. Windows báo lỗi đọc kho chứng chỉ khi khởi động. Không kiểm thử mạng.
- [Đo Three.js](../../props/out/frost_brute/next/game/motion.json) ở 120 Hz. Root đứng yên. Tách xương bàn chân theo root để tránh lún giữa các key. Trượt dưới 0,001 mm trên pha trụ sau khi bù tốc độ walk 0,968 m/s, rush 2,8 m/s. Không tính chân phải chủ động cào đất và lùi về khi quỵ. Leap nâng hông 2,499 m. Có key phụ ở mốc lẻ giữa các khung 30 Hz.
- [Mốc giây](../../props/out/frost_brute/next/game/frost_brute.clips.json) của bốn đòn theo bảng. load là lúc tay bắt đầu tung. Đo cực trị xương tay lần đầu ở 0,60/0,90/0,95/1,05 s. Cho jab nối jab2 ngay, không blend về idle. Jab còn 0,20 s giữ, cộng 0,10 s đầu jab2. Nếu chỉ phát jab, giữ thêm 0,10 s ở khung cuối. Rush không có mốc va chạm cố định trong đề.
- Tháo armor_01 đến armor_10 bằng Object3D.attach trên nhóm nhận để giữ transform thế giới rồi áp vật lý. Các mảnh là con trực tiếp của một xương, không cần skin riêng. Tâm hộp bao cục bộ tại gốc. socket_glint và socket_fist theo tay phải, socket_chest theo ngực. Chưa thử vật lý trong game đích.

## Sửa mặt phẳng trên giáp tay

[Đối chiếu cùng camera](../../props/out/frost_brute/next/game/gauntlet-comparison.png). Bản trước dùng 10.762 tam giác, mỗi tam giác chỉ có một pháp tuyến và một màu. Bản mới dùng vòng 32 đỉnh cho hai tầng giáp, pháp tuyến có trọng số theo góc, dải màu liên tục, đổ bóng tiếp xúc riêng từng mesh và dùng chung đỉnh qua chỉ mục. Kiểm tra trong audit.py đo diện tích có pháp tuyến thay đổi giữa các đỉnh trên armor_08 và armor_09 đạt 100% trên cả hai tấm. Gai giữ cạnh sắc. Bản trước ở before-smoothing cạnh game.

## Bề mặt và vòm băng

[Trước và sau](../../props/out/frost_brute/next/game/ice-comparison.png) · [Ba hướng sáng](../../props/out/frost_brute/next/game/lighting.png). Bản mượt đầu thiếu viền tối, dùng roughness 0,38 toàn giáp. Bản mới có vòm trên hai lớp, viền vát, roughness biến thiên. Bản trước ở before-ice. Giữ nguyên rig, vòng đời giáp và mốc chạm.

Trong meshkit, dùng corner_normals cho từng khối, smooth_part cho Builder. Cạnh vượt góc chọn sẽ tách pháp tuyến. Công thức cũ không gọi hàm giữ nguyên. Dựng lại ink_stone_giant với meshkit tại HEAD và bản sửa, cùng Blender 5.2.2 và rig hiện hành. Cả hai GLB có SHA-256 472a0f743e327d45552a43722515d989fe785edd9da4188ae885457526910c67. GLB lưu từ phiên cũ khác dữ liệu animation, cùng lưới, UV, trọng số và bốn texture. Tái hiện qua python -m unittest discover -s props/tests -p test_surface_normals.py.

## Phiếu còn lại

- Đường viền ba góc dưới mục tiêu 93%. Xem ảnh chồng và chỉnh sculpt trong creature.py.
- Băng sáng phía sau 26,0% so với 34,9% ở concept. Chỉnh độ phủ mảng lưng và surface.py.
- Không có normal map riêng. Cạnh vát dùng hình học. Chưa đo FPS hay kiểm tra xuyên giữa mọi mảnh trên game đích.
