# Phiếu bàn giao cải tiến: Hệ thống tự động hóa tóc anime Aster Three.js (Phase 1–9)

- **Trạng thái kỹ thuật:** Đã sửa và kiểm tra lại (`50/50` test tự động PASS; `van-tuoc-engine-v1` đạt mọi cổng kỹ thuật & khớp tái dựng từng byte; **ca kín `twintails` lượt tự động đầu ghi nhận lỗi che mắt từ seed đơn và giữ nguyên báo cáo gốc để theo dõi vòng tiếp theo**).
- **Trạng thái duyệt mỹ thuật:** Chờ người dùng duyệt (`art_approval: pending`).
- **Ngày bàn giao:** 2026-12-29
- **Kế hoạch nguồn:** [plan.md](../261229-0405-threejs-hair-engine/plan.md) · **Manifest đóng băng:** [manifest.json](../261229-0405-threejs-hair-engine/artifacts/manifest.json) · **Kiểm kê Shorekeeper:** [phase-01-inventory.md](../261229-0405-threejs-hair-engine/artifacts/phase-01-inventory.md)

---

## 1. Mục tiêu, điều kiện chơi và môi trường đo

- **Mục tiêu (~80% năng lực dùng chung engine, ~20% hoàn thiện Vân Tước bằng công cụ chung):** Chuẩn hóa dòng xử lý tóc HairDeck cho Three.js từ nhận diện vùng/cụm bất biến thứ tự → sinh chân tóc bám sọ & chỉnh mềm theo cụm lọn → tự khớp theo ảnh có ngân sách vòng & khóa cache → thư viện kiểu tóc `hair_style` v1 (`--hair-style`, 0 lần gọi AI khi dùng lại) → tinh chỉnh shader đối chiếu thực nghiệm Shorekeeper → mở rộng `Springs` va chạm vai/lưng & kiểm giao tam giác 3D Möller → LOD 3 cấp không tăng dung lượng GLB.
- **Điều kiện xem & kiểm chứng:** Viewport cận cảnh `768×768` (`0°, ±35°, ±90°, 180°`), cỡ chơi toàn thân `158 px`, 144 khung chuyển động bake (`Idle`, `Salute`, `Walk`), quay đầu `±45°`, và runtime `Animator` + `Springs` ở `30/60/120 fps`.
- **Thiết bị đo:** Windows 11, Python 3.13 (NumPy/SciPy/Numba), Node.js v24, Three.js r187, Chromium WebGL2 trên `NVIDIA GeForce RTX 3060 (ANGLE D3D11 vs_5_0 ps_5_0)`.

---

## 2. Tham chiếu đã xem, kiểm kê & thực nghiệm trực tiếp Shorekeeper

- **Nguồn học tập cục bộ:** `.build/Three-js-Anime-Shader/` (commit `9fbe00ebf16449e38cf55a1db37dca3fb1b2c879`). Mã nguồn Three.js/GLSL tách bạch hoàn toàn với tài sản nhân vật Wuthering Waves bên thứ ba (Kuro Games). **Không đưa mesh, texture hay dữ liệu Shorekeeper vào thư viện, GLB hay viewer phát hành.**
- **Số liệu lưới đo trực tiếp từ `Shorekeeper.fbx` (`R2T1ShouanrenMd10011_LOD1`, đã tách 6 nhóm thân/khăn/mắt = `28,996` tam giác):**
  - `Bangs`: `2,639` tam giác (`7,917` đỉnh góc, 24 xương, `USE_TANGENT_BASIS`, `hasRamp=true`, `hasBands=false`).
  - `Hair`: `3,364` tam giác (`10,092` đỉnh góc, 16 xương, `hasRamp=false`, `hasBands=false`).
  - **Tổng riêng tóc:** `6,003` tam giác, `0` normal hỏng, 55 xương tóc trong rig 365 xương.
