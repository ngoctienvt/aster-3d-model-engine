# Bàn giao nấc 1.5 · Tạo nhân vật anime độc bản (Three.js + đối chứng Godot 4.8)

**Ngày 28/12/2026 · Trạng thái kỹ thuật: đã hoàn thiện, rà soát sâu và kiểm chứng lại. Duyệt mỹ thuật & nhận diện của người chấm: chờ duyệt riêng (`pending`).**

Báo cáo tổng kết nấc 1.5 theo [kế hoạch tạo nhân vật anime](../261228-1232-anime-character-generation/plan.md), thực thi toàn bộ lượt chạy mới trên mã nguồn hiện hành (bao gồm sau các cập nhật `three/motion/` và `three/accessory.js`) trên RTX 3060, Three.js r187 (Chrome headless offline), Python 3.13.9 và Godot 4.8.stable.official.

> [!NOTE]
> Toàn bộ kết quả phân biệt rạch ròi giữa **số đo tự động**, **quan sát trực quan trên ảnh của lượt vừa chạy**, và **phần chưa duyệt / chưa thử**. Chưa gọi đạt mức AAA vì chưa có duyệt mỹ thuật độc lập từ người phụ trách và chưa chốt phần cứng đích / ngân sách khung hình của game.

## 1. Phạm vi, đầu vào tái hiện và đóng băng phiên bản

- **Mục tiêu:** Từ một ảnh hoặc mô tả (không dùng preset, không lộ tên tệp), sinh 3 phương án nhân vật anime 3D đóng gói độc lập dạng GLB 2.0 (80 xương, 9 biểu cảm cơ bản, bản đồ `face_sdf`, `shadow`, `ramp`, `brocade`, 3 clip nền `Idle`/`Walk`/`Salute`), xem và kiểm tra ngay trên trình duyệt offline (`viewer.html`) và giữ đường đối chứng Godot 4.8 (`--target godot`).
- **Quyền sử dụng tài nguyên:** Repo `Three-js-Anime-Shader` cục bộ trong `.build/Three-js-Anime-Shader/` chỉ dùng làm mốc đo cục bộ (7 danh tính, 10 FBX/icon). Không tách hoặc đưa bất kỳ mesh, texture, rig, animation hay ảnh tham chiếu nào của repo vào đầu ra Aster (`results/`, `characters/`, `release/`). Ba ảnh ngoài repo là tranh gốc của Aster trong `art/ink/library/`.
- **Đóng băng bộ sinh & nhãn trước nghiệm thu:** [freeze.json](../../results/step15-benchmark/freeze.json) (lưu SHA-256 17 tệp sinh/nhận diện và toàn bộ `slots` + `image_labels`).
- **Số liệu đầy đủ:** [step15-metrics.json](../../results/step15-benchmark/step15-metrics.json) · [template-range-and-cues.json](../../results/step15-benchmark/template-range-and-cues.json) · [blind-answer-key.json](../../results/step15-benchmark/blind-answer-key.json).
- **Lệnh tái hiện chính:**

```powershell
$PY = "C:\Users\PC\AppData\Local\Programs\Python\Python313\python.exe"
# 1. Tạo từ mô tả (3 phương án + viewer.html)
& $PY forge/anime-design.py --name guide-short-v2 --text "Người dẫn đường tóc ngắn, áo khoác bất đối xứng, mắt xanh ngọc, tóc nâu, cao 164 cm" --seed 2026
& $PY forge/anime-design.py --name mage-plait --text "Pháp sư tóc tết bạc có dải vải dài, váy xòe, mắt xanh lam, cầm pháp trượng, cao 168 cm" --seed 2027
# 2. Tạo từ ảnh ẩn tên (vòng tự sửa tối đa 4 lượt -> 3 phương án)
& $PY forge/anime-design.py --name ref-portrait-v2 --image .build/step15-inputs/img00.png --seed 301
# 3. Khóa và chỉnh cục bộ một vùng (hoặc dùng ảnh bổ sung chỉ cho vùng --redo)
& $PY forge/anime-design.py --name rev-lock --from mage-plait --pick 2 --lock face,eyes,hair
& $PY forge/anime-design.py --name rev-coat --from rev-lock --pick 1 --redo top --set top.bias=-0.65 --set top.folds=7
& $PY forge/anime-design.py --name rev-unlock-hair --from rev-lock --pick 1 --unlock hair --redo hair --set hair=anime-bob
& $PY forge/anime-design.py --name rev-second-photo --from rev-lock --pick 1 --unlock hair --redo hair --image .build/step15-inputs/img03.png
# 4. Đối chứng Three.js & trình xem offline
& $PY forge/check-three.py controls --name study-controls
& $PY forge/check-three.py identity --name study-identity
& $PY forge/check-three.py seeds --name study-seeds
node three/check-viewer.mjs guide-short
# 5. Đối chứng Godot 4.8 (--target godot)
& $PY forge/anime-design.py --target godot --name godot-plait --text "Pháp sư tóc tết bạc có dải vải dài, váy xòe, mắt xanh lam, cầm pháp trượng, cao 168 cm" --seed 2027
```

