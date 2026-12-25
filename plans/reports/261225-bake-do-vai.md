# Khâu làm nhẹ và vân cho đồ vải

25–26/12/2026. RTX 3060, i5-12400F, Godot 4.8. Tiếp theo [báo cáo giáp ngực](261225-nguoi-duyet-va-bake-giap.md). Chưa thay món nào đang dùng.

## Kết luận

Nẹp, nút và các lớp vải đã giữ được trên 12 món. **Nhưng lưới nhẹ không làm game chạy nhanh hơn một cách đo được**, nên không nên tối ưu tam giác từng món thêm nữa. Giá trị còn lại của khâu này là vân và chi tiết bề mặt.

## Tốc độ

`godot/tests/piece-speed.gd`: 40 nhân vật cùng mặc một món, 1920×1080, có bóng, trung vị 200 khung, hai vòng.

| | Bản cũ (ms) | Lưới nhẹ (ms) | Lưới nhẹ và ảnh (ms) |
|---|---|---|---|
| `tunic` | 11,85 / 12,03 | 11,87 / 12,91 | 11,81 / 12,42 |
| `lotus` | 15,08 / 12,98 | 14,82 / 15,13 | 15,24 / 13,59 |
| `cuirass` | 13,30 / 15,88 | 13,68 / 14,42 | 14,90 / 13,84 |

Hai vòng của cùng một bản lệch nhau tới 2,6 ms, lớn hơn mọi khác biệt giữa các bản. Lúc đo còn có việc khác chạy trên CPU. Lý do hợp lý: một món chỉ chiếm phần nhỏ, `tunic` bớt khoảng 9.800 trên 149.520 tam giác của cả bộ `tide`. Riêng tóc `cascade` là 40.426, và cả bộ có 38 bề mặt phải vẽ riêng. Chưa thử xem giảm tóc hoặc gộp bề mặt có giúp không.

## Kết quả hình

| Món | Tam giác trước | Sau | Giảm | Viền đổi | Điểm nổi bị chìm | Mảnh nặng nhất |
|---|---|---|---|---|---|---|
| `arcana` | 11,904 | 7,916 | 34% | 0,27% | 0,23% | 5% |
| `breeches` | 5,718 | 4,282 | 25% | 0,11% | 0,00% | 0% |
| `cuirass` | 14,480 | 8,306 | 43% | 0,56% | 0,12% | 4% |
| `jabot` | 19,868 | 9,494 | 52% | 0,46% | 0,04% | 4% |
| `jerkin` | 11,904 | 7,916 | 34% | 0,27% | 0,23% | 5% |
| `lotus` | 20,260 | 15,524 | 23% | 0,14% | 0,44% | 16% |
| `petals` | 9,200 | 6,536 | 29% | 0,27% | 0,40% | 16% |
| `pleats` | 10,720 | 7,592 | 29% | 0,31% | 0,73% | 14% |
| `silk` | 15,300 | 8,532 | 44% | 0,32% | 0,51% | 9% |
| `slacks` | 7,744 | 5,816 | 25% | 0,10% | 0,20% | 1% |
| `smock` | 10,804 | 7,076 | 35% | 0,13% | 0,86% | 10% |
| `tunic` | 18,316 | 8,518 | 53% | 0,38% | 0,05% | 4% |

Đo trên 24 khung, 4 dáng người; cột chìm lấy khung cuối của mỗi dáng. Mục tiêu giảm 60% tam giác không đạt ở món nào. `cuirass` lùi từ 59% về 43% vì giờ phải đúng cả ở dáng trẻ em. Ảnh: [12 món, trước và sau](../../props/out/pieces/before-after.jpg).

Người duyệt ảnh so `tunic`, `smock`, `silk`, `cuirass`, đảo thứ tự hai lần: vân thấy rõ hơn ở cả bốn món. Nẹp đứt: ba món như cũ, `tunic` hai lần trả lời khác nhau. Lớp vải lòi: ba món vải như cũ, `cuirass` hai lần trả lời khác nhau. Vải trắng của `tunic` bị chê lấm tấm.

## Lỗi và cách sửa

| Triệu chứng | Nguyên nhân | Sửa ở |
|---|---|---|
| Nẹp chìm từng đoạn | Vải rút gọn bị lõm, nẹp đứng yên | `props/finish/drape.py`: nẹp đi theo điểm vải gần nhất. `tunic` từ 2,54% xuống 0,05% |
| Lớp dưới lòi thành đốm | Sai số lớn hơn khe hở giữa hai lớp | Sai số tối đa 0,45 khe hở |
| Nút thành hình thoi | Bỏ bớt hàng điểm | Nút và hạt giữ nguyên |
| Chỉ xanh của `smock` đứt ở trẻ em, 14% chìm | Chỉ xét tư thế gốc, dáng trẻ em uốn khác | Xét thêm dáng trẻ em và dáng to |
| Vải gợn sọc ở mép bóng | Sợi vải nằm trong ảnh hướng bề mặt | Vân vải chỉ nằm trong màu |

Vân chọn theo từng mảnh trong `props/finish/weaves.json`: `linen`, `twill`, `silk`, `damask`, `knit`, `leather`, `quilt`. Mảnh không ghi thì để trơn.

## Còn thiếu

- Vân `linen` trên vải trắng còn hơi lấm tấm khi nhìn gần.
- Cổ áo `arcana` còn vài vạch vàng ngắn; bản cũ ở đó cũng có nẹp chìm một phần.
- Ở khoảng cách chơi, vân chỉ thấy rất nhẹ.
- `lotus` và `petals` còn mảnh có 16% điểm chìm; chưa thấy trên ảnh đã xem.
- Tay áo, giày, thắt lưng và đồ dùng shader sợi (`nomad`, `scarf`, `hakama`) chưa làm.