- **Thực nghiệm trực tiếp trong bản xem cục bộ (không sửa file nguồn, [sk-ablation-sheet.png](../261229-0405-threejs-hair-engine/artifacts/phase-06-shorekeeper/sk-ablation-sheet.png)):**
  - Xác nhận runtime `Shorekeeper` dùng nhánh `!hasBands` (`hm.r * smoothstep(0.5, 1, NdotV)` pha mềm `mix(baseColor, baseColor*2+0.05, highlight*0.5)`), `HM.g` dịch biên bóng trên `Bangs`, `rimBrightness` tạo viền chiều sâu và `outlineMesh` tách nét mảnh. Phần đỉnh/đường ngôi bị khăn trùm (`Up`/`Up02`) che trong bộ ảnh `results/shorekeeper-review/threejs/` nên ghi `N/A` ở hạng mục ngôi/đỉnh.

### Bảng đối chiếu Shorekeeper / R4 / Bản mới (cùng khung đầu & đèn tương đương)

| Hạng mục | Shorekeeper (Three.js ref) | Vân Tước R4 (`hair-engine-base-vt`) | Bản mới (`van-tuoc-engine-v1` + shader mới) | Ghi chú / Bằng chứng |
|---|---|---|---|---|
| Đường ngôi & chân tóc | `N/A` (khăn trùm che đỉnh) | Lộ dải scalp ngang phẳng dưới ngôi | Vòm chân tóc tự nhiên theo `parting`, mất hẳn gờ ngang | [phase-03-before-after.png](../261229-0405-threejs-hair-engine/artifacts/phase-03-before-after.png) |
| Vệt xước mái (tóc tối) | Mịn, dải sáng liền khối | Có vệt xước dọc (`hf_streak=3.986`) | Giảm xước rõ rệt (`hf_streak=3.420`, `-14.2%`), dải lụa liền | [phase-06-4way-and-silver.png](../261229-0405-threejs-hair-engine/artifacts/phase-06-compare/phase-06-4way-and-silver.png) |
| Tóc sáng / bạc (chống cháy) | Xanh băng sáng không cháy bệt | `r4-ctrl-silver`: `hf=7.512`, `clipped=21.70%`, `p99=246.5` | `hf=6.860` (`-8.7%`), `clipped=17.31%` (`-4.4%`), `p99=233.2` | Cùng ảnh trên (Panel E → F) |
| Phân lớp & bóng giữa lớp | Rõ nhờ vẽ texture + `HM.g` | Rõ nhờ KD-tree AO (`TEXCOORD_2.x`) | Giữ nguyên chiều sâu lớp tối và sáng | [hair-detail-sheet.png](../../results/van-tuoc-engine-v1/v1/hair-detail-sheet.png) |
| Độ mảnh ngọn & 158 px | Mảnh nhọn (`6,003` tris) | Rõ dáng đuôi ngựa (`46,528` tris) | Rõ dáng ở `158 px`; LOD2 giảm còn `15,912` tris (`p95 ≤ 1.0 px`) | [lod-158px-compare.png](../261229-0405-threejs-hair-engine/artifacts/phase-08-lod/lod-158px-compare.png) |

---

## 3. Sửa đổi dùng chung trong Engine (mọi nhân vật hưởng lợi)

