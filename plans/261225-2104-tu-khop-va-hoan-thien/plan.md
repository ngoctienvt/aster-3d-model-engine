---
title: "Engine tự khớp hình theo bản vẽ và hoàn thiện model game"
description: "Biến một ảnh hoặc câu mô tả thành model Godot 4.8 bằng bản vẽ chuẩn, máy tự khớp, danh sách lỗi cụ thể và đồ có sẵn giấy phép mở."
status: in-progress
priority: P1
branch: main
tags: [feature, experimental]
blockedBy: []
blocks: []
created: 2026-12-25
---

# Engine tự khớp hình theo bản vẽ và hoàn thiện model game

## Kết quả cần đạt

Người dùng đưa một ảnh hoặc một câu. Agent chạy một lệnh, nhận model có xương, hoạt ảnh, texture và một danh sách lỗi cụ thể còn lại, mở được trong dự án Godot 4.8 sạch.

**Ràng buộc.** Chạy trên RTX 3060 12 GB, Windows, Blender 5.2, Godot 4.8. Ít quota AI. Mã có tham số là đường chính, không dùng TRELLIS hay bộ tạo 3D chậm tương tự. Phong cách giả định là anime cách điệu với vật liệu PBR. Mỗi loài mới tối đa một bản vẽ AI, chỉ vẽ lại khi bản vẽ không qua cửa kiểm tra.

**Ngoài phạm vi.** Tả thực. Thêm hàng loạt trang bị. Huấn luyện tiếp bộ nhận dạng ảnh. Đưa Blender hay bộ dựng vào EXE.

**Cách phát triển.** Engine lớn lên qua từng nhân vật độc bản, theo [lộ trình nhân vật](characters.md). Agent được phép thêm cách tạo hình khi thiết kế cần. Các bước dưới đây là danh mục năng lực, mở ra khi có nhân vật cần tới.

**Nghiệm thu cả kế hoạch.** Sáu nhân vật trong lộ trình qua mọi phép đo mức chặn ở [bước 1](phase-01-thuoc-do-va-ngon-ngu-cham.md) và các phép đo độc bản, tối đa 4 lượt sửa. Lõi và bộ sinh không có mã riêng cho nhân vật nào. Người dùng duyệt cặp ảnh cuối của từng nhân vật.

## Bằng chứng nền

