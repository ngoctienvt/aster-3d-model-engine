---
phase: 3
title: "Kiểm tra lưới và ánh sáng"
status: done
priority: P1
dependencies: [2]
---

# Kiểm tra lưới và ánh sáng

## Chẩn đoán tại nguồn

1. Tái đo trên R2 và bản chọn. Lần trước ghi nhận 254 tam giác có pháp tuyến trung bình ngược hướng mặt, gồm 230 ở nắp và 24 ở thành lọn. Đây là dấu hiệu cần xác minh. Đếm riêng tam giác suy biến, chiều quấn sai, pháp tuyến sai và đường biên da đầu có chủ ý. Ghi lọn, tiết diện và góc nhìn tái hiện.
2. Trong forge/hairdeck_mesh.py kiểm tra frames, section, scalp và make. So tích có hướng hai cạnh với hướng ra ngoài mong đợi. Kiểm tra điểm trùng, khung bị lật, bán kính quá lớn ở khúc cua, nắp dùng chung pháp tuyến thành. Chỉ sửa nguyên nhân đã tái hiện. Giữ UV, màu gốc tới ngọn, hướng lọn, trọng số và định dạng cards. Không che lỗi bằng vật liệu hai mặt.
3. Sau khi lưới ổn, so cùng lưới dưới ánh sáng trước, xiên và sau. Kiểm tra hướng lọn qua three/character.js và three/anime-shader.js. Nếu còn vệt nhựa hoặc sọc cắt ngang, chỉnh dải sáng theo hướng lọn và tách sáng tối giữa lớp trên nhánh anime-hairdeck. Giữ màu xanh đen, chuyển ngọn ngọc lam và bóng mái trên trán. Đối chiếu khi xoay camera để bắt nhấp nháy.
4. Thêm ca hồi quy nhỏ vào forge/check-hairdeck.py cho lỗi đã chứng minh. Nếu sửa shader, kiểm cả tóc mặc định trong three/tests. Ghi log trước và sau. Tắt từng thay đổi để phân biệt hiệu quả hình học và chất liệu.

## Điều kiện đạt

- [x] Không còn mặt lật hoặc gập đã xác nhận, không có NaN hay tam giác suy biến mới. Giải trình các ngoại lệ bằng vị trí và ảnh. Không ép đóng da đầu chỉ vì đếm cạnh hở.
- [x] Ảnh đổi sáng không có chớp sáng, khe xuyên hoặc mất chi tiết mái. Tóc ngoài HairDeck giữ cách hiển thị cũ. Nếu thay đổi chung làm hỏng mẫu khác, loại riêng thay đổi đó và giữ bản tạo hình đã đạt.

## Kết quả lưới và ánh sáng (2026-12-29)

- **Chẩn đoán trước sửa:** R2 có `255` tam giác lệch pháp tuyến (`231` ở nắp do dùng chung pháp tuyến thành + `24` ở thành lọn trên 6 lọn `#1, #2, #6, #16, #48, #65` do gập khúc cua gấp trên bản rộng và stencil 5 điểm). `P2f` còn `198` tam giác lệch (`197` ở nắp). `212` cạnh hở hoàn toàn đến từ lớp `scalp` có chủ ý (`0` non-manifold, `0` suy biến, `0` NaN).
- **Sửa lưới tại nguồn (`forge/hairdeck_mesh.py`, bản `van-tuoc-hq-p3a`):** Thay stencil 5 điểm trong `frames()` bằng tiếp tuyến trung bình dây cung, thêm `_clamp_folds()` chống tự gập trên khúc cua gấp, chuẩn hóa chiều quấn thể tích dương và tính pháp tuyến đỉnh trọng số diện tích trực tiếp từ tam giác đã định hướng (giữ nguyên topology kín `len(f)=16n-4`, `edges=2`).
  - Kết quả sau sửa trên cả R2 lẫn P2f/P3a: **`0` tam giác lệch pháp tuyến ở nắp, `0` ở thành lọn, `0` suy biến, `0` NaN** (`check-hairdeck.py` `8/8` pass kể cả ca hồi quy mới `test_sharp_bend_and_cap_normals_do_not_invert`).
- **Nâng cấp phản sáng (`three/anime-shader.js` nhánh `cardColor` riêng cho `anime-hairdeck`, bản `van-tuoc-hq-p3b`):** Phản sáng dị hướng Kajiya-Kay 2 dải có dịch tiếp tuyến theo sợi tóc và khử răng cưa `fwidth`, tăng chiều sâu rãnh tách lớp và thêm viền ngược sáng `rimBack`, giữ nguyên 100% màu xanh đen, chuyển ngọn ngọc lam và bóng mái trên trán; nhánh tóc thường không đổi (`npm --prefix three test` `19/19` pass). Đối chiếu `p3a` vs `p3b` (cùng SHA256 GLB) trên `key`, `side`, `rim` và góc xoay `-90°..+90°`: dải sáng trượt mượt, không chớp sáng hay sọc ngang.