1. **Nhận diện vùng & cụm lọn bất biến thứ tự (`forge/hairdeck_groups.py`):** Chuẩn hóa điểm theo mốc đầu Aster (`to_head_cm`/`from_head_cm`), cấp ID ổn định theo nội dung hình học (`stable_card_ids`), nhận diện `fringe`, `sidelock_left/right`, `crown`, `nape`, `back_loose`, `bun`, `tail_center/left/right`, `unknown`, phát hiện ngôi (`parting_x_cm`) & điểm buộc (`tie_points`, không sinh đuôi giả cho bob/tóc thả), dựng cây cụm `leader -> follower/flyaway` không chu trình, kiểm hash nguồn, khóa vùng và biến đổi tuyệt đối không cộng dồn. Đã nối opt-in vào `anime-design.py`, `anime_assets.py`, `anime_options.py` và `characters/van-tuoc/build-model.py`.
2. **Sinh chân tóc bám sọ, chỉnh mềm theo cụm & vá lỗi lật pháp tuyến (`forge/hairdeck_shape.py`, `forge/hairdeck_mesh.py`, `forge/anime_maps.py`):** Đường chân tóc mượt theo `SK(y)` có bảo vệ vùng mắt/tai, tách bóng mái không chiếu gờ scalp, kéo gốc lọn bám ngôi, nội suy chuyển vị từ lọn dẫn sang lọn phụ có seed, làm mượt cung giữ gốc/ngọn/điểm buộc, và **cơ chế tự bảo vệ pháp tuyến trên ngọn mảnh dẹt** (sửa triệt để `5 -> 0` tam giác lật mặt trên `long-loose` trong khi giữ nguyên từng byte bản R4 cũ).
3. **Tự khớp theo ảnh có khóa cache & ngân sách (`forge/hairdeck_fit.py`, `forge/hairdeck_eval.py`):** Gỡ mặc định cứng Vân Tước/R3 khỏi hàm đánh giá chung, khóa cache theo `(version, image_sha256, camera, mask)`, bổ sung khoảng cách biên hai chiều chuẩn hóa bề rộng đầu (`chamfer_head_w`, `hd95_head_w`), loại cứng bản che mắt/lỗi lưới dù IoU cao, tìm kiếm tối đa 4 vòng × 3 biến thể (dừng sớm 2 vòng không tiến bộ, **0 lần gọi AI** trong vòng chỉnh).
4. **Thư viện kiểu tóc & CLI ít thao tác (`forge/hairdeck_library.py`, `models/hair-library/`, `forge/hairdeck_author.py`, `forge/three_session.py`, `forge/three_glb.py`):** Đăng ký 3 template nguyên bản thuộc dự án (`high-ponytail`, `short-bob`, `long-loose`, kiểm hash và đường dẫn an toàn, loại trừ hoàn toàn Shorekeeper và ca kín `twintails`). Hỗ trợ `--hair-style <id>`, `--hair-back <id>` (ghép mái + đuôi có kiểm tra khoảng trống sọ & hòa màu), `--set hair_style.*`, `--set hair_region.*`, công bố đơn vị/giới hạn qua `--catalog`, lưu bản đã giải quyết vào `recipe.json`.
5. **Tinh chỉnh shader `cardColorV1()` (`three/anime-shader.js`, thêm `hmDebug=4` flat unlit):** Lọc tần số cao theo `fwidth(st.x)`, giảm lệch pháp tuyến vi sợi (`0.26 -> 0.115`) và dịch tiếp tuyến (`0.16 -> 0.075`) trên nhánh bóng gương, bổ sung nén highlight thích nghi theo độ sáng (`brightDamp` + shoulder mềm) giảm vệt xước ở tóc tối và chống cháy trên tóc bạc mà giữ nguyên tương thích ngược R3 (`hairMatVersion=0`) và `anime-bob`.
6. **Va chạm runtime & kiểm giao tam giác 3D thực (`three/motion/springs.js`, `three/motion/animator.js`, `three/character.js`, `forge/check_hair_collision.py`):** Mở rộng `Springs` thêm profile (`short-hair|medium-hair|long-hair|none` đọc từ `extras.aster.hairPhysics`), bổ sung capsule hai vai (`ClavicleL/R–ArmL/R`) và cánh tay trên, lấy mẫu 3 điểm dọc rod + giảm vận tốc hướng vào chống nảy, giữ bước `1/60s` và `reset()` khi teleport. Bổ sung `forge/check_hair_collision.py` (BVH + Möller 3D tri-tri) chứng minh `7.19 mm` của R4 ở `±45°` là sai số ước lượng đỉnh gần nhất và lưới thực có **`0` giao tam giác thân/mặt** trên cả 144 khung lẫn `±45°`.
7. **LOD 3 cấp chỉ mục không tăng GLB (`three/hair-lod.js`, `three/character.js`, `three/bench-hair-lod.mjs`):** Opt-in (`hero.setHairLod('auto' | 0 | 1 | 2 | 'off')`), trễ hai ngưỡng chiều cao màn hình (`340/380 px` và `185/220 px`), chia sẻ cùng vertex buffer, skeleton và `Springs`.

