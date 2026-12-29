---
phase: 4
title: "Hoàn thiện sáu thành phần chất liệu"
status: done
priority: P1
dependencies: [3]
---

# Hoàn thiện sáu thành phần chất liệu

## Thực hiện trên cùng lưới

Đọc cardColor trong [anime-shader.js](../../three/anime-shader.js) và [loader](../../three/character.js). R3 đã có vân cos, hai dải Kajiya–Kay, fwidth, viền sáng và hướng lọn. Giữ nhánh cũ để đối chứng. Mỗi thay đổi dưới đây phải có ảnh bật/tắt, cùng exposure và đèn. Chỉ giữ chi tiết có lợi sau khi đo.

| Thành phần | Thực hiện | Dấu hiệu đạt |
|---|---|---|
| Hướng lọn | Dùng UV phụ và strandDir có skinning làm trường hướng. So hướng bằng ảnh màu giả ở chỗ xoắn, nắp, điểm gom và khi quay đầu. Chỉ thêm flow map nếu chứng minh thiếu hướng cục bộ. | Vệt sáng đi theo lọn, không đứt hoặc bơi khi cử động. |
| Chuyển màu | Nội suy tuyến tính theo chiều dài cung đã chuẩn hóa. Giữ sắc xanh đen ở rễ và dải ngọc ở đuôi. So với màu dọc lọn có sẵn, bảo toàn biến thiên giữa lớp. | Không có đường cắt đồng loạt, scalp và ngọn mái không đổi màu sai. |
| Chi tiết sợi | So vân hiện tại với texture sợi dùng chung tạo xác định, mipmap và lọc theo đạo hàm. Biến thiên pha nhẹ giữa lọn, giảm vân khi ở xa. Không thêm mesh cho từng sợi. | Mềm khi cận cảnh, không sọc lặp hay rung ở 158 px. |
| Bóng giữa lớp | Bake độ che khuất ở gốc và vùng lớp chồng trong tư thế nghỉ, dùng mẫu xác định, tránh tự che cùng tiết diện. Giới hạn cường độ cho lọn chuyển động. So với ảnh chỉ có ridge. | Đọc được lớp trong tối. Không có bóng dính sai khi đuôi đung đưa. |
| Phản sáng cách điệu | Tạo ramp điều chỉnh độ rộng và cường độ hai dải, giữ chống răng cưa. Dải chính nối theo khối lớn, dải phụ mềm hơn. Giảm điểm lóe trắng trên từng ống. | Mái có dải sáng rõ dưới đèn xiên, giữ màu nền, không giống nhựa. |
| Viền và truyền sáng | Tách rim khỏi ánh xuyên giả lập ở phần mỏng khi ngược sáng. Giữ vật liệu đục. Sửa smoothstep(.15,-.55,nl) có biên đảo thành 1.0-smoothstep(-.55,.15,nl) trong nhánh mới. | Không viền neon, không sáng xuyên da đầu hoặc sai thứ tự độ sâu. |

## Kiểm tra hình ảnh và độ ổn định

1. Chặn vector gần 0 khi đèn đối hướng camera hoặc hướng lọn nội suy triệt tiêu. Kiểm tra gamma, giá trị hữu hạn và các biên smoothstep. Không tăng sáng toàn cảnh hoặc đổi shader mặt.
2. Tạo C và D. So đèn trước, xiên hai phía, sau và thiếu sáng trên nền sáng/tối. Quay liên tục một vòng, xem lại đoạn chuyển từ sáng sang tối. Lưu crop mái 1:1 và đuôi kèm thông số. Ảnh tĩnh không chứng minh không nhấp nháy.
3. Nếu hiệu ứng không thuyết phục, để cường độ 0 cho preset được giao, giữ bằng chứng thử và lý do. Kiểm riêng scalp, tóc tối của Vân Tước và màu sáng trên đối chứng.

## Điều kiện đạt

- [ ] Có bảng sáu thành phần, ảnh bật/tắt, chi phí và quyết định dùng. Cải thiện chất liệu thấy rõ ở A/C và B/D.
- [ ] Không lỗi biên dịch WebGL2, không vệt rung, mất hướng, bệt đen hay phản sáng cháy. Tóc thường, da, mắt và vật liệu khác giữ nguyên.
