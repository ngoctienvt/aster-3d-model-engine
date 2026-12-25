# Model mẫu chất lượng cao

**Mục đích là đo, không phải chép.** Lấy số về lưới, vật liệu, tỉ lệ chi tiết và biến dạng khi cử động, rồi dùng làm mốc cho [thước đo](phase-01-thuoc-do-va-ngon-ngu-cham.md). Không đưa hình học, texture hay nét nhận diện của mẫu vào nhân vật của mình.

Tìm kiếm ngày 25/12/2026. Chưa tải model nào. **Không tìm được nhân vật chính của một game AAA hiện đại mà giấy phép cho dùng tự do.** Các mẫu dưới đây là mức gần nhất có đường dùng hợp lệ.

## Nên lấy

| Mẫu | Học được gì | Giấy phép | Tình trạng |
|---|---|---|---|
| [Blender Studio: Snow](https://studio.blender.org/characters/snow/), Rain, [Ellie](https://studio.blender.org/characters/ellie/), Einar | Mặt cách điệu, đường lưới quanh mắt và miệng, biểu cảm, tóc, xương. Chất lượng phim hoạt hình, lưới nặng hơn game | CC-BY theo kết quả tìm kiếm trên chính trang đó, phải ghi công | Trang chặn đọc tự động. Xác nhận lại giấy phép khi tải |
| [Dota 2 Workshop](https://www.dota2.com/workshop/requirements) | Ngân sách lưới và texture của game thật, đọc hình ở cự ly xa, cách chia trang bị | Phát cho người làm đồ Workshop. Chưa thấy điều khoản cho mục đích khác | Dùng số liệu công khai. Chưa tải model trước khi rõ điều khoản |
| [Khronos Fox](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/Fox/README.md) | Kiểm tra khâu nhập, xương và chuyển clip thú | Model CC0, xương và hoạt ảnh CC BY 4.0 | Chỉ để kiểm kỹ thuật, không phải mốc mỹ thuật |

**Số liệu Dota 2 đã đọc, nhân vật Axe:** đầu 3.000 tam giác, vũ khí 2.500, giáp 2.000, đai 1.500, phụ kiện 2.000. Texture 512 px, riêng đai 256 px. Đây là ngân sách từng món, chưa gồm thân. Con hổ của engine hiện khoảng 11.700 tam giác. Khoảng cách với game thật vì thế không nằm ở số tam giác.

## Không dùng làm nguồn

| Mẫu | Lý do |
|---|---|
| Paragon của Epic | Có thông tin trái ngược về giới hạn chỉ dùng với Unreal, chưa đọc được điều khoản hiện hành |
| MetaHuman, Unity-chan | Chưa đọc được giấy phép. MetaHuman còn lệch phong cách |
| Rồng Stanford | Cấm dùng thương mại khi chưa xin phép |
| Model trích từ game, model "miễn phí" không rõ chủ | Không có quyền. Quy định sẵn có của dự án cũng cấm |
| Model tạo bằng AI gắn nhãn "AAA" | Lưới và vật liệu không phải mốc đáng học |

Ảnh và video công khai của game thương mại vẫn xem được để viết nhận xét. Ghi nguồn, góc và mốc giây, không trích tài sản. Người dùng có model đã mua kèm giấy phép thì đưa vào `benchmarks/local/`, thư mục này không vào Git.

## Đo gì

| Nhóm | Số đo |
|---|---|
| Hình | Tỉ lệ đầu trên thân, diện tích khối lớn, vừa, nhỏ, độ phức tạp đường viền ở 64 và 256 px |
| Lưới | Mật độ tam giác ở mặt, tay, khớp, thân. Số vòng lưới quanh mắt, miệng, khuỷu, gối |
| Vật liệu | Dải nhám và kim loại từng chất liệu, biên độ normal, px trên cm |
| Màu | Độ sáng mặt so với thân, số màu chính, chỗ tương phản cao nhất |
| Cử động | Thể tích khuỷu và gối khi gập 90°, số xương ảnh hưởng mỗi đỉnh |

Kết quả lưu thành `benchmarks/<ten>.json` kèm nguồn, phiên bản, giấy phép. Phiếu lỗi khi đó có mốc, ví dụ "khuỷu gập 90° mất 31% thể tích, mẫu mất 12%" (số minh họa).

## Cách dùng để không bị lệch

- Mẫu tạo ra một *khoảng* chấp nhận được, không phải một con số phải trùng. Cần ít nhất ba mẫu trước khi siết ngưỡng.
- Mẫu phim chỉ dùng cho hình, mặt, biểu cảm. Mốc tam giác và texture lấy từ game.
- So cặp giấu tên trong cùng cảnh Godot, cùng đèn, cùng máy quay, cùng cỡ trên màn hình.
- Phép đo độc bản chạy cả với mẫu, để nhân vật mới không vô tình giống mẫu.
