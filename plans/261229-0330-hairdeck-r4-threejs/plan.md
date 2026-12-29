---
title: "Vân Tước R4 · Hoàn thiện tóc anime và vật liệu HairDeck cho Three.js"
description: "Chỉnh hình, chuẩn hóa preset, kiểm chuyển động, chi phí và tái sử dụng"
status: pending-art-approval
priority: P1
created: 2026-12-29
tags: [hairdeck, threejs, shader]
---

# Bàn giao cho agent triển khai R4

Thực hiện từ D:\3D Model Engine theo thứ tự bên dưới. Giữ [R3](../../results/van-tuoc-r3/viewer.html) làm đối chứng bất biến. Đích tạo hình là [concept Vân Tước](../../characters/van-tuoc/concept.png), bỏ phụ kiện. Đích vật liệu là tóc xanh đen mềm, có chiều sâu giữa lớp, phản sáng theo lọn và ngọn đuôi xanh ngọc. Wuthering Waves chỉ dùng tham chiếu chất lượng. Không nhập tài sản game khác.

**Mở trước** [ảnh R3](../../results/van-tuoc-r3/v1/hair-review.png), [so concept](../../results/van-tuoc-r3/v1/compare-before-after.png), [đèn và tư thế](../../results/van-tuoc-r3/v1/compare-angles-lights-motion.png), [hướng dẫn HairDeck](../../docs/hairdeck.md). [Plan R3](../261229-0256-van-tuoc-hair-quality/plan.md) vẫn chờ duyệt mỹ thuật. Có thể bắt đầu R4 từ dữ liệu hiện có.

## Phases

| # | Phase | Status | Bằng chứng |
|---|---|---|---|
| 1 | [Khóa bản đối chứng và công cụ đo](./phase-01-start.md) | Done (`van-tuoc-r4-base`) | Mốc R3 và ảnh A |
| 2 | [Chỉnh ngôi, mái, mai và đuôi tóc](./phase-02-sculpt.md) | Done (`van-tuoc-r4-b2`) | Lưới B đã kiểm |
| 3 | [Chuẩn hóa vật liệu dùng chung và dữ liệu lọn](./phase-03-material.md) | Done (`hairdeck_material.py`) | Preset tái sử dụng |
| 4 | [Hoàn thiện sáu thành phần chất liệu](./phase-04-shader.md) | Done (`cardColorV1`, 28 ablation/lighting/spin shots) | [compare-ablation.png](../../results/van-tuoc-r4/v1/compare-ablation.png) |
| 5 | [Kiểm tra hình học, khóa nhận diện và chuyển động](./phase-05-motion.md) | Done (`0/144` contact, `0` mesh errors, identity lock `true`) | [hair-motion-audit.json](../../results/van-tuoc-r4/v1/hair-motion-audit.json) |
| 6 | [Đo chi phí, giảm chi tiết và kiểm tra hồi quy](./phase-06-performance.md) | Done (`+11.6%` face0 GPU, 12 draws, 3 cross-char controls) | [compare-abcd.png](../../results/van-tuoc-r4/v1/compare-abcd.png) |
| 7 | [Dựng sạch, kiểm thử và bàn giao duyệt](./phase-07-handoff.md) | Done (`van-tuoc-r4` == `van-tuoc-r4-repro`, `VIEWER_OK`) | [Báo cáo giao R4](../reports/hairdeck-261229-r4-delivery.md) & [Viewer R4](../../results/van-tuoc-r4/viewer.html) |

## Quy tắc thực hiện

- Đọc AGENTS.md, README.md và file bước đang làm. Sau từng bước ghi bản tốt nhất, lệnh, bằng chứng, phần chưa đạt và điểm tiếp tục. Chỉ chuyển bước khi qua điều kiện tương ứng. Giữ log debug. Không biến tên bước thành tên API.
- Ưu tiên chỉnh 92 lọn R3 bằng script riêng. Không sinh lại bằng AI. Mỗi vòng xem ảnh ghép nhỏ và JSON tóm tắt, chỉ mở crop lỗi. Không đưa toàn bộ cards vào hội thoại. Mỗi thay đổi dùng chung phải có ca tái hiện, đối chứng khác nhân vật và kiểm thử hồi quy.
- Giữ nguyên mặt, mắt, morph, thân, 80 xương và clip. Chỉ chỉnh tóc, trọng số tóc, vật liệu và công cụ cần để tạo hoặc đo chúng. Không thêm đồ, trang sức, cảnh, VFX, Godot hoặc hệ chiến đấu. Không vá GLB, không ghi đè R3, không dùng git checkout để hoàn tác.
- Hợp đồng preset và ngân sách trong kế hoạch là đề xuất triển khai. Kiểm API trước khi ghi lệnh vào tài liệu. Đích bàn giao là người dùng có thể đổi kiểu hoặc chất liệu bằng công thức mà không cần viết shader.

## Nghiệm thu cuối

- [x] Tạo hình đạt cổng kỹ thuật ở chính diện, hai góc nghiêng, sau lưng và 158 px; dải sáng, lớp tóc và ngọn đọc rõ khi đổi đèn và xoay 360° (chờ người dùng chốt mỹ thuật).
- [x] Mặt, 9 morph, thân và 80 xương trùng R3; `0` lỗi lưới; mắt thoáng `100%/100%/100%`; `0/144` mẫu xuyên thân trên `Idle/Salute/Walk`; đã có kiểm tra khoảng cách bề mặt bổ sung và công khai giới hạn ứng suất ±45°.
- [x] Vật liệu `hair_material` v1 tái sử dụng được (`4` preset, `--catalog`), GLB R3 cũ tương thích ngược (`hairMatVersion=0`), có benchmark WebGL2 công bằng, tái dựng độc lập khớp SHA-256 (`van-tuoc-r4` == `van-tuoc-r4-repro`) và viewer offline (`VIEWER_OK`).
- [ ] Duyệt mỹ thuật cuối cùng của người dùng sau khi xem bộ ảnh so sánh và viewer R4.