| Điều đã thử hoặc đọc | Kết quả | Hệ quả |
|---|---|---|
| Uốn cả không gian thay vì dời bộ phận ([kết quả](../reports/261225-tu-khop-va-thuoc-do.md)) | Hổ 0,919/0,883/0,918 → 0,965/0,929/0,962. Sói 0,872/0,842/0,858 → 0,942/0,942/0,946. 1 khối, đủ chỏm, dưới 30 giây mỗi con | **Thay cách khớp theo bộ phận** |
| Cho máy nhích tự do 339 số của con hổ, chỉ nhìn hình bóng | Khớp trước 91→94%, bên 88→97% trong 84 giây. Nhưng [hình](research/fit-points.jpg) mất chỏm đuôi và lông ngực, tách 4 mảnh | Không chấm bằng hình bóng đơn lẻ, không cho nhích từng điểm |
| Chỉ cho dời và co giãn 10 bộ phận, 54 số | Trước 91→96%, bên 88→94% trong 77 giây. [Hình](research/fit-parts.jpg) còn 1 khối, giữ chỏm đuôi, tai, bờm. Vài chỏm lông ngực bị thân che bớt | Từng là cách chính, đã thay |
| Đo sói với bản vẽ | Trước 89%, sau 87%, bên 55%. Góc "nghiêng" khớp nhất ở khoảng 50° | Bản vẽ phải qua kiểm tra góc trước khi dùng |
| [3DCodeEdit](https://arxiv.org/abs/2610.38231) | Người duyệt riêng, chấm từng mục kèm bằng chứng và gợi ý: tỉ lệ đạt hết 67,6→83,0% với Claude Opus 5.5. Tự nhìn ảnh: 74,0% | Tách người duyệt khỏi người dựng |
| [3DCodeBench](https://arxiv.org/abs/2606.01057) | Tự phê bình chung chung gần như không tăng điểm. Khoảng 90% lỗi chạy là gọi sai API Blender | Danh sách kiểm cụ thể, agent chỉ gọi hàm có sẵn |
| [Planner-Actor-Critic](https://arxiv.org/abs/2601.05016) | Sau khoảng 3 lượt, chất lượng chững hoặc giảm | Giữ bản tốt nhất, trần 4 lượt |

Số liệu khớp hình không tính vùng chân dưới 27 cm ở mặt bên, vì bản vẽ đặt chân so le. Đây là một ca, mới là bằng chứng khả thi. Tái chạy: chép `props/creature/*.py` và hai file trong `research/` vào cùng thư mục rồi chạy `python fit-parts-probe.py <design.jpg>` (cần thư mục cha ghi được).

## Danh mục năng lực

| Bước | Năng lực | Phụ thuộc | Trạng thái |
|---|---|---|---|
| 1 | [Thước đo và ngôn ngữ chấm](phase-01-thuoc-do-va-ngon-ngu-cham.md) | không | một phần |
| 2 | [Tự khớp hình](phase-02-tu-khop-hinh.md) | 1 | một phần |
| 3 | [Khuôn loài, xương và hoạt ảnh có sẵn](phase-03-khuon-loai-xuong-hoat-anh.md) | 2 | chờ |
| 4 | [Khâu hoàn thiện chung](phase-04-khau-hoan-thien-chung.md) | 1 | một phần |
| 5 | [Giáp và trang phục mới](phase-05-giap-va-trang-phuc.md) | 2, 4 | chờ |
| 6 | [Mặt, biểu cảm, tóc](phase-06-mat-bieu-cam-toc.md) | 1, 4 | chờ |
| 7 | [Một lệnh, vòng tự sửa, phát hành](phase-07-mot-lenh-va-phat-hanh.md) | 1–6 | một phần |

Bước 1 và 2 làm trọn vẹn trước, trên sói và hổ. Từ bước 3, chỉ làm phần mà nhân vật hiện tại cần. Sau mỗi nhân vật, commit và dừng để người dùng xem ảnh.

## Dùng lại thay vì tự viết

Xem [danh sách đầy đủ và giấy phép](reuse.md). Tóm tắt: Mesh2Motion cho thú, Quaternius cho người, AutoRemesher cho lưới, Poly Haven và ambientCG cho vật liệu, Blender Rigify, Godot có sẵn xương nảy và IK. **Tải file nào cũng hỏi người dùng trước**, kèm tên, nguồn và dung lượng.

**Mốc chất lượng.** Xem [model mẫu](benchmarks.md): lấy số đo từ model có giấy phép rõ, không chép hình.

## Rủi ro chính

| Rủi ro | Dấu hiệu | Xử lý |
|---|---|---|
| Bản vẽ AI không nhất quán giữa các góc | Chiều cao mắt, tai, vai lệch quá 3% giữa các góc | Vẽ mặt trước trước, dùng làm mẫu cho mặt bên. Quá 2 lần thì chọn mặt trước làm chuẩn |
| Hình bóng không thấy chỗ lõm | Mặt phẳng dù khớp cao | Mốc mặt, vùng màu và người duyệt nhìn góc 3/4 |
| Đồ có sẵn lệch phong cách | Vượt bảng phong cách ở bước 1 | Lấy cấu trúc, xương, chuyển động. Hình và màu vẫn của engine |
| Sa đà làm công cụ, nhân vật mãi không xong | Quá 3 năng lực mới cho một nhân vật | Làm chi tiết đó riêng cho nhân vật, ghi nợ |
| Các nhân vật giống nhau | Hình bóng trùng từ 85% ở mọi góc | Đổi cấu trúc ở tầng độc bản |
| Người duyệt AI thiên vị | Đảo thứ tự ảnh thì đổi ý | Hỏi hai lần đảo thứ tự, chỉ nhận khi trùng |
| Lưới hở làm Blender ngốn RAM | Đã gặp với hổ, 16 GB | Giữ phép kiểm trong `sculpt.py`, giới hạn thời gian mọi lệnh |

## Liên hệ kế hoạch cũ

Các mục còn mở của [nhân vật mô-đun](../261225-1618-godot-character/plan.md) về bộ nhận dạng ảnh dừng lại ở đây: bộ này chỉ chọn món trong thư viện, bản thử đúng hết mọi món ở khoảng 23% ảnh. Nó vẫn được giữ cho chế độ phối đồ. Bước 7 thay đường nhận ảnh.

## Câu hỏi còn mở

1. Phong cách: anime cách điệu với vật liệu PBR. Cần xác nhận trước bước 4.
2. Khi AI và người dùng chọn khác nhau, mặc định theo người dùng và lưu cặp ảnh làm mẫu neo.
