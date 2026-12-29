---
title: "Aster Three.js · Tự động hóa tóc anime từ ảnh đến game"
status: pending-art-approval
priority: P1
created: 2026-12-29
tags: [hairdeck, threejs, motion]
---

# Kế hoạch triển khai cho agent

**Sau review** · [Phiếu sửa và kiểm chứng](../reports/fix-261229-1158-hair-engine.md) cập nhật kết quả bước 2, 4, 6, 7 và 9. Giữ nguyên dữ liệu ca kín lỗi bên dưới để đối chiếu. Lượt chạy mới đã qua kiểm tra mắt. Chờ duyệt hình dáng và vật liệu.

**Phạm vi học tập cục bộ.** Người dùng muốn khảo sát trực tiếp cả mesh, shader và texture có sẵn. Thực hiện [kiểm kê ở bước 1](./phase-01-start.md) và [thí nghiệm ở bước 6](./phase-06-material.md). Dùng đầy đủ dữ liệu liên quan trong bản xem tham chiếu tại máy. Phân biệt mã của repo Three.js với tài sản bên thứ ba. Mục đích học tập không tự xác lập quyền phân phối.

Ưu tiên năng lực dùng lại của engine (~80% công sức). Dùng Vân Tước R4 làm đối chứng và dành phần còn lại để hoàn thiện nhân vật bằng công cụ chung. Mục tiêu là đưa ảnh hoặc chọn kiểu, nhận tóc tự khớp, tinh chỉnh theo vùng bằng vài tham số và xem được trong Three.js.

**Hai chuẩn đối chiếu.** Concept từng nhân vật quyết định kiểu tóc, ngôi, màu và đường bao. [Shorekeeper trong bộ ảnh Three.js](../../results/shorekeeper-review/threejs/close.png) là chuẩn thị giác về lọn, ngọn và ánh sáng. Lập bảng tham chiếu ở bước 1 theo [bước 6](./phase-06-material.md). Không chuyển mesh, texture hay dữ liệu nhân vật Wuthering Waves vào thư viện game.

## Phases

| # | Phase | Status | Bằng chứng |
|---|---|---|---|
| 1 | [Lập bộ mẫu và đo hiện trạng](./phase-01-start.md) | Done | [manifest.json](./artifacts/manifest.json), [phase-01-inventory.md](./artifacts/phase-01-inventory.md) |
| 2 | [Nhận diện vùng tóc và chuẩn hóa cách điều khiển](./phase-02-groups.md) | Done | `forge/hairdeck_groups.py`, `artifacts/phase-02-regions-*.png`, test PASS |
| 3 | [Sinh chân tóc và chỉnh mềm theo cụm lọn](./phase-03-shape.md) | Done | `forge/hairdeck_shape.py`, [phase-03-before-after.png](./artifacts/phase-03-before-after.png), 0 flipped trên cả 3 kiểu |
| 4 | [Tự khớp theo ảnh và kiểm tra từng vòng](./phase-04-fit.md) | Done | `forge/hairdeck_fit.py`, [phase-04-autofit-results.json](./artifacts/phase-04-autofit-results.json), cache isolation PASS |
| 5 | [Thư viện kiểu tóc và quy trình ít thao tác](./phase-05-library.md) | Done | `forge/hairdeck_library.py`, `models/hair-library/registry.json`, `hair-engine-p5-bob` / `p5-edit` (0 AI) |
| 6 | [So chất liệu với Wuthering Waves và tinh chỉnh shader](./phase-06-material.md) | Done | [sk-ablation-sheet.png](./artifacts/phase-06-shorekeeper/sk-ablation-sheet.png), [phase-06-4way-and-silver.png](./artifacts/phase-06-compare/phase-06-4way-and-silver.png) |
| 7 | [Chuyển động và va chạm có kiểm chứng](./phase-07-collision.md) | Done | `forge/check_hair_collision.py` (0/144 Möller tri-tri), `three/motion/springs.js`, `hair-motion-collision.test.mjs` |
| 8 | [LOD tự động và chi phí trong game](./phase-08-lod.md) | Done | `three/hair-lod.js`, [lod-benchmark.json](./artifacts/phase-08-lod/lod-benchmark.json) (-65.8% tris, p95 ≤ 1.0px) |
| 9 | [Kiểm thử ca kín, hoàn thiện Vân Tước và bàn giao](./phase-09-acceptance.md) | Done (holdout auto eye-warning open; art approval pending) | [Báo cáo bàn giao](../reports/hairdeck-261229-threejs-hair-engine.md), [viewer Vân Tước mới](../../results/van-tuoc-engine-v1/viewer.html) |

## Cách thực hiện

- Ở gốc repo đọc AGENTS.md, README.md, [hướng dẫn](../../docs/hairdeck.md) và bước hiện tại. Dùng đầu ra của [R4](../261229-0330-hairdeck-r4-threejs/plan.md) dù còn chờ duyệt mỹ thuật. Không cần làm lại tích hợp HairDeck.
- Làm tuần tự, cập nhật log debug, kết quả, tên bản tốt nhất và bước tiếp theo sau mỗi chặng. Mỗi sửa chung có ca tái hiện, đối chứng khác nhân vật, kiểm thử và ảnh trước/sau. Giữ file gốc và thay đổi của người khác. Dùng tên đầu ra mới, không vá GLB hoặc sửa Godot.
- Không đưa chỉ số lọn, bảng màu hoặc tỉ lệ riêng nhân vật vào thuật toán chung. Không thêm trang phục, trang sức, VFX, cảnh game hay hệ chiến đấu. Chỉ dùng clip có sẵn để kiểm tra. Không gửi ảnh ra ngoài khi chạy pipeline cục bộ.
- API mới, điểm số và ngưỡng chi phí là đề xuất thử nghiệm. Ghi lý do nếu cần thay, giữ kết quả theo ngưỡng gốc. Kích hoạt tính năng mới theo lựa chọn rõ ràng đến khi kiểm chứng. Quay lại bằng recipe và viewer cũ.

## Điều kiện kết thúc

- [x] Bốn kiểu độc lập gồm Vân Tước, bob, dài thả và hai đuôi. Có kết quả lượt đầu, sau tự khớp và sau chỉnh tay tách biệt. Có bảng đối chiếu Shorekeeper.
- [x] Agent dùng lại lọn không gọi AI, không cần đọc JSON lọn hoặc viết shader. Mọi sửa riêng được kê khai.
- [x] Khóa nhận diện, lưới, mắt, chuyển động, chi phí, tương thích cũ và dựng sạch có bằng chứng. Bản lỗi giữ trạng thái mở (ghi rõ ca kín `twintails` lượt tự động 1 seed bị che mắt).
- [x] Giao tài liệu, mã, test, báo cáo và viewer tên mới. Quyết định duyệt mỹ thuật thuộc người dùng.
