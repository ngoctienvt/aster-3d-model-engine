# Lộ trình nhân vật: mỗi nhân vật nâng cấp một phần engine

Đây là thứ tự làm việc thật. Các file `phase-*` là mô tả năng lực, được mở ra khi nhân vật cần tới. Không xây công cụ chưa có nhân vật nào cần, trừ thước đo và phần tự khớp.

## Thứ tự

| # | Nhân vật | Năng lực mới | Mở phần nào | Vì sao ở vị trí này |
|---|---|---|---|---|
| 0 | Sói và hổ đã có | Thước đo, tự khớp, nét khắc cục bộ | Bước 1, 2 | Có sẵn bản vẽ và model để hiệu chỉnh. Thiếu phần này thì không biết nhân vật sau có tiến bộ không |
| 1 | Rồng phương Đông | Vảy, sừng, râu, thân dài, xương uốn, normal map cho sinh vật | Bước 3, một phần bước 4 | Gần nhất với nhánh thú đang chạy tốt |
| 2 | Hiệp sĩ giáp nặng | Tấm giáp, hoa văn nổi, kim loại, khớp nối, lưới nhẹ cho nhân vật | Phần còn lại của bước 4, bước 5 | Vật cứng dễ đo. Đối chứng là một bộ giáp vảy rồng chỉ đổi số liệu |
| 3 | Chiến binh sói tuyết, làm lại | Thú nhân, mõm, lông nhiều lớp, đuôi, đồ mặc trên thân thú | Bước 3, 5 | Có bản cũ để so trước và sau |
| 4 | Nữ kiếm sĩ | Mặt, biểu cảm, tóc dài, shader da, tỷ lệ cơ thể | Bước 6 | Mặt người khó nhất, cần thước đo và vật liệu đã ổn |
| 5 | Ông lão | Nếp nhăn, râu, cấu trúc mặt theo tuổi | Bước 6 | Kiểm tra bộ sinh mặt có thật sự đa dạng không |
| 6 | Nữ pháp sư | Vải nhiều lớp, nếp gấp, ren, vật liệu xuyên sáng | Phần vải của bước 5 | Vải khó đo và khó cử động nhất |

Người dùng đổi thứ tự được. Yêu cầu ngoài danh sách vẫn đi theo cùng quy trình.

## Quy trình một nhân vật

1. **Phân tích.** Từ ảnh hoặc câu, viết `brief.md`: điều phải giữ, phần bị khuất, 3 điểm nhận diện riêng.
2. **Soi năng lực.** Lập bảng từng bộ phận: *có sẵn*, *đổi số liệu là được*, *thiếu*. Với phần thiếu, xem [đồ có sẵn](reuse.md) trước khi tự viết.
3. **Bù phần thiếu.** Thử ở kích thước nhỏ nhất, chỉ riêng bộ phận đó, trước khi ghép vào nhân vật.
4. **Dựng, khớp, hoàn thiện, xem trong Godot 4.8.**
5. **Phiếu lỗi, sửa, đo lại.** Tối đa 4 lượt, giữ bản tốt nhất.
6. **Hồi quy.** Đo lại mọi nhân vật đã duyệt.
7. **Bàn giao.** Model, công thức, bài học, tài liệu cập nhật.

**Chống sa đà.** Mỗi nhân vật mở tối đa 3 năng lực mới ở mức dùng chung. Một năng lực thử 2 cách không đạt thì làm chi tiết đó riêng cho nhân vật và ghi vào danh sách nợ. Không thu nhỏ thiết kế trong im lặng: phần nào phải đổi thì hỏi người dùng.

## Ba tầng và nơi lưu

| Tầng | Thư mục | Được phép |
|---|---|---|
| Lõi: khắc, lưới, UV, bake, xương, vật liệu, thước đo | `props/judge`, `props/fit`, `props/finish`, `props/motion` | Không biết tên nhân vật nào |
| Bộ sinh: tóc, mắt, mặt, giáp, vải, lông, vảy | `props/gen/<loai>` | Nhận số liệu, không có sẵn "kiểu của nhân vật A" |
| Độc bản: mặt, trang phục, vũ khí, hoa văn riêng | `characters/<ten>/` | Có mã hình học riêng `unique.py`, dùng được lõi và bộ sinh |

Mỗi thư mục nhân vật gồm `brief.md`, `design.jpg`, `spec.json`, `unique.py` khi cần, `report.json`, `lessons.md`. Con sói và hổ chuyển vào đây ở mốc 0.

**Luật phụ thuộc.** Nhân vật dùng bộ sinh, bộ sinh dùng lõi, không có chiều ngược lại. Một phép thử quét mã để chặn lõi hoặc bộ sinh gọi tới `characters/` hoặc rẽ nhánh theo tên.

**Khi nào chi tiết riêng thành bộ sinh.** Khi nhân vật thứ hai cần cùng *cách dựng*. Lúc đó tách cách dựng ra, còn số liệu của mỗi bên ở lại chỗ cũ. Lần đầu cứ để riêng.

## Độc bản nghĩa là đo được

| Phép đo | Ngưỡng đầu |
|---|---|
| Hình bóng đầu và toàn thân so với từng nhân vật cũ cùng loại, đã cân cỡ | Trùng dưới 85% ở ít nhất một góc |
| Ba điểm nhận diện trong `brief.md` | Người duyệt không được gợi ý chỉ ra ít nhất 2 |
| Mảnh hình học giống hệt nhân vật khác | 0, trừ đinh, khóa, mắt và mảnh kỹ thuật |
| Tóc, mặt, trang phục chính | Khác cấu trúc hoặc số khối, không chỉ khác màu và cỡ |

Ngưỡng 85% là điểm xuất phát, hiệu chỉnh bằng các nhân vật hiện có ở mốc 0.

## Hồi quy không làm hỏng model cũ

- Model đã duyệt được khóa bằng GLB trong Git và số đo trong `report.json`. Nâng cấp engine không tự thay GLB đã giao.
- Sau khi sửa lõi hoặc bộ sinh, dựng lại các nhân vật *có dùng phần đó* vào thư mục tạm rồi so số đo và ảnh nhỏ.
- Có phép đo tệ đi thì sửa, hoặc giữ cách cũ làm tùy chọn. Muốn thay model cũ thì đưa cặp trước và sau cho người dùng chọn.

## Biết engine có tiến bộ hay không

Ghi một dòng cho mỗi nhân vật trong `characters/progress.md`: số phiếu `block` ở lượt đầu, số lượt sửa, số ảnh kiểm, thời gian máy, tỉ lệ bộ phận dùng lại, số năng lực mới. Sau ba nhân vật, nếu số phiếu lượt đầu và số lượt sửa không giảm, dừng thêm nhân vật và tìm nguyên nhân.