---

## 4. Kết quả 4 kiểu độc lập (Lượt đầu · Tự chỉnh · Sau sửa tay)

Mỗi mục chấm sơ bộ kỹ thuật `0` (sai rõ / lỗi cổng), `1` (cần chỉnh), `2` (đạt ở cận và góc chơi) trên 5 mục: **(1) Nhận diện, (2) Chân tóc/mái, (3) Phân lớp/ngọn, (4) Chất liệu, (5) Chuyển động/va chạm**. *Quyết định duyệt mỹ thuật cuối cùng thuộc người dùng.*

| Kiểu độc lập | Phân tách | Lượt đầu (Thô / Cũ) | Sau tự chỉnh (Tự động, 0 AI thêm) | Sau sửa tay (Kê khai rõ) | Kỹ thuật (Mắt / Lưới / Giao 3D) |
|---|---|---|---|---|---|
| **1. Vân Tước** (búi cao, mái lệch) | Dev | `van-tuoc-hair-base` (85 lọn raw; IoU 0.591, có gãy mái/scalp) · ~`6/10` | `hair-engine-base-vt` (R4 + shader mới; 92 lọn, IoU sạch `0.7113`) · ~`8/10` | **`van-tuoc-engine-v1`** (R4 + chỉ dùng `hair-controls-v1.json` chung, **0 script sửa lọn mới**; IoU sạch `0.6961`, mất gờ scalp ngang) · **~`9/10`** | Mắt `100/100/100%`, `0` flipped, `0/144` ray-hit, **`0/144` Möller tri-tri** + `0` ở `±45°` |
| **2. Bob ngắn** (`short-bob`) | Dev | `hair-engine-base-bob2` (65 lọn, IoU `0.7163`, `0` đuôi giả, `91.5s`) · ~`8/10` | **`hair-engine-p5-bob`** (1 lệnh `--hair-style short-bob`, `15.8s`, 0 AI) · **~`8/10`** | **`hair-engine-p5-edit`** (1 lệnh chỉnh `sidelock_left`, `parting=-0.2`, màu `#3c4b78`, `7.0s`, 0 AI) · **~`9/10`** | Mắt `100/100/100%`, `0` flipped, `0` ties, **`0` Möller tri-tri** |
| **3. Dài thả** (`long-loose`) | Transfer | `hair-engine-base-long` (91 lọn, IoU `0.6368`, **`5` tam giác lật**, `86.3s`) · ~`6/10` | **`hair-engine-p9-long`** (tự khớp Phase 4 giảm Chamfer `-14.8%`, `0` tam giác lật, mắt tăng `94.7/100/97.3%`, `0` AI thêm) · **~`8/10`** | Chưa cần sửa tay thêm (`N/A`) | Mắt `94.7/100/97.3%`, **`0` flipped** (từ `5`), `0` ties, **`0` Möller tri-tri** |
| **4. Hai đuôi** (`twintails`, **CA KÍN**) | **Holdout** | `hair-engine-holdout-old` (49 lọn, `80.5s`, IoU `0.5656`, **che mắt nặng `0/56.5/36.8%`**, 3 cảnh báo mắt) · **Trượt (`5/10`, mục mái/mắt = `0`)** | `hair-engine-holdout-new` (tự động từ 1 seed giữ nguyên lỗi che mắt từ seed gốc; `tail_right` nhận 1/2 điểm buộc, búi trên vào `crown`; `0` giao 3D) · **Trượt cổng tự động (`6/10`, mục mắt = `0`)** | **`hair-engine-holdout-manual`** (1 lệnh chỉnh tay `clearance=2.4`, `fringe.lift=1.8`, `width=0.78`, `7.9s`, 0 AI → mắt `100/100/100%`, `0` cảnh báo) · **~`8/10`** | Lượt tự động **giữ trạng thái mở** (lỗi seed đơn + phát hiện 2 búi vòng). Sau 1 lệnh chỉnh tay: mắt `100/100/100%`, `0` flipped, **`0` Möller tri-tri** |

