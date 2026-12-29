---
title: "Vân Tước · Hoàn thiện tóc anime trên Three.js"
description: "Từ HairDeck R2 tới bản duyệt mỹ thuật, giữ nguyên mặt và thân"
status: pending-art-approval
priority: P1
created: 2026-12-29
tags: [threejs, hairdeck]
---

# Bàn giao cho agent thực hiện

Làm lần lượt bốn bước từ gốc D:\3D Model Engine. Đọc [quy tắc dự án](../../AGENTS.md), [HairDeck](../../docs/hairdeck.md) và bước đang làm. Ghi tên bản tốt nhất, đường dẫn bằng chứng và việc còn lại sau từng bước. Chỉ đánh dấu xong khi đã kiểm tra.

**Đích duyệt** là [chân dung](../../characters/van-tuoc/portrait.png) và [concept nhiều góc](../../characters/van-tuoc/concept.png). Bắt đầu bằng [ảnh R2](../../results/van-tuoc-r2/v1/hair-review.png), [số đo](../../results/van-tuoc-r2/v1/hair-review.json) và [viewer R2](../../results/van-tuoc-r2/viewer.html). Wuthering Waves chỉ gợi ý mức hoàn thiện ánh sáng và phân lớp. Không nhập tài sản game khác.

## Phases

| # | Phase | Status | Điều kiện chuyển bước |
|---|---|---|---|
| 1 | [Dựng đối chứng](./phase-01-start.md) | Done (`van-tuoc-hair-base`) | Tái hiện R2 và khóa nhận diện |
| 2 | [Mái, mai và đuôi](./phase-02-shape.md) | Done (`van-tuoc-hq-p2f`) | Hình khối đọc rõ ở nhiều góc |
| 3 | [Lưới và phản sáng](./phase-03-mesh-light.md) | Done (`van-tuoc-hq-p3a` / `p3b`) | Lọn không gập, ánh sáng đi theo tóc |
| 4 | [Kiểm chứng và bàn giao](./phase-04-delivery.md) | Done (`van-tuoc-r3`, chờ duyệt mỹ thuật) | So sánh được, tái dựng được, chờ người dùng duyệt |

Dùng kết quả đã có của [HairDeck](../261229-0109-hairdeck/plan.md) và [Vân Tước](../261229-0039-van-tuoc/plan.md). Không cần chờ đóng hai kế hoạch này. Không cài lại AI, không sửa Godot, mặt, thân, biểu cảm hay tư thế để khớp ảnh. Bỏ trang phục, trang sức, dây buộc nhìn thấy, đạo cụ và VFX.

## Nghiệm thu

- [x] Mái lệch mềm, mai ôm má và đuôi cao chuyển ngọc lam bám mẫu. Có ảnh concept, R2 và bản chọn đặt cạnh nhau ([compare-before-after.png](../../results/van-tuoc-r3/v1/compare-before-after.png), [compare-angles-lights-motion.png](../../results/van-tuoc-r3/v1/compare-angles-lights-motion.png)).
- [x] Giữ mặt, thân, mắt, rig và chuyển động theo bước 4 (`anime`/`body`/`rig` trùng từng byte với R2, mắt `100%`, `0/144` xuyên thân). Có đối chứng cho mọi thay đổi dùng chung (`hq-ctrl-lien`, `hq-ctrl-bob`, `hq-ctrl-vt-reuse`).
- [x] Có công thức, dữ liệu lọn, GLB, viewer offline, báo cáo và lệnh tái dựng. Kiểm chứng kỹ thuật đạt; **duyệt mỹ thuật đang chờ quyết định của người dùng**.
