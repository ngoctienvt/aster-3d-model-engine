# Kiểm chứng sau sửa Hair Engine

Theo [review](review-261229-1158-hair-engine.md). Giữ nguyên model cũ. Mã chạy và cách tạo lại trong [hướng dẫn](../../docs/hairdeck.md).

## Mái và mắt

- Trước đây seed đơn bỏ qua vòng tự chỉnh và phép chiếu nhanh không đo mắt. Nay [CLI](../../forge/anime-design.py) gọi [bộ dựng thử](../../forge/hairdeck_render_fit.py) sau chọn mặt. Kiểm ảnh ba góc, lưới, khóa ngoài tóc và va chạm mẫu. Kiểm lại từng bản xuất. Sửa căn mask ảnh chữ nhật và nhận diện búi cuộn hai bên. Các mức nâng mái thử chung có dùng mức đã biết từ sửa tay cũ. Ca tím là hồi quy, không tính là thử mù mới.
- [Ảnh trước/sau](../../results/fit-twin-final/eye-comparison.png) cùng lần chạy, [lịch sử](../../results/fit-twin-final/hair-fit.json). Đồng tử gần ở −35°, 0°, +35° tăng từ 0,34 / 100 / 39,26% lên 100% cả ba. Loại ba phương án, chọn try12, 97,26 giây toàn lượt, không chạy AI. IoU của bộ tự khớp giảm 0,4632 → 0,4099 do ưu tiên mắt. Chân tóc còn ngang. Không so trực tiếp với IoU từ hair-review dùng vùng tính khác.
- [Mẫu mới](../../characters/hair-samples/jade-twins/portrait.png) dùng nét tóc tự dựng trên khuôn mặt từ ảnh thử a cục bộ. Dùng một đợt 3 seed, chọn 7292, 71 lọn, 199,41 giây. [Bản chọn](../../results/fit-jade-a/v1/hair-review.png) giữ nguyên seed sau đo vì các chỉnh sửa không tăng điểm. [Kết quả](../../results/fit-jade-a/report.json) qua cả ba bản. Tóc sau ngắn hơn mẫu, ánh sáng còn răng cưa. Đây là một ca mới, chưa đủ kết luận tổng quát. Lượt này trước khi bổ sung nhãn trace cuối.
- Phát hiện hai điểm buộc cho cả hai bộ lọn, một điểm ở Vân Tước và không gán đuôi cho bob, dài thả. Chưa tạo chuyển động hai đuôi độc lập trên rig chung.

## Va chạm và shader

- [Vân Tước](../261229-0405-threejs-hair-engine/artifacts/runtime-van-tuoc.json), [hai đuôi tím](../../results/fit-twin-final/v1/hair-collision-tri.json), [hai đuôi xanh](../../results/fit-jade-a/v1/hair-collision-tri.json). Mỗi v1 có 0 giao ở 144 mẫu Idle/Salute/Walk, 2 tư thế tổng hợp và 60 mẫu chạy, đổi hướng nhìn, dừng sau cập nhật xương. Không suy ra đã sửa lỗi xuyên 7,19 mm bằng phép đo khác. Không bao phủ mọi khung hay mọi tam giác.
- Chạy `node three/check-hair-reference.mjs` trên WebGL2 ngoại tuyến. Kiểm nhánh shader tóc trong repo Three.js và 4.194.304 texel HM mỗi map. Cố định NdotV 0,85, hairHalfNdotL 0,03 và 0,1. Chênh lệch A/A và sau khôi phục bằng 0. Trên Bangs, tắt highlight tương đương xóa R với sai khác trung bình 0,1504 và 0,4236 trên thang 255. Xóa G đổi cường độ chiếu sáng 10,0957 và 25,7555. Trên Hair không ramp, xóa G cho sai khác 0. Phép kiểm cô lập trên UV, không đo toàn cảnh, viền hay outline. Không dùng số chênh toàn khung cũ để quy hiệu ứng cho từng kênh.

## Kiểm thử

18 HairDeck, 8 design, 5 portrait và 23 Node đều qua. Hai viewer kiểm offline, download, reload, 5 kích thước mỗi viewer. Sáu GLB qua validator 0 lỗi và cảnh báo. Log trong logs/designs/fit-twin-final và logs/designs/fit-jade-a. Để so lại đường cũ, thêm --no-hair-fit với tên mới. Chưa đo lại benchmark GPU hoặc máy di động. Chờ người dùng duyệt mỹ thuật.
