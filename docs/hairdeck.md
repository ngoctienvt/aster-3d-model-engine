# Tóc HairDeck trong Aster Three.js

## Tự khớp trên ảnh dựng Three.js

Khi dùng `--image` cùng `--hairdeck` hoặc `--hair-style`, CLI thử chỉnh trên ảnh render sau khi đã chọn khuôn mặt. Khóa tóc, lệnh có chỉnh tay hoặc `--no-hair-fit` bỏ qua vòng tự khớp. Chọn tên chưa dùng ở mỗi lần chạy.

```powershell
py -B forge/anime-design.py --name twin-replay --image characters/hair-samples/twintails/portrait.png --hairdeck characters/hair-engine-holdout-new/v1/assets/anime-hairdeck/cards.json --hair-material anime-silk
py -B forge/anime-design.py --name jade-replay --image characters/hair-samples/jade-twins/portrait.png --hairdeck --hairdeck-samples 3 --hair-material anime-silk --seed 7291
```

Lệnh đầu dùng lại lọn, lệnh sau chạy AI cục bộ một đợt. Mỗi vòng sửa dùng cùng nguồn. Tối đa 13 ảnh thử theo phương án gồm một bản gốc và 4 vòng × 3 biến thể, chưa tính chọn seed, chỉnh mặt và xuất cuối. Thử chỉnh mái trước nếu che mắt. Đọc `results/<tên>/report.json` trường `hair_fit` và `hair_exports` trước khi chọn bản. Xem `hair-fit.json` để biết thông số, cảnh báo và lượt bị loại. Bản xuất khi không tìm được ứng viên hợp lệ vẫn dành cho kiểm tra thủ công. `needs_review` yêu cầu chỉnh lại, `screening_only` chỉ là ước lượng. `verified` chỉ xác nhận các kiểm tra đã đo, không phải duyệt mỹ thuật.

CLI đo các khung 0, 16, 32 mỗi clip và hai tư thế quay. Để kiểm kỹ v1, chạy `py -B forge/check_hair_collision.py twin-replay --all-frames --runtime`. Báo cáo `v1/hair-collision-tri.json` gồm 144 mẫu clip và 60 mẫu lấy sau Springs ở 30/60/120 fps. Vùng kiểm tương đối theo Head và độ dài cổ ở tư thế nghỉ. Phép thử chỉ xét giao cắt trong vùng chọn, loại phần gốc và tiếp xúc đồng phẳng. Chưa đo tự va chạm hoặc từng lớp trang phục.

Tạo một kiểu từ ảnh, lưu các lọn, sau đó tái dùng và chỉnh theo vùng. Phần sinh ảnh sang tóc chạy cục bộ khi làm nhân vật. Trò chơi chỉ cần GLB và [trình nạp Three.js](../three/character.js). Đường Godot vẫn dùng danh mục cũ.

## Thư viện kiểu tóc tái sử dụng (`--hair-style`, `hair_style` v1 · 0 lần gọi AI)

Tra `hair_library` trong `py -B forge/anime-design.py --catalog` để xem các template được phép phát hành (`high-ponytail`, `short-bob`, `long-loose`), đơn vị và giới hạn tham số:

```powershell
# 1. Chọn sẵn một template cho đầu mới (0 lần gọi AI, lưu bản giải quyết vào recipe)
py -B forge/anime-design.py --name toc-bob-moi --text "Anime mắt hổ phách" --hair-style short-bob --hair-material anime-silk --lock face

# 2. Chỉnh riêng vùng tóc, ngôi và màu bằng 1 lệnh (tuyệt đối, không cộng dồn, giữ khóa mặt)
py -B forge/anime-design.py --name toc-bob-chinh --from toc-bob-moi --pick 1 --redo hair --set hair_region.sidelock_left.curve=0.65 --set hair_style.parting=-0.2 --set hair_color=3c4b78 --lock face

# 3. Ghép mái trước của short-bob với đuôi sau của high-ponytail (kiểm tra lỗ da đầu & hòa màu tự động)
py -B forge/anime-design.py --name toc-ghep --text "Anime" --hair-style short-bob --hair-back high-ponytail --hair-material anime-silk --lock face
```