## 2. So sánh danh mục và kết quả trước / sau

### 2.1. Danh mục trước và sau (`catalog-before.json` → hiện tại)

| Ô đồ | Mảnh bổ sung ở nấc 1.5 | Kiểu tạo hình | Đỉnh / tam giác (mẫu đo) | Kiểm tra hình học |
|---|---|---|---|---|
| `hair` | `anime-plait`, `anime-swept` (cùng 4 kiểu `anime-bob`, `anime-buns`, `anime-cascade`, `anime-mist` có tham số cắt) | Tự sinh theo đường dẫn + kiểm tra hình bóng (`forge/anime_atelier.py`, `forge/anime_hair.py`) | `anime-plait`: 18.839 / 32.896; `anime-swept`: 10.177–12.135 / 18.472–21.934 | UV hữu hạn, tổng trọng số = 1,0, bản đồ bóng mái 768 px, 0 lỗi `gltf-validator` |
| `top` | `anime-coat` | Tự sinh theo đường cắt chéo, độ rộng & số nếp | 9.956 / 17.156 (6 bề mặt) | Kiểm tra che ngực khi đứng & bước (`coverage`, `stride` 0 cảnh báo) |
| `skirt` | `anime-flare` | Tự sinh theo chiều dài, độ lệch & số múi | 9.228–10.716 / 15.754–18.114 (6 bề mặt) | Trọng số `hem_weights` liên tục, thử qua `Walk`/`Idle`/`Salute` |
| `jewels` | `anime-pin` | Tự sinh theo đường bao cánh hoa & độ dày | 2.152 / 3.244 (4 bề mặt) | Gắn xương `Head`, kiểm tra vị trí thái dương |
| `train` | `anime-streamers` | Tự sinh dải vải dài hai bên có sóng | 1.722 / 2.888 (2 bề mặt) | Gắn `Hips`/`TailL`/`TailR`, 0 lỗi chuyển động |
| `image_labels` | Godot thêm `head=[anime]`, `hair+=[anime-bob, anime-mist, anime-cascade]`, `jewels=[tide-veil]`; Three.js hỗ trợ đủ 10 ô nhãn | Phần tự sinh tách biệt khỏi mảnh dựng sẵn trong thư viện (`ink-*`, `tide-*`, `silk`, `cuirass`...) | — | `check-design.py` xác nhận mọi nhãn khớp `slots` và tệp `.glb` thực tế |

### 2.2. Trước / sau các lỗi trọng yếu (gồm cả 2 lỗi nhỏ sửa trong lượt rà soát)