---

## 5. Bằng chứng kiểm thử & Hiệu năng LOD (Phase 8, RTX 3060 WebGL2)

### 5.1 Toàn bộ cổng kiểm thử đã chạy
- `py -B forge/check-hairdeck.py`: **14/14 PASS**
- `py -B forge/check-design.py`: **8/8 PASS**
- `py -B forge/check-portrait.py`: **5/5 PASS**
- `npm --prefix three test`: **23/23 PASS** (gồm legacy R3 `hairMatVersion=0`, cô lập uniform, `Springs` 30/60/120 fps + va chạm `Clavicle`/lưng + teleport, và `hairLod` hysteresis + 10× reload)
- `van-tuoc-engine-v1`: `THREE_REVIEW_OK` (`0` lỗi/cảnh báo glTF), `THREE_PREVIEW_OK`, `VIEWER_OK` (5 viewports, offline, tải về khớp SHA-256 & nạp lại), `REPRO_MATCH=True` (`van-tuoc-engine-repro` khớp từng byte SHA-256 `8cb49c69fcf53ddb8666817a8f8b1b30a9769a2b0b69785344225643f582a575`, không dùng `.build` hay AI).

### 5.2 Bảng chi phí LOD WebGL2 (60 warmup, 3 lượt xen kẽ × 180 khung = 540 mẫu/cấu hình, `0` mẫu disjoint)

| Cấu hình | Draw calls | Tam giác tóc | Tổng tam giác vẽ | CPU med / p95 (ms) | GPU med / p95 (ms) | Sai lệch biên 158 px (`p95`) |
|---|---:|---:|---:|---:|---:|---:|
| `r4_face0_lod0` (`768²`) | 12 | 46,528 | 276,620 | 0.20 / 0.50 | 0.2806 / 1.5964 | gốc |
| `new_face0_lod0` (`768²`) | 12 | 46,528 | 276,620 | 0.20 / 0.60 | 0.2826 / 1.5954 (`+0.7%` med) | gốc |
| `new_front_lod0` (`768²`) | 12 | 46,528 | 276,620 | 0.20 / 0.60 | 0.2232 / 0.2342 | gốc |
| `new_front_lod1` (`768²`) | **12** | **26,560 (`-42.9%`)** | 236,684 | 0.20 / 0.60 | **0.2058 / 0.2178 (`-7.8%`)** | **`0.000 px`** |
| `new_158_lod0` (`158²`) | 12 | 46,528 | 276,620 | 0.20 / 0.50 | 0.1485 / 0.1597 | gốc |
| `new_158_lod2` (`158²`) | **12** | **15,912 (`-65.8%`)** | 215,388 | 0.20 / 0.50 | **0.1260 / 0.1393 (`-15.2%`)** | **`1.000 px`** (`0°/90°/180°`) |
| `new_158_lod2_springs` | 12 | 15,912 | 215,388 | 0.20 / 0.80 | 0.1290 / 0.1403 | `1.000 px` |
| `multi4_768_lod0_springs` (4 nhân vật) | 48 | 46,528×4 | 1,106,480 | 0.70 / 1.50 | 0.7721 / 3.2532 | gốc |
| `multi4_768_lod2_springs` (4 nhân vật) | **48** | **15,912×4** | **861,552** | 0.70 / 1.80 | **0.6687 / 3.1508 (`-13.4%`)** | **`1.000 px`** |