- Tham số `hair_style` v1 (`parting` chuẩn hóa bề ngang đầu trong `[-1, 1]`, `hairline` trong `natural|soft_arch|swept`, `clumpDensity`, `softness`, `flyaways` trong `[0, 1]`, `sidelockCurve` trong `[-1, 1]`, `physics` trong `short-hair|medium-hair|long-hair|none`). Giá trị `0` khác với bỏ trống (`null`).
- Tham số theo vùng `hair_region.<vùng>.<tham_số>` (`fringe`, `sidelock_left`, `sidelock_right`, `crown`, `nape`, `back_loose`, `bun`, `tail_center`, `tail_left`, `tail_right`; tham số `width`, `length`, `spread`, `lift`, `forward`, `side_shift`, `curve`, `tip_taper`). Vùng `unknown` hoặc vùng nằm trong `locks` không bao giờ tự dịch chuyển.
- Bản `build-model.py` nhận thêm `--hair-controls <file.json>` (opt-in; bỏ trống để tái hiện chính xác đường R4/R3 cũ).
- **Hoàn tác / quay về đường cũ:** Bỏ `--hair-style` và `--hair-controls`, dùng lại `--hairdeck <cards.json>` (ví dụ `characters/van-tuoc/cards-r4.json` hoặc `cards-r3.json`) hoặc mở lại viewer cũ (`results/van-tuoc-r4/viewer.html`, `results/van-tuoc-r3/viewer.html`).

## Runtime Three.js: Va chạm lò xo (`Springs`) & LOD tự động (`hairLod`)

- **Chuyển động & va chạm (`three/motion/springs.js`):** Khi gọi `hero.drive(motion)`, `Animator` tự động đọc `extras.aster.hairPhysics` (`short-hair|medium-hair|long-hair|none`), áp dụng capsule va chạm cho đầu, cổ, hai vai (`ClavicleL/R–ArmL/R`), cánh tay trên và lưng, lấy mẫu dọc đoạn rod + giảm vận tốc hướng vào để hạn chế nảy/rung, giữ bước thời gian cố định `1/60 s` và tự `reset()` khi teleport.
- **LOD chỉ mục không tăng dung lượng GLB (`three/hair-lod.js`, opt-in):** Mặc định ở chế độ `'off'` (`LOD0`). Bật tự động theo chiều cao nhân vật trên màn hình (có trễ hai ngưỡng tránh nhảy cấp) bằng `hero.setHairLod('auto')`, hoặc ép cấp QA bằng `hero.setHairLod(0 | 1 | 2)`. Không thêm draw call, không nhân đôi thân hay rig, không tính `Springs` hai lần.

## Dùng lại trước

Đưa cho agent một đường dẫn tới `cards.json`, ảnh mục tiêu nếu cần so và các thay đổi mong muốn. Không đưa nội dung JSON lọn vào hội thoại. Mở `hair-review.png` và `hair-review.json` trong `results/<tên>/v1` trước khi xem thêm ảnh hoặc log. Lệnh dưới đây chạy từ gốc dự án với các tên mới.

```powershell
py -B forge/anime-design.py --catalog
py -B forge/anime-design.py --name toc-dung-lai --text "Anime mắt hổ phách" --hairdeck characters/van-tuoc-r4/v1/assets/anime-hairdeck/cards.json --hair-material anime-silk --lock face
py -B forge/anime-design.py --name toc-bac --from toc-dung-lai --pick 1 --redo hair --hair-material anime-gloss --set hair_material.colorMode=gradient --set hair_material.rootColor=#646c80 --set hair_material.baseColor=#c6cddc --set hair_material.tipColor=#eef3ff --set hair_material.tipStart=0.58 --lock face
py -B forge/anime-design.py --name toc-mong --from toc-dung-lai --pick 1 --redo hair --set hair.fringe_left=0.85 --set hair.fringe_right=0.98 --set hair.sidelocks=0.95 --set hair.clearance=0.15
py -B forge/anime-design.py --name toc-ngan --from toc-mong --redo hair --set hair.length=0.9 --set hair.spread=0.91 --set hair_color=38375a
```

