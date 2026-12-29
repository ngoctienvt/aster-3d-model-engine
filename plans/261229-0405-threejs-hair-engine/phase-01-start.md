---
phase: 1
title: "Lập bộ mẫu và đo hiện trạng"
status: pending
priority: P1
dependencies: []
---

# Lập bộ mẫu và đo hiện trạng

## Kiểm kê mẫu kỹ thuật Shorekeeper

Trong `.build/Three-js-Anime-Shader/`, kiểm tra trực tiếp `assets/models/Shorekeeper.fbx`, thư mục `assets/models/textures/Shorekeeper/` (Hair_D, Hair_LD, Hair_HM, Hair.json và Hair_OL.json), `shaders/fragmentShader.glsl` và mã gán uniform. Đọc README mục License và References. Ghi nguồn, phiên bản hoặc hash, vai trò, quyền còn chưa rõ. Nếu thiếu file, nêu rõ phần chưa xác minh. Không tự tải tài sản thay thế.

- [ ] Lập bảng số liệu tổng hợp về lưới tóc, UV, normal, nhóm vật liệu, xương và trọng số. Tách phụ kiện khỏi phép đo. Ghi dữ liệu có thật và suy luận riêng.
- [ ] Lập bảng texture → kênh → uniform → đoạn shader → hiệu ứng quan sát. Xác nhận bằng loader và phép thử ở bước 6. Tên file không đủ để kết luận. Không tính mẫu tham chiếu này là ca độc lập để chấm engine.

## Mục tiêu

Chứng minh năng lực trên kiểu mới. Không dùng cùng bộ lọn đổi màu để tăng số mẫu. Đọc [quy trình cải tiến](../../docs/improve-engine.md), [HairDeck](../../docs/hairdeck.md) và [phiếu R4](../reports/hairdeck-261229-r4-delivery.md). Lưu git status, hash mã kể cả file chưa theo dõi, thiết bị, lệnh, ảnh và số đo trước sửa.

| Ca | Dùng để làm gì | Dữ liệu |
|---|---|---|
| Vân Tước R4 | Phát triển, tóc cao, mái lệch | [Concept](../../characters/van-tuoc/concept.png), [ảnh sạch](../../characters/van-tuoc/hair-portrait-clean.png), [lọn](../../characters/van-tuoc/cards-r4.json), [viewer](../../results/van-tuoc-r4/viewer.html) |
| Bob ngắn | Phát triển, gáy và tóc mái | Dùng Liên nếu xác minh đúng kiểu. Cần cards HairDeck thực |
| Dài thả | Kiểm tra chuyển giao, lưng và vai | Nguồn độc lập, không dùng đuôi R4 tháo búi |
| Hai đuôi | Giữ kín đến bước 9, kiểm phân nhánh | Nguồn độc lập ngoài thư viện chọn kiểu |
| Đối chứng | Tương thích cũ | anime-bob ngoài HairDeck, GLB R3/R4, Liên và tóc bạc R4 |

1. Kiểm kê nguồn được phép trong repo, đọc source.json và so hash lọn. Nếu thiếu kiểu, chuẩn bị concept nguyên bản cùng ảnh bằng công cụ tạo ảnh được phép hoặc tài sản người dùng, sinh bằng HairDeck cục bộ rồi lưu nguồn. Thiếu ảnh thì vẫn chạy ca hình học, để hở tiêu chí bám mẫu. Không dùng render từ chính lọn làm đáp án.
2. Ghi manifest từng ca gồm ID, kiểu, quyền sử dụng, ảnh, mask và vùng bỏ qua, mốc, camera, đầu, GLB chuẩn, seed, hash cards, trạng thái dùng để tinh chỉnh hay giữ kín. Chốt trước khi tối ưu. Giữ ảnh và kết quả ca kín ngoài bộ chọn. Đánh giá lại sau khi đã chỉnh theo ca kín phải dùng ca kín mới.
3. Đo hai đường riêng. Đường dùng lại giữ cùng JSON lọn đầu vào trước/sau. Đường từ ảnh chạy quy trình cũ và mới cùng ảnh, seed và số mẫu, không cho bản mới dùng lọn đã sửa tay. Ghi lượt đầu trước mọi sửa tay, chi phí nạp model và dựng riêng.
4. Chạy ở gốc, dùng tên chưa tồn tại trong characters, results, logs/designs. Dừng khi mã thoát khác 0.

```powershell
py -B forge/anime-design.py --catalog
$name = 'hair-engine-base-vt'
py -B characters/van-tuoc/build-model.py --name $name --hairdeck characters/van-tuoc/cards-r4.json --hair-material characters/van-tuoc/hair-material-r4.json
node three/review.mjs $name v1
py -B forge/check-hair-contact.py $name
py -B forge/check-hair-r4-motion.py $name
py -B forge/hairdeck_eval.py $name --portrait characters/van-tuoc/portrait.png --clean-portrait characters/van-tuoc/hair-portrait-clean.png --ref-glb results/van-tuoc-r4/v1/character.glb
```

5. R4 có 92 lọn, 46.528 tam giác tóc, IoU sạch 0,7113 và 0/144 mẫu đỉnh trong thân. Tái hiện phép thử quay ±45° từng báo 7,19 mm bên trái. Đây là ước lượng đỉnh gần nhất. Đo lại bằng kiểm tra bề mặt ở bước 7. Kiểm xem viewer, review và runtime có cùng chạy Springs không.

## Qua bước khi

- [ ] Có manifest, đường chạy được, số nền và ảnh cùng góc. Chốt phần thiếu và phần không dùng để kết luận. Không khởi động tối ưu trên ca thiếu đối chứng.
- [ ] Đóng băng cấu hình gốc. Ghi ảnh nhỏ và JSON tóm tắt từng ca. Tách ảnh trước chỉnh tay khỏi R4 đã trau chuốt.