| Hạng mục | Trước sửa | Sau sửa (lượt chạy 28/12/2026) | Bằng chứng |
|---|---|---|---|
| Nhận diện ảnh chân dung ẩn tên (Godot `flat`) | Rơi về `head=head`, `hair=bob`, tự thêm `weapon=saber`, `offhand=fan` ([anonymous.json](../../results/anime-generation-1301/before/anonymous.json)) | `head=anime`, `hair=anime-mist`, `jewels=tide-veil`, `weapon=""`, `offhand=""`, ghi rõ `unseen` và `proposed` | `logs/qa/anon-gd-00/report.json` |
| Che mắt ở góc hội thoại +35° (tóc + mũ) | `27,5%` tổng diện tích mắt, mắt gần `12,8%` ([eye-area.json](../../results/anime-generation-1301/before/eye-area.json)) | `ref-portrait`: mắt gần `+35° = 82,06%`, `−35° = 82,99%`, **đồng tử gần `100,0%`**. Trên `study-controls` (6 ca): mắt gần nhỏ nhất `76,32%`, đồng tử gần **`100,0%`** | [audit-controls-veil.png](../../results/step15-benchmark/audit-controls-veil.png) |
| Giữ nét đã khóa khi đổi đồ / chỉnh vùng | Chưa có khóa & kế thừa theo nội dung | 5/5 phép đối chiếu mặt băm SHA-256 (`af563ebb92d2f52a`) khớp tuyệt đối; `rev-lock` khớp nguyên tệp GLB (`b85b25ce905473d9`) với `mage-plait/v2`; `study-identity` giữ 1 mặt duy nhất qua 10 tổ hợp | [revision-and-lighting.png](../../results/step15-benchmark/revision-and-lighting.png) · [audit-identity-ensembles.png](../../results/step15-benchmark/audit-identity-ensembles.png) |
| Cảnh báo giả trâm cài khi đeo `tide-veil` (`forge/anime-design.py`) | `ref-portrait` báo `review_alerts=["Check hairpin at the temple..."]` dù đang đeo mũ `tide-veil` | Chỉ cảnh báo khi `outfit.jewels == 'anime-pin'`; `ref-portrait-v2` trả `review_alerts=[]` và giữ nguyên GLB SHA-256 (`7251fe863a671e40`) | `results/ref-portrait-v2/report.json` |
| Dấu gạch chéo rỗng trong `brief.md` mô tả (`forge/anime_options.py`) | `guide-short` in `"3. ... Phụ kiện  / "` khi không có phụ kiện | `guide-short-v2` in `"3. ... Phụ kiện / cầm tay: chưa chỉ định"` + thêm test hồi quy trong `check-design.py` (8/8) | [guide-short-v2/brief.md](briefs/guide-short-v2/brief.md) |

## 3. Tổng hợp các ca chạy nấc 1.5

### 3.1. Vòng tạo từ mô tả, ảnh ẩn tên và chỉnh cục bộ

