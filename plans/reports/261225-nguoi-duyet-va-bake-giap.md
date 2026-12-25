# Người duyệt ảnh riêng và bake thử trên giáp ngực

25/12/2026. Máy: i5-12400F, RTX 3060, Godot 4.8. Bản giáp đã giao trong `models/` và `godot/character/parts/` giữ nguyên.

## Người duyệt ảnh

`props/judge/review.py`: một lượt AI riêng, không có công cụ, không thấy mã, chỉ nhận bản vẽ, ảnh ghép cùng tỉ lệ và ảnh Godot. Trả lời câu hỏi có/không, hỏi hai lần với thứ tự đảo. Chỉ khi hai lần giống nhau mới thành phiếu.

Thử với bốn bản hổ bị làm hỏng (`props/tests/damage.py`):

| Lần | Thay đổi | Bắt được | Báo chặn nhầm trên bản lành |
|---|---|---|---|
| 1 | Sonnet, ảnh rời | 2/4 (sai màu, lỗ) | 0/3 con |
| 2 | Sonnet, thêm ảnh ghép bản vẽ và model | 2/4 | 2/3 con ("lông ngực rách") |
| 3 | Opus, sửa câu hỏi về lỗ, mắt, màu | 4/4 | 0/3 con |

Lưu ý khi đọc 4/4:

- Hai ca đã được đổi giữa chừng. Ca đuôi ở lần 1 chỉ làm chỏm nhỏ đi, nên lần 2 đổi thành mất hẳn chỏm. Ca mắt ban đầu là lệch 5 cm, cả hai model AI đều không thấy, nên đổi thành mắt chìm vào da.
- **Người duyệt không bắt được mắt lệch 5 cm.** Lỗi vị trí phải do phép đo mốc trong `judge.py` bắt.
- Mỗi ca chỉ chạy một lượt ở cấu hình cuối, và câu hỏi được sửa trên chính bốn ca này. Cần ca mới để biết tỉ lệ bắt thật.
- Tỉ lệ hai lần trả lời giống nhau: hổ 1,0, sói 1,0, rồng 0,85 rồi 0,77. Mục tiêu là 0,9, rồng chưa đạt. Câu về râu và bờm rồng còn mơ hồ.

## Bake thử giáp ngực

`props/finish/piece.py` bỏ các hàng và cột không mang hình của lưới sinh ra, xếp một ảnh trải chung, rồi ghi màu, hướng bề mặt và bóng khe. Vì điểm giữ lại là điểm gốc, trọng số xương và biến dạng dáng do chính bộ sinh tính, không phải chép sang.

| | Trước | Sau | Mục tiêu |
|---|---|---|---|
| Tam giác | 14.480 | 5.932 (giảm 59%) | giảm 60%, thiếu 1 điểm |
| Đổi đường viền lớn nhất | | 0,54% | dưới 1%, đạt |
| GLB | 1.050 KB | 475 KB | |
| Ảnh bề mặt 2048 (PNG) | 0 | 5.170 KB | |

Đường viền đo trên 24 khung của Idle, Walk, Salute, 4 dáng người, 8 hướng. 95% điểm lệch dưới khoảng 2,5 mm, lớn nhất 13,5 mm, chủ yếu là trượt dọc theo mặt. Tổng dung lượng tăng vì ảnh. Chưa đo tốc độ khung hình.

Ảnh: [giáp trước và sau](../../props/out/pieces/cuirass/before-after.jpg), [đối chứng](../../props/out/pieces/controls.jpg).

| Triệu chứng | Nguyên nhân | Cách sửa |
|---|---|---|
| Mép sáng trên thép rách răng cưa, loang | Vân xước và vết búa đưa vào ảnh hướng bề mặt, shader toon chỉ có hai nấc sáng | Bỏ khỏi phần nổi, vân xước chỉ còn trong màu |
| Vân bậc thang trên thép trơn | Ảnh 8 bit | Trộn nhiễu một nấc trước khi làm tròn |
| Vạch vàng đứt đoạn ở eo | Vải lót lõm vào, thắt lưng của quần bên dưới lòi ra | Tách dải gấu áo, sai số 0,06 cm |
| Nẹp vàng loang | Vân xoắn trên ống quá mảnh | Nẹp để trơn |

Người duyệt so hai bộ ảnh, đảo thứ tự: bản mới có nhiều chi tiết thép hơn, ánh sáng trên thép liền hơn, nhưng chỗ các tấm giáp chồng và cắt nẹp vàng ở chữ V rõ hơn. Lỗi chồng này có sẵn trong `coat()`, rãnh viền làm nó dễ thấy.

## Đối chứng trên món khác

| | Giảm tam giác | Đổi đường viền | Thấy trong Godot |
|---|---|---|---|
| `tunic` | 77% | 0,78% | Nẹp trên ngực chìm từng đoạn, vân chần phủ lên cả lụa |
| `jerkin` | 53% | 0,66% | Nẹp cổ đứt đoạn, nút tròn thành hình thoi, vân chần quá đậm |

Kết luận: khâu này dùng được cho giáp ngực, **chưa dùng được cho đồ vải**. Cần: giữ nẹp luôn nằm trên lớp vải, giữ số cạnh cho nút nhỏ, và chọn vân theo từng mảnh thay vì theo chất liệu.

## Còn thiếu

- Shader đọc ảnh chỉ sống trong `godot/tools/piece.gd`. Nếu nhận bản này, phải thêm vào `toon.gdshader` ở trạng thái mặc định tắt, thêm khâu nhập ảnh trong `bake.gd`, và chạy lại phép thử tủ đồ.
- Ảnh độ nhám và kim loại đã xuất nhưng shader toon chưa dùng.
