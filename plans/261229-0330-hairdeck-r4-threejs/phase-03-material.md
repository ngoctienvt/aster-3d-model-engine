---
phase: 3
title: "Chuẩn hóa vật liệu dùng chung và dữ liệu lọn"
status: done
priority: P1
dependencies: [2]
---

# Chuẩn hóa vật liệu dùng chung và dữ liệu lọn

## Hợp đồng đề xuất, chưa phải API hiện có

Dùng chung một bộ đọc, kiểm tra và chuẩn hóa cho forge/anime-design.py và characters/van-tuoc/build-model.py. Kiểm tra anime_input.py, anime_options.py, anime_assets.py, anime_run.py và three_glb.py trước khi chọn nơi lưu. Đề xuất recipe.hair_material → scene.extras.aster.hairMaterial → three/character.js → uniform riêng nhánh deckHair. Lưu tham số đã giải quyết cùng phiên bản để đổi preset sau này không làm lệch công thức cũ.

```json
{
  "version": 1, "preset": "anime-silk", "colorMode": "gradient",
  "rootColor": "#171827", "baseColor": "#292C43", "tipColor": "#237E89",
  "tipStart": 0.68, "strandDetail": 0.65, "specularStrength": 0.55,
  "specularWidth": 0.32, "rimStrength": 0.35, "occlusion": 0.6,
  "transmission": 0.12
}
```

Giá trị trên dùng thử cho Vân Tước. Preset chung mặc định giữ màu nguồn. Chỉ công thức nhân vật được chứa bảng màu riêng.

1. Hỗ trợ chế độ source giữ màu cards, dye theo hair_color hiện có và gradient có ba màu. Chặn yêu cầu màu mâu thuẫn rõ ràng. Chỉ áp dụng chuyển sắc một lần. Tránh làm ngọn mái ngắn chuyển ngọc như đuôi dài. Tách trọng số nhận màu theo nhóm trong tài sản riêng, mặc định an toàn cho tóc ngắn.
2. Công bố qua --catalog, thêm tùy chọn chọn preset và chỉnh từng trường qua --set theo quy ước hiện có. Hỗ trợ --from, --redo hair và khóa tóc. Thay vật liệu giữ nguyên lưới, màu nguồn và mặt. Đường dựng riêng dùng chung bộ đọc nhưng không ép dùng --from.
3. Kiểm tra số hữu hạn 0–1, màu hex 6 chữ số, enum, trường lạ, phiên bản, giá trị 0 và biên. Định nghĩa giới hạn nội bộ để độ rộng bằng 0 không gây chia 0. Báo lỗi có tên trường. GLB cũ thiếu trường dùng nhánh cũ. Phiên bản không hỗ trợ phải cảnh báo và dùng phương án an toàn khi xem.
4. Kiểm tra đường đi UV0 ngang/dọc lọn, UV phụ mã hóa hướng bát diện, màu đỉnh và skinning qua forge/glb.py, three_glb.py và loader. Không ghi đè hướng lọn. Phân biệt scalp với lọn bằng dữ liệu rõ ràng khi cần. Nếu thêm AO hoặc trọng số ngọn, chọn kênh còn trống đã xác minh, kiểm tra xuất và đọc lại, ghi chi phí. Không dùng alpha gây trong suốt ngoài ý muốn.
5. Đóng gói mọi bản đồ cần thiết trong GLB qua maps hiện có. Quy định sRGB cho màu, tuyến tính cho dữ liệu. Kiểm tra hướng V, mipmap và giải mã một lần. Không phụ thuộc mạng, đường dẫn riêng hay AI khi chơi.

## Điều kiện đạt

- [x] Test round-trip `recipe → GLB → viewer`, giá trị sai, thiếu trường, khóa và đổi preset (`forge/check-hairdeck.py` `9/9` pass, `three/tests/hair-material.test.mjs` trong `npm --prefix three test` `21/21` pass). Nạp hai nhân vật đồng thời không chia sẻ nhầm uniform.
- [x] Tái sử dụng cùng 92 lọn trên nhân vật khác bằng một lệnh (`--hairdeck ... --hair-material anime-silk`), không chạy inference, không yêu cầu đọc JSON lọn hay sửa GLSL.
- [x] GLB R3 cũ, Liên cũ và `anime-bob` vẫn xem bình thường (`hairMatVersion=0` nhánh cũ, phiên bản lạ cảnh báo và fallback an toàn).

## Kết quả Phase 3 (2026-12-29)

- **Mô-đun dùng chung:** [forge/hairdeck_material.py](../../forge/hairdeck_material.py) (`version=1`, 4 preset `anime-silk`, `anime-silk-lite`, `anime-matte`, `anime-gloss` mặc định `colorMode="source"`, bản đồ tuyến tính [models/hair-strand.png](../../models/hair-strand.png) `512×512` `185 KB`).
- **Kênh dữ liệu đỉnh xác minh:** `TEXCOORD_2` (`ao`, `signedTipMask`, `-1` cho `scalp`) và `TEXCOORD_3` (`cardPhase`, `thinMask`) qua [forge/glb.py](../../forge/glb.py) + [forge/hairdeck_mesh.py](../../forge/hairdeck_mesh.py) (`+376 KB`, giữ nguyên `POSITION`, `NORMAL`, `COLOR_0`, `TEXCOORD_0/1`, skinning).
- **Cổng CLI, Catalog & Loader:** `--catalog` công bố `hair_materials`, `--hair-material` và `--set hair_material.<field>=<val>` dùng chung qua `anime-design.py` và `build-model.py`, kiểm định container ở [three/container.js](../../three/container.js) và loader độc lập ở [three/character.js](../../three/character.js).
