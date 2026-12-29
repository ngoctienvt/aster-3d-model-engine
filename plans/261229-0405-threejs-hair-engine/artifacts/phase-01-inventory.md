# Phase 1 · Kiểm kê kỹ thuật Shorekeeper, bộ mẫu độc lập và hiện trạng nền

Ngày lập: 2026-12-29  
Phạm vi: Học tập cục bộ tại máy phát triển. Không chuyển mesh, texture hay dữ liệu nhân vật Wuthering Waves vào thư viện game, GLB hay viewer phát hành.

---

## 1. Kiểm kê mẫu kỹ thuật Shorekeeper (`.build/Three-js-Anime-Shader/`)

### 1.1 Nguồn, phiên bản, vai trò và tình trạng bản quyền

| Mục | Dữ liệu kiểm tra trực tiếp |
|---|---|
| Repo tham khảo | `https://github.com/ZaneAtega/Three-js-Anime-Shader.git` |
| Commit HEAD tại máy | `9fbe00ebf16449e38cf55a1db37dca3fb1b2c879` |
| Mã nguồn shader Three.js | `shaders/vertexShader.glsl`, `shaders/fragmentShader.glsl`, `src/helpers/ApplyMats.js`, `src/helpers/outlines.js`, `src/config/config.js`, `src/config/chars.js` |
| Giấy phép repo (README `## License`) | *"Just show me what you're making with it! (credits appreciated)"* (không có tệp SPDX chuẩn; quyền phân phối lại thương mại chưa xác lập). |
| Nguồn tài sản nhân vật (README `## References`) | Tài sản game Wuthering Waves thu thập qua `HoyoToon`, `sentination1999`, `encore.moe`, `startorch.academy`. **Tài sản bên thứ ba (Kuro Games)** — quyền phân phối không thuộc repo và không được chép vào Aster. |
| Vai trò trong kế hoạch | Chuẩn thị giác và phòng thí nghiệm shader cục bộ (bước 1 & bước 6). **Không tính là ca độc lập để chấm engine.** |
| Ảnh đối chiếu sẵn có | `results/shorekeeper-review/threejs/` (`angle-0..8.png`, `close.png`, `light-0..3.png`, `full.png`, v.v.). Ghi chú: khăn trùm đầu (`Up`/`Up02`) và bướm che toàn bộ đỉnh đầu/đường ngôi → hạng mục đỉnh/ngôi ghi `N/A` khi so với bộ ảnh này. |

### 1.2 Bảng số liệu lưới `Shorekeeper.fbx` (`sha256` trong `manifest.json`)

Đo trực tiếp từ `assets/models/Shorekeeper.fbx` (`R2T1ShouanrenMd10011_LOD1`) bằng Three.js `FBXLoader`. **Đã tách riêng 2 nhóm tóc khỏi 6 nhóm cơ thể/mặt/mắt/khăn trùm (`Up`, `Up02`, `Alpha`, `Down`, `Face`, `Eye`) và prop bướm rời (`EShouanrenHudieMd10011.fbx`).**

| Nhóm vật liệu | Vai trò | Tam giác | Đỉnh góc (non-indexed) | Miền UV (`uv`) | Normal hỏng | Số xương ảnh hưởng | Xương chính (số đỉnh) |
|---|---|---:|---:|---|---:|---:|---|
| `MI_R2T1ShouanrenMd10011Bangs` | **Tóc mái & mai trước** | **2,639** | 7,917 | `u:[0.013..0.990], v:[0.002..0.995]` | 0 | 24 | `Bip001Head` (3498), `Bone_Hair001..003_M`, `Bone_Hair011..012_L/R`, `Bone_Hair021..022_L/R`, `Bone_Hair042..043_L` |
| `MI_R2T1ShouanrenMd10011Hair` | **Tóc sau & thân tóc** | **3,364** | 10,092 | `u:[0.007..0.993], v:[0.002..0.992]` | 0 | 16 | `Bip001Head` (4657), `Bone_Hair051..054_M`, `Bone_Hair051..052_L/R`, `Bone_Hair031..032_L/R`, `Bone_Hair061_M` |
| **Tổng riêng TÓC (Bangs + Hair)** | **Chỉ lưới tóc** | **6,003** | **18,009** | `0..1` (2 atlas riêng) | **0** | **55 xương tóc trong rig** | Tổng toàn rig: 365 xương cảnh / 250 xương skin |
| Các nhóm ngoài tóc (tách riêng) | `Face` (4,464), `Eye` (562), `Up`, `Up02` (3,620), `Alpha` (3,512), `Down` (11,776) | 28,996 | 86,988 | tách riêng | 4 (trên `Down`) | — | Bao gồm khăn trùm đầu (`Up`/`Up02`), không cộng vào tóc |