| Ca chạy | Nguồn | Phương án | Thời gian (s) | Lượt tự sửa | NME (`try0 → chốt`) | Mắt gần (−35° / 0° / +35°) | Đồng tử gần min | Sai số sọ / sàn (mm) | Ghi chú kỹ thuật |
|---|---|---:|---:|---:|---|---|---:|---|---|
| `guide-short` / `-v2` | Mô tả mới | 3 | 9,89 / 10,11 | 0 | — | 89,3% / 100% / 92,1% | 100,0% | 0,053 / 1,251 | 0 cảnh báo |
| `mage-plait` | Mô tả mới | 3 | 9,98 | 0 | — | 95,2% / 100% / 88,6% | 100,0% | 0,054 / 1,281 | 0 cảnh báo |
| `ref-portrait` / `-v2` | Ảnh sẵn có (`img00`) | 3 | 29,07 / 23,35 | 2 | 0,0896 → 0,0237 | 83,0% / 100% / 82,1% | 100,0% | 0,053 / 1,259 | 0 cảnh báo sau sửa `v2` |
| `blind-face` | Ảnh cận mặt (`img01`) | 3 | 22,68 | 2 (giữ `try1`) | 0,0590 → 0,0331 | 100% / 100% / 100% | 100,0% | 0,053 / 1,259 | `fitted`, chạm biên `Jaw` |
| `blind-full` | Ảnh toàn thân (`img02`) | 3 | 29,32 | 4 (`try1` bị loại) | 0,1227 → 0,1205 | 100% / 100% / 100% | 100,0% | 0,041 / 1,312 | `outside basis`; **`try1` bị loại tự động** vì `Eyes=-1` làm mờ mắt (xem mục 4) |
| `blind-bust` | Ảnh bán thân (`img03`) | 3 | 29,18 | 4 (giữ `try3`) | 0,1229 → 0,0584 | 100% / 100% / 100% | 100,0% | 0,053 / 1,259 | `outside basis`, chạm biên `Brows, Taper` |
| `holdout-r1` | Thử mù Three.js (`anon-06`) | 3 | 29,97 | 4 | 0,0915 → 0,0513 | 87,5% / 100% / 78,4% | 100,0% | 0,053 / 1,259 | `fitted` |
| `holdout-r2` | Thử mù Three.js (`anon-07`) | 3 | 29,58 | 4 (giữ `try2`) | 0,0831 → 0,0437 | 81,7% / 99,2% / 73,4% | 100,0% | 0,053 / 1,259 | `fitted` |
| `holdout-r3` | Thử mù Three.js (`anon-08`) | 3 | 29,00 | 4 | 0,0953 → 0,0491 | 100% / 100% / 100% | 100,0% | 0,053 / 1,259 | `outside basis` (cằm nhọn `Taper=1`) |
| `rev-lock` | Khóa `face,eyes,hair` | 1 | 3,82 | 0 | — | 95,2% / 100% / 88,6% | 100,0% | 0,054 / 1,281 | Trùng SHA-256 GLB `mage-plait/v2` |
| `rev-coat` | Sửa `top.bias=-0.65, folds=7` | 1 | 3,89 | 0 | — | 95,2% / 100% / 88,6% | 100,0% | 0,054 / 1,281 | Trùng băm mặt `af563ebb92d2f52a` |
| `rev-unlock-hair` | Mở khóa & đổi `anime-bob` | 1 | 3,99 | 0 | — | 95,2% / 100% / 88,6% | 100,0% | 0,054 / 1,281 | Trùng băm mặt `af563ebb92d2f52a` |
| `rev-second-photo` | Ảnh phụ `img03` cho `hair` | 1 | 7,96 | 0 | — | 100% / 100% / 100% | 100,0% | 0,054 / 1,281 | Trùng băm mặt `af563ebb92d2f52a` |
| `godot-plait` | Đối chứng `--target godot` | 3 | 15,39 | 0 | — | 99,5% / 100% / 100% | 99,35% | 0,048 / 1,290 | `character.tscn` + 27 ảnh GPU |
| `godot-locked` | Khóa `face,hair` (Godot) | 1 | 4,99 | 0 | — | 99,5% / 100% / 100% | 99,35% | 0,048 / 1,290 | Qua `Design.frozen()` ở gói sạch |

> **Khác biệt phân tích mô tả giữa Three.js và Godot:** Cùng câu `"Pháp sư tóc tết bạc..."`, `godot/agent/describe.gd` (`godot-plait`) ánh xạ từ vai trò `"pháp sư"` sang áo `arcana` và màu tím `#603797`, trong khi `forge/anime_input.py` (`mage-plait`) giữ áo tự sinh `anime-coat` và màu xanh `#425589` vì chỉ đổi phom khi người dùng nêu tên món đồ.

### 3.2. Bộ đo phạm vi đầu mẫu trên 7 danh tính Three.js + 3 ảnh ngoài repo

**Điều kiện góc thiếu:** 7 icon trong `.build/Three-js-Anime-Shader/assets/icons/` (192–196 px) chỉ cung cấp **một góc chân dung nghiêng** cho mỗi danh tính — **thiếu góc chính diện 0°, ±35° và góc nghiêng ngang** (riêng `cal-shorekeeper-ref` 882×496 gần chính diện +4,1°). Mọi tệp đều đổi sang tên ẩn danh `anon-01.png..anon-11.png` trước khi đo.

