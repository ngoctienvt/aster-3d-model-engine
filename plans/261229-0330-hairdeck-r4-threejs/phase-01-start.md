---
phase: 1
title: "Khóa bản đối chứng và công cụ đo"
status: done
priority: P1
dependencies: []
---

# Khóa bản đối chứng và công cụ đo

## Tái hiện trước khi sửa

Đọc [báo cáo R3](../reports/hairdeck-261229-van-tuoc-hair-quality.md) và [hướng dẫn cải tiến](../../docs/improve-engine.md). Chụp git status, lưu phiên bản mã liên quan kể cả file chưa theo dõi, hash đầu vào và log riêng. Không chạy lệnh hoàn tác hoặc ghi đè trong báo cáo cũ. Kiểm tra cả characters, results và logs/designs trước mỗi tên mới. Chạy PowerShell ở gốc repo, dừng nếu lệnh lỗi.

```powershell
py -B forge/anime-design.py --catalog
$name = 'van-tuoc-r4-base'
$cards = 'characters/van-tuoc/cards-r3.json'
Get-FileHash $cards
py -B characters/van-tuoc/build-model.py --name $name --hairdeck $cards
node three/review.mjs $name v1
py -B forge/check-hair-contact.py $name
```

92 lọn R3 đã chứa điều chỉnh R2. Giữ hệ số mặc định. SHA-256 nguồn 6d6eadf9801d373d7e60fe7430162de9bc2d2254096db9bd2ad5f8507546c582. GLB R3 4a9cd47994be63606d51726f25c0c14a4b78c1da6289bbddcd6b590b023e0d23. Nếu khác, giải thích theo mesh, camera và phiên bản trước khi so.

## Chuẩn hóa bằng chứng

1. Rà .build/van-tuoc-hq/{measure,diagnose_mesh,make_comparisons}.py. Đưa phần cần tái lập vào công cụ hoặc test được quản lý trong repo, bỏ số và chú thích kết quả viết cứng. Dùng forge/anime_score.py và hairdeck_author.contact_sheet. Không phụ thuộc thư mục tạm khi bàn giao.
2. Đóng băng view.json, mốc mặt, mặt nạ tóc, ánh sáng, biểu cảm, nền và kích thước. Lưu nguồn hoặc quy trình tạo mask bỏ phụ kiện, kèm hash. Đánh dấu vùng khuất. Tách số theo ảnh gốc và ảnh sạch. Nếu thiếu ảnh sạch, dựng lại đối chứng cho cả hai phiên bản.
3. R3 IoU gốc 0,6735, mái 0,7535, đỉnh 0,7831, trái 0,6138, phải 0,4166. Báo cáo cũ ghi toàn tóc sạch 0,7287 và phải sạch 0,5857. Không trộn hai thang hay suy ra điểm mỹ thuật.
4. Lưu A = lưới R3 + shader R3 trước khi thay mã. Sau đó tạo B = lưới mới + shader R3, C = lưới R3 + vật liệu mới, D = cả hai mới. Khi cần thêm thuộc tính cho C, xác nhận vị trí và chỉ mục trùng A. So A/B, A/C và B/D cùng điều kiện.

## Điều kiện đạt

- [x] Có ảnh A, hash phần đã khóa, số đo tái lập, đường dẫn và nhật ký. Lưu cả đối chứng Liên HairDeck và anime-bob trước khi sửa chung.
- [x] Có ảnh đầu trọn búi ở 0°, ±35°, ±90°, 180°, crop trán, mai, đuôi và toàn thân 158 px. Chỉ dùng ảnh của đúng lần chạy.

## Kết quả Phase 1 (2026-12-29)

- **Bản đối chứng A:** `van-tuoc-r4-base` (`results/van-tuoc-r4-base/v1/character.glb`, `sha256=4a9cd47994be63606d51726f25c0c14a4b78c1da6289bbddcd6b590b023e0d23`, khớp từng byte với R3; `cards-r3.json` `sha256=6d6eadf9801d373d7e60fe7430162de9bc2d2254096db9bd2ad5f8507546c582`).
- **Công cụ đo quản lý trong repo:** [forge/hairdeck_eval.py](../../forge/hairdeck_eval.py) (đọc số động từ lượt chạy, không phụ thuộc `.build`), ảnh sạch đóng băng tại [characters/van-tuoc/hair-portrait-clean.png](../../characters/van-tuoc/hair-portrait-clean.png) (`sha256=7ebba751...`).
- **Ảnh bằng chứng A:** [hair-detail-sheet.png](../../results/van-tuoc-r4-base/v1/hair-detail-sheet.png), [hair-review.png](../../results/van-tuoc-r4-base/v1/hair-review.png), [hair-eval.json](../../results/van-tuoc-r4-base/v1/hair-eval.json).
- **Đối chứng trước sửa chung:** `r4-ctrl-lien-a` (Liên HairDeck) và `r4-ctrl-bob-a` (`anime-bob`). Nhật ký tại `.build/van-tuoc-r4/phase1-*.log`.
