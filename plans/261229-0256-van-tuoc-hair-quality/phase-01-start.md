---
phase: 1
title: "Dựng đối chứng"
status: done
priority: P1
dependencies: []
---

# Dựng đối chứng

## Đầu vào và cách chạy

Giữ nguyên R1, R2 và mọi thay đổi sẵn có. Kiểm tra git status, tìm báo cáo tóc trong plans/reports và đọc docs/improve-engine.md trước khi sửa chung. Dùng [công thức](../../characters/van-tuoc-r2/v1/recipe.json) và [85 lọn đã tinh chỉnh](../../characters/van-tuoc-r2/v1/assets/anime-hairdeck/cards.json). Đây là kết quả AI cộng chỉnh tay. Không dùng viewer van-tuoc đời đầu làm mốc.

```powershell
py -B forge/anime-design.py --catalog
$name = 'van-tuoc-hair-base'
$cards = 'characters/van-tuoc-r2/v1/assets/anime-hairdeck/cards.json'
py -B characters/van-tuoc/build-model.py --name $name --hairdeck $cards --fringe-left 0.85 --fringe-right 0.98 --sidelocks 0.95 --clearance 0.15
node three/review.mjs $name v1
```

Mỗi lần dùng tên trống ở cả characters và results. Dừng tại lệnh lỗi. Lưu nhật ký dưới .build, ghi lệnh, phiên bản, hash nguồn và đầu ra. Đường dựng riêng giữ thân trơn. Không dùng --from cho công thức này.

## Đo cùng điều kiện

1. Giữ view.json, ánh sáng, pose và độ phân giải. So manifest, lưới mặt, morph, thân, rig với R2. Nếu GLB khác hash, giải thích khác biệt theo từng phần trước khi chỉnh.
2. Đọc report.json của lượt mới. Đường riêng cần nối bước đo sau review nếu thiếu. Dùng comparison trong forge/anime_score.py với cùng ảnh và mốc gốc, read_cards của forge/hairdeck_source.py rồi contact_sheet trong forge/hairdeck_author.py. Xác minh nguồn mốc trước khi dùng dữ liệu tạm. Nếu thiếu, lập lại mốc và đo cả hai bản cùng phương pháp. Không chép số cũ.
3. R2 ghi IoU toàn tóc 0,6630, mái 0,7225, đỉnh 0,7464, trái 0,6784, phải 0,4091. Trái phải theo ảnh. Kiểm tra lớp phủ mặt nạ để loại sai lệch do trâm, dây đỏ và vùng khuất. Giữ riêng số gốc và số đã loại phụ kiện.

## Điều kiện đạt

- [x] Lưu được ảnh bốn góc, số đo mắt và vùng tóc, hash từng phần ngoài tóc. Ghi rõ mọi sai khác môi trường.
- [x] Lưu lệnh tạo lại ảnh và số đo để bước sau dùng cùng quy trình. Nếu sai camera hoặc sai nhân vật, sửa phép so trước khi tối ưu.

## Kết quả đối chứng (2026-12-29)

- **Bản đối chứng:** `van-tuoc-hair-base` (`results/van-tuoc-hair-base/v1/character.glb`, `sha256=ab3f069cfd6419edd4257f6bd2369cb0f49f04a499ad971ce7e01ef92cc2a30e`, `10,728,956 bytes` — khớp từng byte với R2).
- **Khóa nhận diện ngoài tóc:** `anime=true`, `body=true`, `rig=true`, `nme=0.02622`, mắt gần `-35°/0°/35°` = `100%/100%/88.51%`, đồng tử `100%/100%/100%`, `hair-contact` = `0/144` khung xuyên thân.
- **Số đo vùng tóc gốc (`portrait.png`):** toàn tóc `0.6630`, `fringe=0.7225`, `crown=0.7464`, `left=0.6784`, `right=0.4091`.
- **Số đo đã loại phụ kiện (`hair-portrait.png`):** toàn tóc `0.6935`, `fringe=0.7225`, `crown=0.8039`, `left=0.7001`, `right=0.4139` (`right` dư `16,741 px`, `left` thiếu `12,664 px`, `fringe` thiếu `5,555 px`).
- **Công cụ đo tái dựng:** `.build/van-tuoc-hq/measure.py`, nhật ký tại `.build/van-tuoc-hq/phase1-*.log`.