| Mã đo | Nhóm | Góc ước lượng (`yaw/pitch/roll`) | Hai mắt rõ | Kết luận khớp | NME | Tham số chạm biên | Tóc / phụ kiện suy ra |
|---|---|---|---|---|---:|---|---|
| `cal-augusta` | Hiệu chỉnh | −7,3° / −13,0° / +13,1° | Không (`[F, T]`) | `missing view` | `None` | — | `anime-cascade` / — |
| `cal-shorekeeper-icon` | Đối chứng (192 px) | −20,7° / +1,6° / −21,6° | Có | `outside basis` | 0,0481 | `Spacing, Bridge, Chin` | `anime-cascade` / `anime-pin` |
| `cal-shorekeeper-ref` | Đối chứng (882×496) | +4,1° / −4,1° / −2,1° | Có | `fitted` | 0,0312 | `Spacing, Jaw` | `anime-mist` / `tide-veil` |
| `cal-anna` | Hiệu chỉnh | −14,3° / −7,4° / +8,8° | Có | `fitted` | 0,0429 | `EyeTilt, Spacing, Sockets` | `anime-cascade` / `anime-pin` |
| `cal-denia` | Hiệu chỉnh | −8,2° / −9,6° / +16,9° | Có | `fitted` | 0,0405 | `Almond, Spacing, Sockets, Jaw, Taper` | `anime-bob` / — |
| `hold-galbrena` | Thử mù (`r1`) | −24,1° / +7,1° / −3,6° | Có | `fitted` | 0,0386 | `Spacing, Bridge, Chin` | `anime-cascade` / — |
| `hold-iuno` | Thử mù (`r2`) | −14,5° / −2,6° / +14,2° | Có | `fitted` | 0,0382 | `Spacing, Sockets, Bridge` | `anime-cascade` / — |
| `hold-aemeath` | Thử mù (`r3`) | −9,3° / −1,2° / −1,0° | Có | `outside basis` | 0,0520 | `Eyes, Almond, Spacing, Taper` | `anime-swept` / `anime-pin` |
| `ext-face` | Ngoài repo (cận mặt) | −0,5° / −4,8° / −0,9° | Có | `fitted` | 0,0309 | `Jaw` | `anime-swept` / — |
| `ext-full` | Ngoài repo (toàn thân) | +0,9° / +5,2° / +0,3° | Có | `outside basis` | 0,0487 | `Eyes, Almond, Sockets, Mouth, Chin, Taper` | `anime-swept` / `ink-orn-quan-vang`, râu, `ink-robe` |
| `ext-bust` | Ngoài repo (bán thân) | +29,1° / −5,0° / −12,1° | Có | `outside basis` | 0,0716 | `Brows, Taper` | `anime-swept` / `ink-orn-tram-xuong` |

### 3.3. Thống kê `--image` không gợi ý theo từng nhóm tiêu chí

| Nhóm tiêu chí | Đường Python 28-điểm (`anime-design.py`) | Đường Godot nhẹ tại máy (`recognise.gd` + `anime-cues.gd`) | Ghi chú tách lỗi nhận diện vs thiếu bộ sinh |
|---|---|---|---|
| Chọn đúng `head=anime` | **11/11** (chân dung/bán thân 10/10, toàn thân 1/1) | **2/4** (chân dung thẳng `anon-gd-00, 01` đạt; rơi về `head`/`mei` ở toàn thân `anon-gd-02` và bán thân nghiêng `anon-gd-03`) | Đường Godot cố ý chỉ dùng heuristic màu da/mắt nhẹ; ảnh khó cần đường offline |
| Không tự thêm vũ khí ngoài khung | **11/11** (0 lỗi tự thêm kiếm/quạt) | **4/4** (0 lỗi tự thêm vũ khí; đã hết lỗi cũ thêm `saber`+`fan`) | — |
| Tông tóc & màu mắt nhìn thấy | **10/11** sát tông (trừ `cal-augusta` bị mái che 1 mắt → `far eye` ghi chưa chắc) | **2/2** trên 2 ca nhận đúng anime (`#a0d6f9/#6c66a2`, `#553a36/#76402f`) | — |
| Kiểu tóc / phụ kiện đầu nhìn thấy | **8/11** khớp nhóm gần nhất (`ref-portrait` nhận đúng `anime-mist + tide-veil`; `ext-full` nhận `anime-swept + ink-orn-quan-vang + râu`; `ext-bust` nhận `anime-swept + ink-orn-tram-xuong`). 3 ca icon 192 px (`shorekeeper-icon`, `anna`, `aemeath`) thiếu phom mũ/tóc đặc thù trong kho | **2/2** ở ca chân dung (`anon-gd-00`: `anime-mist + tide-veil`; `anon-gd-01`: `anime-bob`) | Phân tách rõ: `anna` (mũ vành), `aemeath` (phụ kiện tai/tóc đặc thù) là **chưa có bộ sinh**, không phải rơi nhãn |
| Phom trang phục toàn thân (`ext-full`) | **1/1** nhận đúng `ink-robe + ink-sleeves + ink-gown + ink-sash + ink-boots` tông xanh rêu `#4d594f` | **0/1** rơi về `tunic` | Đối chiếu góc sau (tấm giữa của `lieu-truong-phong.png`): giữ đúng mảng xanh rêu + viền vàng sau lưng; thiếu họa tiết trúc vẽ tay trên vạt (chưa có bộ sinh họa tiết tự do) |
| Trung thực với vùng khuất | **11/11** liệt kê `back, depth, resting expression, height` + `hands, boots, skirt, outfit` cho chân dung | **2/2** ca chân dung ghi `unseen=[hands, lower_body, back]` và `proposed=[top, arms, skirt, boots]` | Không gán chắc chắn cho phần ngoài khung |

