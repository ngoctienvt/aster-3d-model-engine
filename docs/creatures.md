## Cultivation Together: skinned sky creatures

From the engine root, use a clean scratch Godot 4.8 project with `config_version=5` in `project.godot`. Set `$work`, `$slot`, `$blender` and `$godot` to absolute paths for the scratch project, build-slot.py, Blender 5.2 and Godot console. Keep the scratch directory dedicated to this batch: the rig pass reads every `*_lod_*` folder.

```powershell
python props/creature/creature_forge.py $work
python $slot -- $blender -b --factory-startup --python-exit-code 1 -P props/creature/creature_rig.py -- $work
Copy-Item props/creature/creature_pack.gd,props/creature/creature_painterly.gdshader $work
python $slot -- $godot --headless --path $work --script res://creature_pack.gd -- acs_boss_long acs_boss_feng acs_boss_zhulong MiniLong MiniFeng
```

`creature_forge.py` reads the near landmarks from `acs_sky.make` for both LODs. For a new species supply ordered `joints` (parent name or null, absolute XYZ pivot), local motion samples and markers. Replace the sky-specific path extraction in `forge` with `add(keys, centers, radii, color, kind, flat)` calls. Supply matching arrays of at least two distinct centers, bone names and positive radii in metres; repeat a bone for rigid sections. Use a six-digit RGB string without # and `scale`, `plume`, `wash`, `eye` or `halo`. Put the main torso first for the large atlas region. Wing labels ending in 0 or 2 require matching wing, elbow and primary joints. Adapt the size axis, weights and triangle targets to the species. Model towards +Z; the packer turns the root to -Z.

`creature_materials.py` paints albedo, tangent normals and packed AO/roughness/emission; AO is procedural, not ray traced. `creature_rig.py` checks manifold edges and writes Blender Armature, vertex groups and loop UVs to `model.blend` and `skin.json`. `creature_pack.gd` embeds the shader and maps, then reloads each scene and samples clips. Use uncompressed scenes so links remain inspectable. Output: `assets/cultivation-together/creatures/<name>/{near,far}.scn`. Group both minis under `acs_mini_beasts`, prefixing only the bird files with `MiniFeng_`. Check each LOD with `props/check.py` and the delivery with `check-asset-list.py`.

## Cultivation Together: Rain Crane / Ember Tiger

Run `python props/creature/rain_ember_motion.py _tmp/animals15` from the engine root. The recipes reuse `reed_stone.shell_builder` and store impact seconds in `markers[clip][label]`. Copy `reed_stone_pack.gd` and `rain_ember_pack.gd` from `props/creature/` into that scratch Godot 4.8 project. Use `build-slot.py -- <Godot> --headless --path _tmp/animals15 --script res://rain_ember_pack.gd -- build` with a minimal `project.godot`. The self-contained near/far scenes use in-place animation; the game drives displacement and area effects.

Regression: the four wolf/deer recipes remained byte-identical after sharing the shell builder; all four rebuilt meshes passed `props/check.py`.

# Dựng thú và sinh vật

Mỗi nhân vật là một thư mục trong `characters/<ten>/`. Phần dùng chung nằm trong `props/` và không được nhắc tên nhân vật nào.

| File | Ai viết | Chứa gì |
|---|---|---|
| `design.jpg`, `sheet.json` | Agent | Bản vẽ, tỉ lệ pixel, góc nhìn, vị trí mắt và mũi |
| `creature.py` | Agent | Hình, màu, xương riêng của nhân vật |
| `strokes.json` | Agent, khi cần | Nét khắc cục bộ |
| `fit.json` | Máy | Phần uốn tìm được khi khớp. Không sửa tay |

## Tạo bản tham khảo 2D qua Codex trên Windows