`--from` nhận tên thiết kế do `anime-design.py` tạo. Bản hình thể Vân Tước có công thức riêng (`characters/van-tuoc/build-model.py`); để tái dựng bản Vân Tước R4 với đầy đủ vật liệu và hình khối mới nhất:

```powershell
py -B characters/van-tuoc/build-model.py --name van-tuoc-r4-copy --hairdeck characters/van-tuoc/cards-r4.json --hair-material characters/van-tuoc/hair-material-r4.json
```

Bản có màu sẵn dùng màu dọc lọn (`colorMode="source"`, mặc định của mọi preset). Đặt `hair_color` khi chỉnh tóc sẽ chuyển sang nhuộm một màu (`colorMode="dye"`). Dùng `--set hair.recolor=0` để trở lại màu trong JSON. Khi muốn quay lại phiên bản R3 mà không sửa hay khôi phục toàn file Git, chọn trực tiếp công thức R3 (`characters/van-tuoc/cards-r3.json`, không truyền `--hair-material`) hoặc mở [viewer R3](../results/van-tuoc-r3/viewer.html).

## Vật liệu HairDeck tái sử dụng (`hair_material` v1)

Tra `hair_materials` trong `py -B forge/anime-design.py --catalog` để xem danh sách preset và miền tham số hợp lệ:

| Preset | Đặc tính chính | Dùng khi |
|---|---|---|
| `anime-silk` | Mềm mượt, hai dải Kajiya–Kay (R + TRT), micro-strand tuyến tính, AO giữa lớp, viền & truyền sáng ngược đèn | Mặc định cho nhân vật chính (kiểu Wuthering Waves) |
| `anime-silk-lite` | Giảm cường độ sợi & tắt truyền sáng ngọn (`transmission=0`) | Cấu hình nhẹ hơn cùng lưới |
| `anime-matte` | Giảm độ bóng và viền, giữ bóng giữa lớp rõ | Tóc bông/lì, ít phản xạ |
| `anime-gloss` | Dải sáng mảnh và sắc hơn, tương phản sợi rõ | Tóc thẳng bóng hoặc màu sáng |

- Truyền `--hair-material <tên preset>` hoặc `--hair-material <đường dẫn file JSON>`.
- Ghi đè từng trường bằng `--set hair_material.<field>=<value>` (`colorMode` thuộc `source|dye|gradient`, màu hex `#rrggbb`, các thông số số thực hữu hạn trong `[0, 1]`).
- Mọi preset mặc định `colorMode="source"` (không ép bảng màu riêng của Vân Tước sang nhân vật khác).
- GLB xuất kèm `TEXCOORD_2` (inter-layer AO + scalp/tip mask), `TEXCOORD_3` (card phase + thinness mask), texture sợi tuyến tính dùng chung `models/hair-strand.png` (512×512) và cấu hình trong `extras.aster.hairMaterial` (`version: 1`).
- **Tương thích runtime:** Trình nạp Aster (`three/character.js` + `three/anime-shader.js`, Three.js r187) tự động đọc cấu hình v1 và rơi về nhánh cũ (`hairMatVersion=0`) cho GLB R3/cũ. Các trình xem glTF tiêu chuẩn không có shader Aster chỉ hiển thị màu đỉnh dự phòng, không có dải sáng dị hướng, micro-strand hay gradient theo lọn.