### 3.4. Đối chứng ổn định, giữ danh tính (đối chiếu cấu trúc Denia) và trình xem Three.js

- **Quan sát 4 biến thể Denia trong mốc Three.js** (`.build/Three-js-Anime-Shader/src/config/chars.js`: `Denia`, `Denia_2`, `Denia_3`, `Denia_4` — tính 1 danh tính): cả 4 giữ chung phần danh tính `Face`, `Eye`, `Hair`, `Bangs` và chỉ thay lớp trang phục `Up`, `Down`, `Cloth`, `Bengdai`, `Fx` + tư thế mở đầu.
- **Đối chứng trên Aster (`study-identity` — 10 ca trên 1 khuôn mặt khóa):** 3 kiểu tóc × 2 bộ đồ (`v1..v6`) + 4 tổ hợp đồ khác biệt hẳn nhau (`v7..v10`: áo khoác bất đối xứng, giáp tấm `cuirass/aegis`, lễ phục `tide-silk`, áo cổ ren `jabot/lotus`). Kết quả: **1 khuôn mặt duy nhất** (băm lưới + morph trùng tuyệt đối), `0,000 mm` sai lệch đỉnh mặt và `0 px` sai lệch ảnh sau khi chạy biểu cảm trả về trung tính, 4 bóng dáng trang phục phân biệt rõ ở [audit-identity-ensembles.png](../../results/step15-benchmark/audit-identity-ensembles.png).

| Bộ thử `forge/check-three.py` | Số ca | Khuôn mặt phân biệt | Sai số sọ max (mm) | Chạm sàn max (mm) | Trả trung tính (mm / px) | Mắt gần / đồng tử gần min | Cảnh báo |
|---|---:|---:|---:|---:|---|---:|---:|
| `study-controls` (Shorekeeper, Yên, Mai × bob & mist+veil) | 6 | 3 | 0,0555 | 1,279 | 0,000 / 0 px | 76,32% / 100,0% | 0 |
| `study-identity` (1 mặt khóa × 3 tóc × 2 đồ + 4 tổ hợp) | 10 | 1 | 0,0528 | 1,333 | 0,000 / 0 px | 86,43% / 100,0% | 0 |
| `study-seeds` (20 seed 100..119 + 8 ca biên Height/Frame/Jaw/Spacing) | 28 | 24 | 0,0720 | 1,716 | 0,000 / 0 px | 82,53% / 100,0% | 0 |

- **Trình xem `viewer.html` (`three/check-viewer.mjs`):** Đạt 5/5 thiết kế (`guide-short`, `mage-plait`, `ref-portrait`, `blind-full`, `rev-lock`) trên 5 khung hình (`1440×900`, `900×720`, `375×812`, `320×640`, `844×390`), 0 lỗi console/page, 0 yêu cầu mạng, nút không tràn/cắt, tải GLB khớp SHA-256 và nạp lại GLB thành công ([viewer-1440.png](../../results/guide-short/viewer-1440.png) · [viewer-375.png](../../results/guide-short/viewer-375.png)).

## 4. Quan sát trực quan và bộ duyệt mù cho người chấm