Khi cần tạo ảnh mới, dùng skill `image-api-endpoint` nếu đã cài. Helper đọc cấu hình Codex cục bộ. Đối chiếu đích gửi với [máy chủ ảnh được chủ dự án xác nhận](agent-guide.md#máy-chủ-ảnh-của-dự-án) và kiểm tra quyền chia sẻ prompt trước khi gọi dịch vụ ngoài. Không in khóa. Hướng dẫn từ ImmortalCultivation dùng ID `gpt-image-2`. Nếu yêu cầu tên khác, xác minh ID với nhà cung cấp trước khi dùng.

1. Lưu `prompt.txt` UTF-8 trong thư mục nhân vật. Ghi rõ hình khối cần đọc ở khoảng cách chơi, màu, phía trái/phải theo cơ thể. Yêu cầu ba hình chiếu thẳng trước, nghiêng và sau trên nền trắng, cách nhau, cùng tỉ lệ và đường chân, không bóng đổ hay chữ.
2. Từ gốc repo, thay tên mẫu bằng nhân vật đang làm. Giữ ảnh gốc và dùng tên đầu ra mới cho mỗi lần thử.

```powershell
$bash = 'C:\Program Files\Git\bin\bash.exe'
& $bash -lc '~/.codex/skills/image-api-endpoint/scripts/image_api.sh check'
& $bash -lc 'cd characters/frost_brute && ~/.codex/skills/image-api-endpoint/scripts/image_api.sh generate --prompt-file prompt.txt --out design_raw.png --model gpt-image-2 --size 1536x1024 --quality high'
```

3. Xem ảnh, kiểm tra bên tay và các phần bị khuất. Căn từng hình theo cùng đường chân và chiều cao rồi lưu `design.jpg`. Đo lại `sheet.json` theo ảnh cuối. `floor` là hàng pixel dưới chân, `pixels_per_metre` bằng chiều cao pixel chia chiều cao thật. Đặt `centre` theo trục người, `span` theo khoảng cột riêng, yaw 0 trước, 180 sau, −90 nhìn sang phải hoặc 90 nhìn sang trái. Bỏ `symmetric` cho dáng bất đối xứng.
4. Chạy lệnh dưới và xem lại từng đường viền. Nếu đề bài yêu cầu duyệt hình, gửi bản ba góc và dừng trước khi dựng lưới.

```powershell
python -c "from props.judge.sheet import Sheet; s=Sheet('characters/frost_brute'); print(s.consistency(), {v:float(s.height(v)) for v in s.views})"
```

## Vòng làm việc

```bash
python props/make.py jade_tiger              # khớp, dựng, chụp Godot, chấm; nhận nhiều tên cùng lúc
python props/make.py jade_tiger --keep-fit   # dùng lại fit.json khi chỉ đổi màu hoặc khâu hoàn thiện
python props/make.py jade_tiger --review     # như trên, thêm một AI riêng xem ảnh; tốn hai lượt gọi mỗi con
python props/make.py jade_tiger --accept     # thay bản đã giao, chỉ sau khi người dùng đã xem trước và sau
```

Lệnh dừng với mã 1 khi còn phiếu `block` hoặc khi dáng quá giống một nhân vật khác. Từng bước chạy riêng được bằng `props/fit/solve.py`, `props/creature/make.sh` và `props/judge/judge.py`.

1. **Khớp.** Máy uốn không gian để đường viền và mốc mặt trùng bản vẽ. Xem `props/out/<ten>/fit.png`: hàng trên là trước, hàng dưới là sau, đỏ là thiếu, xanh là thừa. Phần nào vẫn đỏ hoặc xanh là do cấu trúc trong `creature.py`, máy không tự sửa được.
2. **Dựng.** Đường dẫn đầu ra phải là đường dẫn đầy đủ. `REST=1` dựng bản chưa khớp để so sánh. Nhiều con cùng lúc thì đặt `STAGE=model`, sau đó chụp lần lượt bằng `STAGE=view`.
3. **Chấm.** Mọi lỗi là một phiếu có vị trí, điều cần có, điều đang thấy và nơi sửa. Có phiếu `block` thì chưa giao. Phiếu `fix` và `note` phải được nêu khi bàn giao.

4. **So độc bản.** `props/judge/compare.py` so đường viền với mọi nhân vật khác ở ba góc, sau khi đưa về cùng chiều cao. Trùng từ 85% ở cả ba góc là bị báo trùng dáng.

Bản mới để ở `next/`. Chỉ thay bản đã giao khi người dùng đã xem cặp trước và sau.

## Bề mặt

Với sinh vật dựng bằng `meshkit.Builder`, khi thấy các ô sáng tối trên mặt cong, gọi `b.smooth_part(-1, crease_deg=55)` sau khi chỉnh hình phần vừa tạo và trước khi bake. Mỗi phần nên là một khối riêng. Hàm tính pháp tuyến theo góc tại đỉnh, giữ UV riêng hai phía đường nối và tách cạnh khi hai mặt lệch quá ngưỡng. Hạ góc để giữ mép sắc, tăng để làm mềm. Công thức cũ giữ nguyên nếu không gọi hàm.

Nếu xuất mesh trực tiếp, dùng `meshkit.corner_normals(triangles, crease_deg=55)` trên từng khối kín, mảng đầu vào và kết quả đều có dạng `(số tam giác, 3, 3)`. Giữ các pháp tuyến khác nhau khi gộp đỉnh. So cùng góc dưới ánh sáng dịu, xiên và ngược. Nếu vạch vẫn còn, kiểm tra màu gán theo từng mặt và độ chia của đường viền.

Mỗi model có ba ảnh: màu, chi tiết nổi (sợi lông theo hướng mọc) và độ nhám. Độ nhám lấy theo tên màu trong `props/finish/surface.py`. Nhân vật ghi đè bằng `ROUGH = {'body': .65}`. Từ 0,85 trở lên là lông có sợi, dưới 0,70 là vảy, sừng hoặc da ướt và bắt sáng.

## Khi lưới bị rách hoặc quá dày

Khâu chia lưới tự thử tối đa bốn cỡ ô và giữ bản sát nhất. Xem các dòng `FLOW` trong `next/model.log`. Nếu phiếu `skin-folded` hoặc `triangles` chặn, làm dày phiến mỏng trong `creature.py`, tối thiểu khoảng 3 cm, hoặc chuyển phần đó sang `PARTS`.

## Bộ phận mảnh rời

Sừng, râu và móng mảnh hơn khoảng 3 cm thì khai trong `PARTS`, đừng đưa vào `shape`, vì khâu chia lưới sẽ làm chúng méo. Mỗi phần là một ống kín, tự nhân đôi khi x > 0, dùng chung ảnh màu với da và có viền mực.

```python
PARTS = [dict(line=[(x, y, z, ban_kinh), ...], colours=('horn_dark', 'horn'), bones=('head',), rough=.4, rings=5)]
```

Khi khớp hình, các phần này được tính vào đường viền. Xương râu đặt tên riêng rồi thêm vào `SPRINGS` để đung đưa. Cổ dài khai thêm xương `neck2`, góc quay cổ tự chia đôi. `TRIANGLES` đổi số tam giác mục tiêu.

## Nét khắc

Tọa độ tính bằng mét trên thiết kế gốc, chưa khớp. Nét đi theo khi khớp lại. Bán kính nhỏ nhất 12 mm, vì bề mặt được lấy mẫu mỗi 5 mm.

```json
{"strokes": [{"id": "cheekbone", "kind": "raise", "points": [[0.20, -0.36, 0.70], [0.22, -0.33, 0.66]], "radius": 0.04, "depth": 0.01}]}
```

`kind` là `raise`, `groove`, `crease` hoặc `flatten` (thêm `normal`). Ngoài bán kính, bề mặt không đổi.

## Người duyệt ảnh

Câu hỏi chung ở `props/judge/questions.json`, câu riêng ở `characters/<ten>/review.json`. Mỗi câu hỏi về một điều đếm được hoặc thấy được, trả lời có hoặc không. Không hỏi đẹp hay xấu. Hai lần đọc khác nhau thì chỉ thành `note`. Người duyệt không thấy được mắt lệch 5 cm, nên vị trí và tỉ lệ phải do phép đo quyết định. Sau khi đổi câu hỏi, chạy `python props/tests/damage.py THU_MUC` để chắc nó vẫn bắt được bốn bản hỏng.

## Kiểm tra

```bash
python -m unittest discover -s props/tests
```

Khi sửa phần chung, dựng lại với `REST=1` và so với bản cũ. Con hổ phải trùng từng byte nếu thay đổi không nhằm vào hình dáng.