- **Rò rỉ bộ nhớ GPU (8 chu kỳ load/chuyển LOD/dispose):** `geometries: 0 -> 0`, `textures: 0 -> 0` (`leakOk: true`).
- **Quyết định mặc định LOD:** Giữ **opt-in (`'off'` mặc định, bật bằng `hero.setHairLod('auto')`)** để đảm bảo tính tất định cho QA/viewer và để game chủ động chọn theo ngân sách khung hình.

---

## 6. Điểm chưa đạt, phần chưa kiểm tra & Bước tiếp theo

1. **Ca kín `twintails` (còn mở cho vòng cải tiến kế tiếp):**
   - *Nguyên nhân 1 (tự động che mắt ở 1 seed):* `auto_fit_hair` hiện chỉ chạy vòng chỉnh hình trên mặt nạ 2D khi không nối `eval_fn` đánh giá đồng tử WebGL; với seed đơn có mái rơi ngang mắt (`hair-engine-holdout-old`), tự động chưa tự nâng `clearance`/`fringe.lift` (trong khi 1 lệnh chỉnh tay đã đưa mắt lên `100/100/100%`). Hướng sửa vòng sau: thêm bước nâng `clearance` tự động khi `visibility` báo `warning` cho `anime-hairdeck` trong `next_attempt` (`anime_score.py`).
   - *Nguyên nhân 2 (phân nhánh 2 búi vòng trên đỉnh):* Bộ phát hiện `tie_points` nhận 1 điểm buộc bên phải (`tail_right`), còn 2 vòng búi phía trên đỉnh bị gộp vào `crown` và đuôi thả vào `back_loose`. Ngoài ra rig Aster 80 xương chỉ có 1 chuỗi xương tóc sau (`Mane -> Ends`), nên hai đuôi chỉ chuyển động chung chuỗi (giới hạn kiến trúc rig đã công khai, không tự sửa 80 xương).
2. **Chưa kiểm tra:** GPU mobile / WebGL cấu hình thấp, ngân sách FPS đích của game cụ thể, chuyển động chiến đấu cường độ cao có trang phục nhiều lớp.
3. **Duyệt mỹ thuật:** Đang chờ người dùng xem trực tiếp [viewer Vân Tước mới](../../results/van-tuoc-engine-v1/viewer.html) và bộ ảnh đối chiếu để chốt duyệt.

---

## 7. Gói tài sản bàn giao & Cách hoàn tác an toàn

- **Viewer 3D offline Vân Tước mới:** [results/van-tuoc-engine-v1/viewer.html](../../results/van-tuoc-engine-v1/viewer.html)
- **GLB & công thức Vân Tước mới:** [character.glb](../../results/van-tuoc-engine-v1/v1/character.glb) · [recipe.json](../../characters/van-tuoc-engine-v1/v1/recipe.json) · [hair-controls-v1.json](../../characters/van-tuoc/hair-controls-v1.json) · [hair-detail-sheet.png](../../results/van-tuoc-engine-v1/v1/hair-detail-sheet.png)
- **Thư viện kiểu tóc nội bộ (`0` AI khi dùng lại):** [models/hair-library/registry.json](../../models/hair-library/registry.json) (`high-ponytail`, `short-bob`, `long-loose`)
- **Tài liệu đã cập nhật:** [docs/hairdeck.md](../../docs/hairdeck.md)
- **Hoàn tác an toàn (không sửa đầu ra cũ):**
  - Mở lại [viewer R4](../../results/van-tuoc-r4/viewer.html) hoặc [viewer R3](../../results/van-tuoc-r3/viewer.html).
  - Hoặc dựng lại bằng lệnh cũ không truyền `--hair-controls` / `--hair-style`:
    `py -B characters/van-tuoc/build-model.py --name van-tuoc-rollback --hairdeck characters/van-tuoc/cards-r4.json --hair-material characters/van-tuoc/hair-material-r4.json`
