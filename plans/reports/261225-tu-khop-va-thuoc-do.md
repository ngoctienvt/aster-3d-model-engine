# Tự khớp hình và thước đo cho sinh vật

Ca: hổ ngọc và sói hoàng hôn, 25/12/2026. Máy: i5-12400F, RTX 3060. Godot 4.8, Blender 5.2.

## Kết quả

Phần trùng hình bóng với bản vẽ, đo trên GLB. Mặt bên không tính vùng dưới 27 cm vì chân vẽ so le.

| | Mặt trước | Vị trí mắt | Mặt bên | Mặt sau | Phiếu chặn |
|---|---|---|---|---|---|
| Hổ, bản cũ | 0,918 | mắt lệch 4,5% | 0,887 | 0,920 | 1 |
| Hổ, bản mới | 0,961 | mắt lệch dưới 1% | 0,930 | 0,961 | 0 |
| Sói, bản cũ | 0,870 | lệch 1,7% | 0,841 | 0,855 | 0 |
| Sói, bản mới | 0,943 | lệch dưới 1% | 0,935 | 0,941 | 0 |

Đủ 23 và 26 chỏm lông, da 1 khối kín. Ảnh cặp: [hổ](../../props/out/jade_tiger/before-after.jpg), [sói](../../props/out/dusk_wolf/before-after.jpg).

## Lỗi gặp và cách sửa

| Triệu chứng | Nguyên nhân | Sửa ở |
|---|---|---|
| Không gian gấp, mảnh rời khi khớp chặt | Bộ giải không biết giới hạn co giãn | `fold` trong `props/fit/solve.py` |
| Quầng mắt hổ to như đeo kính | Mốc mắt kéo giãn vùng mặt 29% | `stretched`: vùng quanh mắt được dời và xoay, không được giãn. Còn 4% |
| Sói cắn, chân trụ lệch 0,5 → 22,9 mm | Tỉ lệ chân đổi, cú lao giữ nguyên độ dài | `frames` trong `props/creature/rig.py` tự rút ngắn cú lao. Còn 9,5 mm |
| Gốc đuôi hổ thắt lại, còn 53% độ dày trên lưới | Không bản vẽ nào thấy bề ngang đuôi, bộ khớp bóp tự do khi chỉnh chân | `thinned` trong `props/fit/solve.py` giữ độ dày của chi mảnh, `thinning` trong `props/judge/measure.py` đo và chặn dưới 72%. Nay 87–102% |
| Bản vẽ bên của sói không khớp | Vẽ ở khoảng 48° chứ không phải 90° | Khai đúng góc trong `sheet.json`, đo bằng `measure.nearest_yaw` |

## Hồi quy

- Tách mã nhân vật ra khỏi lõi: bề mặt, vùng, màu của cả hai con trùng từng byte.
- Dựng lại hổ với `REST=1` ở thời điểm báo cáo này: GLB trùng từng byte với bản đã giao.
- Sói dựng lại bằng `REST=1` không trùng bản đã giao: 12.440 so với 11.338 tam giác. Lệch này có trước đợt sửa, bản đã giao được dựng bằng lõi cũ hơn.
- 20 phép thử qua. Có bốn bản cố ý hỏng (mất chỏm, thắt đuôi, lệch mắt, sai màu) và một ca làm lệch biết trước rồi khớp lại.

## Còn yếu

- Sói chưa có bản vẽ nghiêng 90°, nên chiều dài thân chỉ được xác định một phần.
- Phiếu màu `line` ở lưng sói là báo thừa: màu bóng trong bản vẽ bị đọc thành màu nét.
- Ảnh bề mặt và phép đo độc bản đã có ở [báo cáo rồng lam](261225-rong-lam-va-khau-hoan-thien.md). Chưa có người duyệt AI riêng và mốc từ model mẫu.
- Chưa thử với loài có thân khác bốn chân. Người dùng chưa duyệt mỹ thuật.
