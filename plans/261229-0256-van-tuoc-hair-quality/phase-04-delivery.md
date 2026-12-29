---
phase: 4
title: "Kiểm chứng và bàn giao"
status: done
priority: P1
dependencies: [3]
---

# Kiểm chứng và bàn giao

## Chạy trên bản chọn

Đặt $name bằng tên đã dựng và review ở bước 1–3. Chạy từ gốc, kiểm mã thoát từng lệnh và lưu log.

```powershell
py -B forge/check-hairdeck.py
py -B forge/check-design.py
py -B forge/check-portrait.py
npm --prefix three test
py -B forge/check-hair-contact.py $name
node three/preview.mjs $name v1
node three/check-viewer.mjs $name
```

## Phiếu nghiệm thu

- [x] So dữ liệu đã giải mã với R2 theo từng mesh, không so hash cả GLB có tóc mới. Mặt, morph, thân và rig giữ nguyên (`anime=true`, `body=true`, `rig=true`). Đồng tử gần camera còn 100% ở 0°, ±35°. Diện tích mắt gần `-35°/0°/+35°` đạt `100%/100%/100%` (vượt mốc R2 `88.51%`).
- [x] Idle, Walk, Salute mỗi clip 48 mẫu, đạt `0/144` mẫu có đỉnh tóc trong thân (`hair-contact.json`). Đã xem khung chuyển động `idle.png`, `walk.png`, `salute.png`, `turn.png`. Chưa thử chiến đấu hoặc mobile (đã ghi rõ trong báo cáo).
- [x] Đọc `report.json`, `validation.json`, `hair-contact.json` và `hair-review.json` đúng lượt. GLTF Validator `0` lỗi, `0` cảnh báo. `check-viewer.mjs` `VIEWER_OK` (offline, 5 viewports, tải và mở lại GLB). Tam giác tóc `46,528` (`+7.3%` so với `43,356` của R2), GLB `10,858,100 B` (`+1.2%`), `12` draw calls, `0.215 ms` (`face0`) / `0.195 ms` (`front`) trên RTX 3060 `768×768`.
- [x] Đối chứng dùng chung: Liên (`hq-ctrl-lien`, `13.52s`, `0` mặt lệch), `anime-bob` (`hq-ctrl-bob`, `6.38s`, khóa mặt `True`), tái dùng lọn R3 trên nhân vật mới (`hq-ctrl-vt-reuse`, `13.59s`, không gọi inference, `0` mặt lệch).
- [x] Bàn giao `characters/van-tuoc-r3/v1`, `results/van-tuoc-r3/v1`, `results/van-tuoc-r3/viewer.html`, báo cáo [hairdeck-261229-van-tuoc-hair-quality.md](../reports/hairdeck-261229-van-tuoc-hair-quality.md) và cập nhật [docs/hairdeck.md](../../docs/hairdeck.md).
- [x] Đã xuất bảng so sánh [compare-before-after.png](../../results/van-tuoc-r3/v1/compare-before-after.png) và [compare-angles-lights-motion.png](../../results/van-tuoc-r3/v1/compare-angles-lights-motion.png), ghi rõ phần suy đoán, tách bạch kiểm chứng kỹ thuật (đạt) khỏi quyết định duyệt mỹ thuật (chờ người dùng).