- **Thuộc tính đỉnh có thật trong FBX:** `position`, `color` (dùng kênh `color.g` cho bề rộng outline trong `vertexShader.glsl`), `skinIndex`, `skinWeight`, `normal`, `uv`, `uv1`, `uv2`, `uv3`. Thêm tệp tiếp tuyến nạp ngoài `assets/models/tangents/Shorekeeper.bin` (`1,679,952 B`).
- **Suy luận tách riêng:** Khác với HairDeck dùng 46–92 ống kín (`29k–57k` tam giác), Shorekeeper chỉ dùng **6,003 tam giác** tóc vì lọn được nặn thủ công thành dải mảnh có đầu vuốt nhọn, vẽ sẵn rãnh sợi và chuyển màu trên texture `2048×2048`, gắn 55 xương tóc con.

### 1.3 Bảng Texture → Kênh → Uniform → Đoạn Shader → Hiệu ứng quan sát (Kiểm chứng từ `ApplyMats.js` + `fragmentShader.glsl` + `outlines.js`)

| Tệp (`assets/models/textures/Shorekeeper/`) | Kích thước / Kênh đo thật (min / mean / max) | Uniform & Define thực sự được `ApplyMats.js` gán cho Shorekeeper | Đoạn shader dùng trực tiếp | Hiệu ứng quan sát / Ghi chú xác minh |
|---|---|---|---|---|
| `T_R2T1ShouanrenMd10011Bangs_D.png` | `2048×2048` RGBA; R:`56/141.8/214`, G:`102/183.8/249`, B:`170/225.3/255`, A:`0/221.1/255` | `base` (`IS_HAIR`, `IS_BANGS`, `USE_TANGENT_BASIS`). `useMainTexA = false` (vì `Bangs.json` không bật `UseMainTexA`). | `fragmentShader.glsl:297, 300, 344` (`baseColor`, `aCutoff=0.0`) | Màu nền tóc xanh trắng vẽ sẵn độ đậm nhạt theo lọn và chênh sắc chân/ngọn. Kênh A **không** đóng vai trò `solidShadow` do `useMainTexA=false` (cần kiểm chứng thêm bằng thí nghiệm bước 6). |
| `T_R2T1ShouanrenMd10011Hair_D.png` | `2048×2048` RGBA; R:`24/122.7/198`, G:`56/165.9/215`, B:`141/214.8/243`, A:`254/254.9/255` | `base` (`IS_HAIR`, **không** có `USE_TANGENT_BASIS`, `hasRamp=false`, `useMainTexA=false`). | `fragmentShader.glsl:297, 456` | Màu nền thân tóc sau đậm hơn mái nhẹ, tạo chiều sâu lớp trước/sau. |
| `T_R2T1ShouanrenMd10011Bangs_HM.png` | `2048×2048` RGBA; R:`0/0.5/255`, G:`0/16.3/191`, B:`249/255/255`, A:`252/255/255` | `hairHm` (`Bangs`: `hasRamp=true`, `hasBands=false` vì thiếu `Bangs_HN.png`). `hairShadow=[0.6, 0.03, 0.4]`, `hairOffset=[0.15, 1.0, 1.0]`. | `fragmentShader.glsl:444-478, 606-609` | **Kênh R**: mặt nạ dải sáng (`highlight = max(hm.r - shadow, 0) * smoothstep(0.5, 1, NdotV)`), pha `mix(baseColor, baseColor*2 + 0.05, highlight*0.5)`. **Kênh G**: dịch biên bóng `offset = 0.15 * hm.g` trong nhánh `hasRamp` của `Bangs`. |
| `T_R2T1ShouanrenMd10011Hair_HM.png` | `2048×2048` RGBA; R:`0/0.0/2`, G:`0/3.1/156`, B:`254/255/255`, A:`254/255/255` | `hairHm` (`Hair`: `hasRamp=false`, `hasBands=false`). | `fragmentShader.glsl:456-464, 606-609` | Kênh R gần như bằng 0 (`max=2`) → phần `Hair` sau hầu như không có dải highlight `hm.r`, giữ độ tương phản tập trung vào mái trước. |
| `T_R2T1ShouanrenMd10011*_HN.png`, `*_HR.png` | **Không tồn tại** trong thư mục Shorekeeper | `bandUv=null`, `hasBands=false` (`ApplyMats.js:141-155`). | Nhánh 3 dải `hairBand()` **không chạy** trên Shorekeeper! | **Phát hiện quan trọng:** Khác với nhân vật WuWa đời mới hơn (Denia/Anna), Shorekeeper trong repo Three.js dùng nhánh highlight cũ `hm.r`, KHÔNG dùng 3-band `HN/HR`. |
| `T_R2T1ShouanrenMd10011Hair_LD.png` & `Bangs_LD.png` | `512×512` RGBA | **Không thấy được `ApplyMats.js` hay `outlines.js` nạp** (chỉ khai báo trong `*_OL.json` gốc của UE4). | `outlines.js` dùng `base` (`*_D.png`) + `OutlineColorTint` (`#CBCBCB`) + `USE_COLOR_BURN_OUTLINES` (với `outlineHairBurnStrength=0.0`, `bangsOutlineColorsBlend=0.0`). | Viền inverted-hull `BackSide` đẩy theo `vNormal.xy`, độ dày nhân `color.g`. |
| `T_R2T1ShouanrenMd10011_Skin.png` | `512×25` RGBA | Chỉ được pre-warm cache ở `ApplyMats.js:27`, không gán uniform riêng trong `fragmentShader.glsl`. | Không dùng trực tiếp trong shader tóc hiện tại. | Xác nhận từ mã loader; sẽ đối chiếu thực nghiệm trực tiếp ở bước 6. |
| `Bangs` đặc biệt (trong `ApplyMats.js:466`) | `USE_TANGENT_BASIS` + `setupHatShadow` + `SEE_THROUGH_BANGS` | `hairHalfNdotL = dot(normalize(-vTangent+vBitangent+vNormal), lightDir)*0.5`, ray-march bóng mũ/khăn `upDepth` (`64` bước), `eyesOverlay`. | `fragmentShader.glsl:341-344, 447-449, 487-488` | Tạo độ chuyển bóng sắc nhưng mềm góc theo tiếp tuyến, bóng khăn đổ lên mái và mắt mờ xuyên qua mái. |