Tra `generators.hair.anime-hairdeck.cut` trong `--catalog` để lấy giới hạn. Trái và phải tính theo ảnh chính diện. Các hệ số bề rộng của mái, mai, độ dài và độ xòe bắt đầu ở 1. `clearance` nâng phần mái trước trán theo cm. Các tham số điều chỉnh là giá trị tuyệt đối so với lọn đã lưu. Khi đã khóa tóc, dùng `--unlock hair` cùng `--redo hair` nếu chủ đích là thay tóc. Chọn `--set hair=anime-bob` để trở về một kiểu dựng sẵn.

## Sinh một kiểu mới

```powershell
py forge/anime-design.py --name kieu-moi --image characters/van-tuoc/portrait.png --hairdeck --seed 4067 --lock face
py forge/anime-design.py --name thay-toc --from kieu-moi --redo hair --image characters/van-tuoc/portrait.png --hairdeck --hairdeck-samples 2
```

Chọn ảnh một người có mắt rõ, nên thấy cả đỉnh và đuôi tóc. Trâm, dây buộc và khuyên tai có thể bị mô hình hóa thành lọn. Khi cần, dùng một bản đã bỏ phụ kiện cho `--hairdeck toc-rieng.png` và ảnh gốc cho `--image`. Ảnh thứ hai thay nguồn sinh tóc, không phải tái dựng đa góc. Dùng hình nghiêng và sau để kiểm tra, nhất là chiều dài và màu ngọn.

Với ảnh có đủ mốc mắt, mặc định sinh ba seed trong một lần nạp mạng. Có thể chọn 1 đến 4. Dùng một mẫu khi không có ảnh so hoặc thiếu mốc. Nếu có nhiều mẫu, `results/<tên>/hairdeck.json` ghi điểm, cảnh báo và lựa chọn trong `try5` tới `try8`. Các bản thiết kế cuối dùng chung kiểu đã chọn. Kiểm tra đồng tử ở 0° và ±35° rồi so mái, đỉnh, hai bên và phía sau. Điểm trùng mặt nạ chỉ phản ánh vùng tóc thấy được trong khung. Cần duyệt hình riêng.

Mỗi bản có `characters/<tên>/v1/assets/anime-hairdeck/` chứa lọn gốc, thông tin nguồn, lưới và bản đồ bóng. Nhật ký ở `logs/designs/<tên>/debug.log`. Khi sinh từ ảnh, `hairdeck/` trong thư mục log có bản sao ảnh đầu vào đã bỏ metadata, ảnh cắt và các mẫu trung gian. Không phát hành thư mục log hoặc trọng số cùng game.

## Cài trên Windows để sinh từ ảnh

Máy hiện tại đã cài ở `.build/hairdeck-src` và `.build/hairdeck-data`. Để thiết lập lại cần GitHub CLI, uv, Python 3.12 x64, GPU NVIDIA Ampere trở lên và driver hỗ trợ CUDA 12.8. Chuẩn bị phần [nhận diện mặt](agent-guide.md) và thư viện Three.js của Aster trước khi dùng. Chỉ thực hiện các bước mạng trên một máy mới.

```powershell
gh repo clone hyz317/HairDeck .build/hairdeck-src
git -C .build/hairdeck-src switch --detach 2f954d5cc13185709af45dfa0940d4b9310b838c
uv venv --python 3.12 .build/hairdeck-src/.venv
$Python = '.build/hairdeck-src/.venv/Scripts/python.exe'
uv pip install --python $Python 'torch==2.8.0+cu128' 'torchvision==0.23.0+cu128' --index https://download.pytorch.org/whl/cu128
uv pip install --python $Python -r .build/hairdeck-src/requirements-windows.txt
& $Python .build/hairdeck-src/scripts/setup/download_weights.py --root .build/hairdeck-data --only hairdeck dinov3_src sam3_src dinov3 sam3 birefnet --gated-source modelscope
```

