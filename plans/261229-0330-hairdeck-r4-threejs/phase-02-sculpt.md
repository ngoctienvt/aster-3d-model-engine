---
phase: 2
title: "Chỉnh ngôi, mái, mai và đuôi tóc"
status: done
priority: P1
dependencies: [1]
---

# Chỉnh ngôi, mái, mai và đuôi tóc

## Tạo hình riêng Vân Tước

Dùng [chân dung](../../characters/van-tuoc/portrait.png), [nghiêng](../../characters/van-tuoc/side.png) và [sau](../../characters/van-tuoc/rear.png). Trái phải theo ảnh. Giữ ngôi lệch, đường quét sang trái, búi cao, đuôi dài xanh ngọc và hai mắt thoáng. Đỉnh đầu và vùng dưới trâm là suy đoán.

1. Tách ảnh chẩn đoán da đầu, lọn, đường viền và bóng mái lên trán. Xác định chữ V do scalp trong forge/hairdeck_mesh.py, gốc lọn hay bản đồ shadow. Sửa đúng nguồn. Cho đường tóc chuyển mềm từ ngôi sang hai thái dương. Không hạ cả mái để che lỗi.
2. Mái bên trái đang dày như dải cứng. Chọn lọn chính, phụ, lọn mảnh. So điểm gốc, đỉnh cong, khe giữa lọn và ngọn với mẫu. Biến thiên bề rộng, xoắn và độ thuôn. Tránh khe da sáng nhọn bên phải ở góc 35°.
3. Mai đang thẳng như kim. Tạo cung ôm gò má rồi tách nhẹ ở hàm, lệch độ dài và bề rộng hai bên. So cả hai góc nghiêng. Không đưa lọn ra trước ngực như R2.
4. Giữ búi gọn, kiểm tra tiếp tuyến điểm gom và đuôi. Tách khối đuôi thành lớp chính, lọn phụ và vài ngọn cong có độ dài khác nhau. Giữ thể tích khi nhìn sau và khoảng hở vai khi quay.
5. Mở rộng [script tạo hình](../../characters/van-tuoc/sculpt_hair.py) bằng bước R4 độc lập có kiểm tra hash, tên nhóm và tham số tuyệt đối. Đọc R3, xuất cards mới, từ chối ghi đè. Giữ nguyên đường dựng p2c. Không đưa chỉ số lọn Vân Tước vào forge. Mỗi lượt chỉ đổi một nhóm, lưu tên tốt nhất và lý do chọn.

## Điều kiện đạt

- [x] B tốt hơn A ở cả trán, độ mềm mái, mai và đuôi khi xem ảnh màu phẳng (`van-tuoc-r4-b2`, [hair-detail-sheet.png](../../results/van-tuoc-r4-b2/v1/hair-detail-sheet.png)). Không còn ngọn gãy, lọn lơ lửng, tóc xuyên má, da đầu lộ bất thường. Tại 158 px nhận ra mái lệch và búi cao.
- [x] Báo chênh lệch từng vùng trên cùng mask (`van-tuoc-r4-b2`: `right` sạch tăng `0.5857→0.5898`, `fringe=0.7303` với `extra_px=109` sau khi bỏ đỉnh chữ V của `scalp()`, `crown` sạch `0.8294`, `left` sạch `0.6105`, toàn tóc sạch `0.7113`; không bù điểm bằng phồng tóc).
- [x] Chạy kiểm tra mắt (`100%/100%/100%` gần & đồng tử) và `0/144` mẫu xuyên thân trước khi chọn B (`characters/van-tuoc/cards-r4.json`, `sha256=b2214865...`, giữ nguyên đường `--stage p2c`).

## Kết quả Phase 2 (2026-12-29)

- **Bản B được chọn:** `van-tuoc-r4-b2` (`results/van-tuoc-r4-b2/v1/character.glb`, `sha256=03b89fed...`, `46,528` tam giác, `0` lỗi lưới).
- **Chẩn đoán và sửa đúng nguồn:** Xác định đỉnh chữ V giữa trán do `scalp()` trong [forge/hairdeck_mesh.py](../../forge/hairdeck_mesh.py) (`-0.28*exp(-(part/0.06)^2)` và `0.08*sin(32*a)`). Đã sửa `scalp()` sang cung trán mượt; mở rộng [characters/van-tuoc/sculpt_hair.py](../../characters/van-tuoc/sculpt_hair.py) với `--stage r4` độc lập đọc từ `cards-r3.json`, từ chối ghi đè.