---

## 2. Kiểm tra đường chạy Springs (Viewer vs Review vs Runtime)

| Đường chạy | Tệp kiểm tra | Có chạy `Animator` + `Springs`? | Ghi chú kỹ thuật |
|---|---|---|---|
| `node three/review.mjs` | `three/review.mjs`, `three/inspect.js` | **KHÔNG** | Chỉ gọi `hero.play(...)` / `mixer.update(...)` trên 3 clip GLB bake (`Idle`, `Salute`, `Walk`). |
| `viewer.html` (`three/preview.mjs` + `three/studio.js`) | `three/preview.mjs:32`, `three/studio.js:138-140` | **CÓ** | `preview.mjs` luôn nhúng `three/motion/library.bin` nén gzip; `studio.js` gọi `createMotion()` và `next.drive(motion)` → khởi tạo `new Animator()` với `springs = true`. |
| Game runtime (`loadCharacter` + `hero.drive(motion)`) | `three/character.js:169-176`, `three/motion/animator.js:23`, `three/motion/springs.js` | **CÓ** | `Springs` bỏ qua mọi xương trong `rig.drivers` và tự tạo rod cho các xương khớp regex `HAIR` (`Mane`, `Ends` trên rig 80 xương của Aster). **Giới hạn hiện trạng:** `BODY` collider trong `springs.js` chỉ có `Head`, `Neck-Chest`, `Chest-Hips`, `Thigh/Knee/Foot`, **chưa có capsule hai vai (`ShoulderL/R`–`ArmL/R`) hay bán kính bó tóc/lấy mẫu dọc đoạn**. |

