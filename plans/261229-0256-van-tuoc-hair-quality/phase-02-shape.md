---
phase: 2
title: "Chỉnh hình theo concept"
status: done
priority: P1
dependencies: [1]
---

# Chỉnh hình theo concept

## Thứ tự thử

Dùng cùng vật liệu R2. Mỗi lượt chỉ đổi một nhóm, giữ bản tốt hơn làm đầu vào. Xem ảnh ghép nhỏ và JSON tóm tắt trước, chỉ mở crop lỗi. Không đưa toàn bộ cards.json vào hội thoại.

1. **Mái và trán** — Ở chính diện R2, chân tóc giữa trán có cạnh gãy và mái lớn dính thành khối. Đánh dấu ngôi, điểm uốn và ngọn trên [chân dung](../../characters/van-tuoc/portrait.png). Cho lọn chính quét sang trái ảnh, xen lọn phụ ngắn hơn, thu ngọn và để khoảng âm có chủ ý. Kiểm tra đỉnh bằng ảnh không cắt búi.
2. **Bên phải ảnh và hai mai** — So mặt nạ đã kiểm ở bước 1. Tách phần thiếu bề rộng khỏi phần sai đường cong. Chỉnh từng gốc, điểm giữa và ngọn để lọn đi theo thái dương, ôm má rồi rời hàm tự nhiên. Loại gấp khúc, tránh hai bên đối xứng máy móc. So 0° và ±35° sau mỗi lần.
3. **Đỉnh và đuôi** — So [nghiêng](../../characters/van-tuoc/side.png) và [sau](../../characters/van-tuoc/rear.png). Giữ điểm gom cao, độ dài và sắc ngọc lam đang ổn. Chỉ tách lớp khi đuôi nhập thành tấm. Kiểm tra lọn nhỏ ở khoảng cách chơi.

## Cách lưu

Thử fringe_left, fringe_right, sidelocks và clearance trong miền catalog trước. Nếu không đủ, lưu phép chỉnh riêng dưới characters/van-tuoc theo nhóm chỉ số lọn kèm hash nguồn, xuất JSON mới đúng định dạng. Đặt tên nhóm, lưu giá trị tuyệt đối và ghi rõ có áp dụng hệ số R2 khi build để tránh nhân hai lần. Không sửa GLB, không đưa chỉ số lọn riêng vào forge. Nếu công cụ thiếu điều khiển chung, chứng minh trên nhân vật thứ hai trước khi mở rộng.

## Điều kiện đạt

- [x] Ảnh cạnh nhau cho thấy trán hết góc gãy, mai cong liền, ngọn tách được, không hở da đầu hoặc che đồng tử. Cỡ toàn thân 158 px vẫn đọc được mái lệch và đuôi cao.
- [x] Mục tiêu đề xuất là cải thiện vùng phải và giữ độ khớp mái so với đối chứng. Nếu số và ảnh mâu thuẫn, lưu overlay và giải thích từng vùng. Không bù điểm bằng cách phồng tóc. Nếu chưa cải thiện, quay về bản tốt nhất và đổi đường dẫn lọn thay vì đổi seed.

## Kết quả tạo hình (2026-12-29)

- **Bản chọn Phase 2:** `van-tuoc-hq-p2f` (92 lọn, xuất từ [sculpt_hair.py](../../characters/van-tuoc/sculpt_hair.py), dựng với hệ số đơn vị `fringe_left=1, fringe_right=1, sidelocks=1, clearance=0` để không nhân đôi hệ số R2).
- **Lộ trình thử từng nhóm:** `cut1` (chứng minh hệ số catalog không đủ: `right` chỉ `0.4200`) → `p2a` (mái & trán: `fringe` `0.7225→0.8085`) → `p2b` (khử phồng phải & mai chĩa `+Z`) → `p2c` (khử 2 tai búi, sửa lỗi kẹp `z_skull`) → `p2d` (mắt `+35°` đạt `99.94%`) → `p2e` (phát hiện chạm vai ở lọn `#9`) → `p2f` (khóa `0/144` khung xuyên thân).
- **So với R2 (`van-tuoc-hair-base`):**
  - Toàn tóc (gốc / loại phụ kiện): `0.6630 / 0.6935` → **`0.6791 / 0.7370`** (`+0.0435` bản sạch).
  - `fringe`: `0.7225` → **`0.7514`** (`+0.0289`).
  - `crown` (gốc / sạch): `0.7464 / 0.8039` → **`0.7954 / 0.8633`** (`+0.0594` bản sạch).
  - `right` (gốc / sạch): `0.4091 / 0.4139` → **`0.4113 / 0.5898`** (`+0.1759` bản sạch).
  - Mắt gần `-35°/0°/+35°`: `100%/100%/88.51%` → **`100%/100%/99.94%`** (đồng tử `100%`), `nme=0.02553`, `hair-contact=0/144`.