Toàn bộ ảnh đối chiếu của lượt chạy 28/12/2026:
- [authoring-overview.png](../../results/step15-benchmark/authoring-overview.png): 6 ca (`guide-short`, `mage-plait`, `ref-portrait`, `blind-face`, `blind-full`, `blind-bust`) ở 5 góc (`front`, `0°`, `+35°`, `rear`, `158 px`).
- [finish-vs-shorekeeper.png](../../results/step15-benchmark/finish-vs-shorekeeper.png): đối chiếu cận mặt và toàn thân cùng tỉ lệ khung 1:1 giữa mốc Shorekeeper (Godot), Three.js và `godot-plait`.
- [revision-and-lighting.png](../../results/step15-benchmark/revision-and-lighting.png): chuỗi khóa/sửa từng vùng + 3 hướng đèn (`key`, `side`, `rim`) + biểu cảm (`blink`, `smile`).
- [audit-controls-veil.png](../../results/step15-benchmark/audit-controls-veil.png): 3 mẫu đối chứng Shorekeeper/Yên/Mai với `anime-mist + tide-veil` ở `0°`, `−35°`, `+35°`, `+60°`, `blink`, `smile`.
- [audit-identity-ensembles.png](../../results/step15-benchmark/audit-identity-ensembles.png): 4 tổ hợp đồ độc lập trên cùng 1 gương mặt khóa.
- [audit-seed-extremes.png](../../results/step15-benchmark/audit-seed-extremes.png): 8 ca biên (`Height 60/225`, `Frame ±1`, `Jaw ±1`, `Spacing ±1`) — không vỡ lưới, không hở mí, không xuyên vải.
- [audit-holdouts-and-try1.png](../../results/step15-benchmark/audit-holdouts-and-try1.png): 3 mẫu thử mù `holdout-r1..r3` và bằng chứng cơ chế tự loại `blind-full/try1`.
- [blind-review-sheet.png](../../results/step15-benchmark/blind-review-sheet.png): bảng thử mù xáo trộn (đáp án tách riêng ở [blind-answer-key.json](../../results/step15-benchmark/blind-answer-key.json)).

**Phiếu quan sát điểm còn lệch (ghi đúng nơi, cần gì, đang thấy gì, sửa ở đâu):**
1. **Ở đâu:** `blind-full` (`face0`, `try1` trong [audit-holdouts-and-try1.png](../../results/step15-benchmark/audit-holdouts-and-try1.png)). **Cần:** khuôn mặt nam trung niên góc cạnh, mắt hẹp tự nhiên. **Đang thấy:** khi ép `Eyes=-1,0, Almond=0,0, Sockets=1,0, Taper=1,0` ở `try1`, mắt bị bóp thành khe đen khiến bộ đo tự loại (`loss=10,0`, `uncertain rendered eye positions`) và quay về mặt trung tính `try0` (nên mặt chốt vẫn tròn trẻ hơn tranh gốc). **Sửa ở đâu:** tách riêng đầu mẫu nam góc cạnh trong `forge/anime.py` khi cần hỗ trợ nhóm nhân vật này, không ép morph vượt vùng an toàn.
2. **Ở đâu:** `blind-bust` (`face0`) và `holdout-r3` (`face0`). **Cần:** gò má sắc, môi sẫm và trâm cài xương lộ rõ trong khung cận mặt (`blind-bust`); cằm mềm hơn ở `holdout-r3`. **Đang thấy:** `ink-orn-tram-xuong` ngồi sát mép trên búi bị cắt nhẹ ở khung cận mặt 0°; `holdout-r3` chạm biên `Taper=1,0` khiến cằm rất nhọn. **Sửa ở đâu:** chỉnh chiều cao búi trong `forge/anime_hair.py` (`gathered`) và giới hạn biên `Taper` hoặc bổ sung đầu mẫu phụ.
3. **Ở đâu:** `study-identity` — `ensemble 2 face` (`cuirass`, [audit-identity-ensembles.png](../../results/step15-benchmark/audit-identity-ensembles.png)). **Cần:** cổ áo giáp khít cổ/vai. **Đang thấy:** có một vệt hở da nhỏ sát viền trên tấm giáp ngực khi nhìn cận mặt. **Sửa ở đâu:** nâng nhẹ viền cổ trong `forge/armour.py` (`cuirass`) ở lượt chỉnh áo giáp.
4. **Ở đâu:** `finish-vs-shorekeeper.png` (vải `anime-coat` và ủng `riders`). **Cần:** tách rõ độ phản sáng giữa vải lì, da thuộc và kim loại. **Đang thấy:** chỉ vàng và gấm đã tách được, nhưng độ bóng giữa thân áo và ủng vẫn gần nhau (thuộc phạm vi **nấc 3**).