---

## 3. Hiện trạng nền và bộ mẫu độc lập (4 ca + đối chứng)

Manifest đầy đủ và bảng SHA-256 155 tệp mã nguồn trước sửa lưu tại `plans/261229-0405-threejs-hair-engine/artifacts/manifest.json`.
Môi trường đo: Windows 11, Python 3.13, Node.js, Three.js r187, `NVIDIA GeForce RTX 3060 (ANGLE D3D11)`.

| Ca | Phân loại | Nguồn & tình trạng | Cards / Tam giác tóc | IoU (thô / sạch) | Mắt (-35/0/+35) | Lỗi lưới / Chuyển động nền |
|---|---|---|---:|---:|---|---|
| **Vân Tước R4** (`hair-engine-base-vt`) | Dev (búi cao, mái lệch) | `cards-r4.json` (tái dựng khớp byte R4 `64ab0479...`); bản thô trước chỉnh tay tách riêng là `van-tuoc-hair-base` (85 lọn) | 92 / 46,528 | 0.6565 / **0.7113** | 100 / 100 / 100% | `0` flipped, `0/144` body-in, `turn_left_45` `back_tail` báo **7.19 mm** (proxy đỉnh gần nhất) |
| **Bob ngắn** (`hair-engine-base-bob` / `bob2`) | Dev (bob ngắn, mái, gáy) | Xác minh `r4-ctrl-lien-new` chỉ có 16 lọn chải ngược trần gáy → chuyển Liên sang nhóm đối chứng; tạo nguồn bob nguyên bản sạch từ `guide-short` | (đang chốt mẫu `bob2` sạch không đuôi) | `bob1`: 0.6711 | 100 / 100 / 100% | `bob1` bị HairDeck suy ra đuôi sau do cọng ahoge trên đỉnh → đang chạy `bob2` sạch bỏ ahoge |
| **Dài thả** (`hair-engine-base-long`) | Transfer (lưng & vai, không buộc) | Nguồn độc lập từ `holdout-r1` (`anime-cascade`), sinh cục bộ bằng HairDeck seed 1729 (`86.33 s`) | 91 / 57,460 | **0.6368** / N/A | 94.7 / 94.1 / 100% | **`5` tam giác đảo chiều (`min_dot=-0.3273`)** — lỗi hình học thật cần xử lý ở bước 3 |
| **Hai đuôi** (`twintails`) | **Holdout kín đến bước 9** | Nguồn độc lập từ `hair-src-twintails` (`anime-buns`), đã đóng băng ảnh `characters/hair-samples/twintails/portrait.png` (`normalizer_px=65.0`) | *Chưa mở* | *Chưa mở* | *Chưa mở* | Giữ kín hoàn toàn ngoài bước 2–8 |
| **Đối chứng cũ** | Tương thích ngược | `r4-ctrl-bob-new` (`anime-bob`), `van-tuoc-r3` (legacy `hairMatVersion=0`), `van-tuoc-r4`, `r4-ctrl-lien-new` (16 lọn), `r4-ctrl-silver` (tóc sáng) | Khóa hash | — | — | Giữ bất biến để đối chứng hồi quy |