Xem [hướng dẫn Windows của HairDeck](https://github.com/hyz317/HairDeck/blob/2f954d5cc13185709af45dfa0940d4b9310b838c/docs/windows.md) cho tùy chọn Hugging Face và điều kiện sử dụng. Mã và trọng số của HairDeck theo [Apache 2.0](https://github.com/hyz317/HairDeck/blob/2f954d5cc13185709af45dfa0940d4b9310b838c/LICENSE). [SAM 3](https://github.com/facebookresearch/sam3/blob/0570b3a5be9c4e694f23d85232fb55f4a6f1f7fc/LICENSE), [DINOv3](https://github.com/facebookresearch/dinov3/blob/6876159a11b4df116f30f667f8c9888617df0751/LICENSE.md) và [BiRefNet](https://huggingface.co/ZhengPeng7/BiRefNet-matting) có điều khoản riêng. Có thể đặt `ASTER_HAIRDECK_HOME` cho thư mục repo tin cậy chứa `.venv`, `HAIRDECK_ROOT` cho thư mục dữ liệu.

## Kiểm tra

- `py -B forge/check-hairdeck.py`: kiểm tra nguồn dữ liệu, lưới, màu, UV (`TEXCOORD_0..3`), nhận diện vùng/cụm bất biến thứ tự, sinh chân tóc & sửa lỗi lật pháp tuyến ngọn mảnh, tự khớp theo ảnh có khóa cache, thư viện `hair_style` v1, hợp đồng `hair_material` v1 và kiểm giao tam giác 3D Möller.
- `npm --prefix three test`: kiểm tra glTF hợp lệ, xác thực container (`hairMaterial`, `hairPhysics`, `hair_strand`), tương thích ngược GLB R3 (`hairMatVersion=0`), cô lập uniform nhiều nhân vật, chuyển động `Springs` 30/60/120 fps + va chạm vai/lưng + teleport, và LOD 3 cấp + trễ chuyển cấp.
- `py -B forge/hairdeck_eval.py <tên> --portrait <ảnh>`: đo IoU vùng tóc (thô và sạch bỏ phụ kiện), độ thoáng mắt 0°/±35°, khóa mặt/morph/thân/rig, kiểm tra lỗi lưới và xuất ảnh đối chiếu. Không tự rơi về ảnh Vân Tước khi thiếu `--portrait`.
- `py -B forge/check-hair-contact.py <tên>`, `py -B forge/check-hair-r4-motion.py <tên>` & `py -B forge/check_hair_collision.py <tên> [--all-frames]`: kiểm tra xuyên thân trên 144 mẫu (thân kín), kiểm tra khoảng cách bề mặt và kiểm tra giao tam giác-tam giác 3D chính xác bằng BVH + Möller (áp dụng cho cả thân kín và thân có áo).
- `node three/inspect-hair-r4.mjs ablation <glb>` & `node three/bench-hair-lod.mjs`: kiểm tra bật/tắt 6 thành phần chất liệu, rò rỉ GPU texture/geometry và benchmark GPU/CPU WebGL2 công bằng theo từng cấp LOD và cảnh nhiều nhân vật.

Aster gọi trình sinh với `--no-chains`. Tóc sau theo Mane và Ends, mái theo Head, lọn trước vai chuyển dần sang Neck và Chest. Màu và chiều dài lấy từ từng lọn hoặc theo `hair_material` (`source|dye|gradient`), tiết diện tròn hóa có chống gập ở khúc cua gấp, vòm chân tóc trán trơn tự nhiên và pháp tuyến đỉnh trọng số diện tích ở cả thành lẫn nắp để không lật mặt. Nhánh `anime-hairdeck` trong `three/anime-shader.js` dùng `cardColorV1()` (hướng lọn + gradient bảo vệ mái/scalp + micro-strand `models/hair-strand.png` tuyến tính có `fwidth` + AO giữa lớp KD-tree + hai dải Kajiya–Kay R/TRT + viền và truyền sáng ngược đèn tách biệt) mà vẫn giữ nguyên nhánh `cardColorLegacy()` cho GLB cũ và không ảnh hưởng tóc dựng sẵn ngoài HairDeck. Không nạp tệp pickle, không gắn đầu mẫu hay ống minh họa xương vào nhân vật.
