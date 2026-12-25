# Rồng lam, bề mặt cho thú và một lệnh dựng

Ca: rồng phương Đông (nhân vật 1 trong lộ trình), đối chứng hổ ngọc và sói hoàng hôn, 25/12/2026. Máy: i5-12400F, RTX 3060. Godot 4.8, Blender 5.2.

## Năng lực mới của engine

| Năng lực | Nơi đặt | Dùng cho |
|---|---|---|
| Ảnh chi tiết nổi và độ nhám, tính thẳng từ thiết kế, không cần bake | `props/finish/surface.py` | Cả ba con |
| Bộ phận mảnh rời: sừng, râu, móng | `props/finish/parts.py` | Rồng, 20 mảnh |
| Cổ hai đốt tự chia góc quay | `posed` trong `props/creature/rig.py` | Rồng |
| Một lệnh khớp, dựng, chụp, chấm | `props/make.py` | Cả ba con |
| So dáng giữa các nhân vật | `props/judge/compare.py` | Cả ba con |
| Đếm tam giác lật, độ dày chi | `props/judge/measure.py` | Cả ba con |

Vảy theo cụm và bụng đốt chạy theo sống lưng để riêng trong `characters/azure_dragon/creature.py`. Khi có nhân vật thứ hai cần thì mới tách ra phần chung.

## Kết quả đo trên GLB

| | Trước | Bên | Sau | Tam giác | Tam giác lật | Phiếu chặn | Lệch chân trụ lớn nhất |
|---|---|---|---|---|---|---|---|
| Rồng | 0,915 | 0,920 | 0,917 | 23.548 | 1 | 0 | 13,4 mm (Hurt) |
| Hổ | 0,961 | 0,930 | 0,962 | 11.032 | 0 | 0 | 11,3 mm (Swipe) |
| Sói | 0,943 | 0,935 | 0,941 | 12.468 | 0 | 0 | 11,4 mm (Bite) |

Mục tiêu đường viền là 0,93, mức chặn là 0,80. Cả ba qua phép so dáng (dưới 0,85). Ảnh: [rồng và bản vẽ](../../props/out/azure_dragon/design-vs-model.jpg), [hổ trước và sau](../../props/out/jade_tiger/before-after.jpg), [sói trước và sau](../../props/out/dusk_wolf/before-after.jpg).

Bản vẽ do AI tạo từ một câu mô tả, dùng một lần gọi và chọn bản thứ hai trong ba bản. Hai bản còn lại có chân vẽ so le hoặc thiếu đuôi ở hình sau.

## Lỗi gặp và cách sửa

| Triệu chứng | Nguyên nhân | Sửa ở |
|---|---|---|
| Lưới hở 6 cạnh trong họng | Lưỡi sát vòm miệng dưới 8 mm, khâu chia lưới dán hai mặt lại | Hạ lưỡi trong công thức |
| 5 lỗ xuyên ở má, mày, bờm | Các múi lông chạm nhau thành vòng | Thêm khối đệm. Cách tìm: bỏ thử từng bộ phận rồi đếm lỗ |
| Vạch bụng đứt đoạn | Vị trí dọc sống lưng nhảy theo điểm mẫu | Cộng phần dư chiếu lên hướng sống lưng |
| Mắt lệch, da lấn qua mắt | Tâm mắt khai theo ảnh nhưng mặt da nằm xa hơn 6 px | Lùi hộp sọ, đặt tâm mắt đúng mặt da |
| Có lượt 34–38 tam giác lật, mảng đen ở lông má rồng | Khâu chia lưới có lúc rách phiến mỏng, tùy cỡ ô | `retopo.py` thử tối đa 4 cỡ ô, giữ lưới sát mặt gốc nhất. Trên 8 tam giác lật thì chặn |
| Máy gắn xương quá 160 giây chưa xong | QuadriFlow từ chối cỡ ô 0,8 nhưng lệnh vẫn đi tiếp với lưới 124.836 tam giác | `retopo.py` đổi sang cỡ khác, hết cỡ thì dừng. Trên 40.000 tam giác thì chặn |
| Hổ còn 2 tam giác lật ở chỏm lông | Hai chỏm gần nhau kéo chung một vùng da | `sharpen` trong `finish.py` giới hạn vùng kéo ở 0,7 khoảng cách tới chỏm bên cạnh |

## Đã thử, không giữ

- Thay pháp tuyến ở chỏm lông bằng trung bình các mặt để xóa phiếu tam giác lật: chỉ che lỗi, vì mặt đó thật sự quay vào trong.
- Nới rộng vòng đỉnh quanh chỏm lông tới 40 lượt: hổ vẫn còn 2, đỉnh dời tới 21 mm.

## Hồi quy

- 29 phép thử qua, ruff sạch. Phép thử mới dùng bản cố ý lật tam giác và lưới quá dày, cả hai đều bị chặn.
- Hổ và sói dựng lại bằng mã cuối: đường viền lệch không quá 0,001 so với trước khi thêm ảnh bề mặt.
- Hổ và sói bản mới đã thay bản giao ngày 25/12/2026 sau khi người dùng xem ảnh và đồng ý. Video quay lại từ model mới. Bản cũ còn trong Git ở `dca0699`.
- Chưa chạy lại phép so `REST=1` từng byte. GLB nay có thêm ảnh bề mặt nên chắc chắn khác byte.

## Còn yếu

- Rồng còn 1 tam giác lật.
- Gai đuôi rồng nhìn từ trước thành chuỗi hạt, bờm và râu cằm đơn giản hơn bản vẽ, vệt bóng xanh đậm dọc lưng không có trong bản vẽ.
- Phiếu màu ở lưng rồng và lưng sói là báo thừa: màu bóng trong bản vẽ bị đọc thành màu vảy hoặc màu nét.
- Đường viền rồng chưa tới mức 0,93. Phần thiếu chính là cặp sừng phía xa được vẽ theo phối cảnh, bàn chân sau xòe ngang và râu mảnh.
- Chân và nhịp chạy dùng chung với thú bốn chân. Rồng chưa có động tác uốn mình riêng.
- Chưa có người duyệt AI riêng và chưa so với model mẫu bên ngoài. Người dùng chưa duyệt mỹ thuật, nên chưa gọi là chất lượng AAA.