## 5. Rà soát mã, hồi quy và kiểm tra gói sạch

- **Rà soát mã:** Đã kiểm tra toàn bộ `forge/anime*.py`, `forge/three_*.py`, `three/*.js`, `three/*.mjs`, `godot/character/design.gd`, `godot/tools/design-review.gd`. Xác nhận chặn đường dẫn ngoài repo/symlink, kiểm băm toàn vẹn tài sản cá nhân (`STAGE/<rev>`), `checkContainer` chặn `uri`/`extensions`/prototype pollution trước `GLTFLoader`, và `gltf-validator` báo 0 lỗi / 0 cảnh báo trên mọi GLB. Đã khôi phục `results/aster-anime/{expressions,lighting}.png` bị ghi đè ngoài ý muốn khi chạy test GPU Godot.
- **Kiểm thử Python (`logs/step15/`):** `check-design.py` **8/8 OK**, `check-anime.py` (`closed=3 identities=256 margin_tests=12 extended=144`), `verify.py` (`Walk worst_gap_mm=1.33`), `check-retarget.py .build/ual.glb` (`RETARGET_TEST passed`).
- **Kiểm thử Node (`logs/step15/`):** `character.test.mjs` + `motion.test.mjs` **19/19 pass**, `verify-accessories.js` (rc=0), `check-viewer.mjs` **5/5 VIEWER_OK**.
- **Kiểm thử Godot 4.8 (`logs/step15/`):** `humanoid-test` (`175/175`), `limb-test` (`84 clip / 8.986 phép đo, failed=0`), `motion-test`, `contact-test`, `qa-test` (`51/51`), `wardrobe-test` (`5.015/5.015`), `fit-test`, `dynamics-test` (`8.838/8.838`), `image-test` (`40/40`), `anime-test` GPU (`118/118`), `anime-light-test` GPU (`45/45`).
- **Mở gói sạch Godot 4.8 (`logs/step15/clean-kit.log`):** Dựng dự án Godot 4.8 trống chỉ gồm `res://character/` + `godot-plait/v1` + `godot-locked/v1` và đúng các tệp `.res` cá nhân được tham chiếu → **`KIT_TEST scenes=2 failed=false`**.
- **Lưu ý về gói phát hành cũ:** 11 mẫu sẵn có trong `results/{soi-tuyet..anime-yen}` và `release/Aster-Godot-4.8.zip` vẫn ở bản xuất 44 xương trước khi nâng rig 80 xương (`forge/make-kit.py` chặn xuất lại khi chưa làm mới 11 mẫu này). Giữ nguyên không ghi đè; khi phát hành bản Godot mới cần xuất lại 11 mẫu lên 80 xương trước khi chạy `make-kit.py`.

## 6. Phần chưa duyệt / chưa thử và cách hoàn tác

- **Chưa duyệt:** Người chấm cần mở [blind-review-sheet.png](../../results/step15-benchmark/blind-review-sheet.png), [finish-vs-shorekeeper.png](../../results/step15-benchmark/finish-vs-shorekeeper.png) và `results/<id>/viewer.html` để ghi quyết định `identity_review` và `finish_review`.
- **Chưa thử:** Hiệu năng trên thiết bị di động / máy đích với cảnh gameplay nhiều nhân vật + bóng đổ; nhập FBX/BVH ngoài; va chạm spring bone và chuyển sang nấc 2 (Godot) / nấc 3 (vật liệu & LOD).
- **Hoàn tác:** Chỉ có 2 sửa nhỏ an toàn trong mã (`forge/anime-design.py` 1 dòng lọc cảnh báo `anime-pin`, `forge/anime_options.py` 2 dòng định dạng `brief.md` + 1 test trong `forge/check-design.py`); có thể `git checkout -- forge/anime-design.py forge/anime_options.py forge/check-design.py` để quay lại ngay. Mọi đầu ra thử nghiệm nằm gọn trong thư mục riêng dưới `characters/`, `results/`, `logs/designs/`, `logs/step15/`, `plans/reports/briefs/`.
