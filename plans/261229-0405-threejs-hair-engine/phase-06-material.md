---
phase: 6
title: "So chất liệu với Wuthering Waves và tinh chỉnh shader"
status: pending
priority: P1
dependencies: [5]
---

# So chất liệu với Wuthering Waves và tinh chỉnh shader

## Thực nghiệm trực tiếp trong bản xem tham chiếu

1. Dùng bản xem cục bộ của repo với mesh, texture và shader đi kèm để quan sát mẫu tĩnh. Giữ nguyên file nguồn. Ghi camera, ánh sáng, quản lý màu và tên phiên bản. Gọi đúng là shader của repo Three.js trừ khi có bằng chứng khác.
2. So hình khối dưới ánh sáng phẳng và vật liệu đầy đủ. Trong phiên thử, lần lượt tắt highlight, thay từng đầu vào chất liệu bằng giá trị trung tính rồi khôi phục. Ghi lớp nào làm thay đổi dải sáng, màu, bóng hay viền. Nếu không cô lập được thì ghi chưa đo.
3. Đối chiếu với thử nghiệm tương tự trên Aster. Mỗi phát hiện cần có quan sát, giả thuyết, tham số thử trên lọn Aster và kết quả trước/sau. Giữ mẫu gốc ở môi trường nghiên cứu. Chỉ đưa vào engine các cải tiến độc lập đã kiểm trên tóc tối và sáng.

- [ ] Có bảng kết quả từng phép thử và nguồn bằng chứng. Không dùng ảnh tĩnh thay cho kiểm tra trực tiếp khi kết luận về cách shader hoạt động.

## Dùng bộ ảnh Shorekeeper làm chuẩn thị giác

Xem [góc đầu](../../results/shorekeeper-review/threejs/angle-0.png), [cận cảnh](../../results/shorekeeper-review/threejs/close.png), [ánh sáng](../../results/shorekeeper-review/threejs/light-0.png) cùng các angle-0…8 và light-0…3. Đây là bản xem Three.js trong repo. Ghi rõ góc, đèn và phần bị phụ kiện che sau khi xem. Không mặc định giống renderer game gốc.

1. Lập bảng đối chiếu từ bước 1. Chọn cùng chiều cao đầu, góc gần nhất và nền tương đương. Chấm độ mềm ở ngôi, phân cấp lọn, khe sáng tối giữa lớp, độ liền dải sáng, độ mảnh ngọn và khả năng đọc ở xa. Không so IoU giữa hai nhân vật, không ép tóc xanh đen có độ sáng của tóc bạc. Ghi N/A khi vùng bị che hoặc ánh sáng không so được.
2. Đo độ rộng dải sáng theo bề rộng lọn và độ ngắt ở crop tương đồng. Kiểm bằng mắt ở cả màu và thang xám. Chọn mục tiêu định tính nếu không biết đèn hay exposure. Dùng thêm ca bạc R4 để phân biệt lỗi vật liệu và khác biệt màu. Không dùng ảnh tham chiếu làm texture hoặc tạo bản sao kiểu tóc nhân vật.
3. Giữ [vật liệu R4](../../forge/hairdeck_material.py), three/character.js và [shader](../../three/anime-shader.js). Cô lập vệt xước bằng bật/tắt texture sợi, độ lệch pháp tuyến, ramp, AO và viền. Làm mềm biến thiên tần số cao theo kích thước pixel, lấy hướng chung từ lọn dẫn khi cần, giữ gradient và phân lớp. Tránh thêm kênh nếu điều chỉnh preset đã đủ.
4. So cùng lưới cũ/mới với vật liệu cũ/mới thành bốn ảnh. Quay camera và đèn liên tục, kiểm nhấp nháy, sọc, ngọn bạc, phản sáng bơi và tối bệt ở nhiều khoảng cách. Tách ánh sáng tự thân khỏi thay đổi exposure toàn cảnh.

## Qua bước khi

- [ ] Có bảng Shorekeeper / R4 / bản mới ở các góc so được và bảng concept riêng. Mỗi nhận xét ghi vùng, ảnh, sai khác và cách sửa. Vệt xước giảm ở mái mà tóc bạc không cháy, tóc tối không mất lớp.
- [ ] GLB thiếu hair_material, bốn preset R4, anime-bob và hai nhân vật cùng scene vẫn hoạt động. Không đưa tham chiếu Shorekeeper vào thư viện, GLB hoặc viewer phát hành.
