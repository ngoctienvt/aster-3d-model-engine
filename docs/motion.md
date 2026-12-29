# Chuyển động của Aster Atelier

Mục tiêu là đọc được hành động ở góc chơi, giữ trọng lượng, điểm trụ và hướng vũ khí trên chính nhân vật. Dùng clip tham khảo làm đầu vào. Khi lệch, chỉnh lại nhịp, góc khớp và quỹ đạo theo mục đích. Dùng chung xương cho nhân vật hình người, tinh chỉnh IK theo chiều dài chi. Bộ này không áp dụng cho thú bốn chân.

## Võ phái trong ứng dụng Windows

Mở [Aster Atelier](../release/Aster-Atelier.exe). Bấm **Võ phái** ở bên trái ô chuyển động, chọn một trong 19 nhánh rồi chọn chiêu ở ô bên cạnh. Bấm **Phát lại** để lặp đòn đơn. Bấm tên nhánh rồi chọn **Cơ bản** để quay về 101 động tác chuẩn. Nếu hai nhánh có động tác cùng tên, đổi nhánh sẽ phát động tác đó để tiện so sánh.

Ứng dụng tự lắp vũ khí gợi ý và để trống tay phụ khi chọn nhánh. Có thể đổi lại trong **Trang bị**. Khi trở về **Cơ bản**, ứng dụng khôi phục các món trước khi thử, giữ các ô đã chỉnh tay. **Lưu** ghi trang bị đang thấy. Chế độ toàn thân chừa chỗ cho quỹ đạo vũ khí đã đo với trang bị gợi ý.

EXE có sẵn 190 chuyển động võ phái. Không cần thư mục game, Python hoặc Godot cài riêng để xem. `--catalog` tách `studio_animations` (các chiêu chỉ xem trong studio) khỏi `animations` (thư viện của scene và ZIP). Không gắn sự kiện gây sát thương vào clip tham khảo.

### Dựng lại trên máy phát triển

Để dựng lại từ đúng 19 GLB đã cung cấp, chạy từ gốc kho theo thứ tự bên dưới. Cần NumPy, SciPy, Pillow, FFmpeg và phông Segoe UI. Bản đồ xương theo chỉ số node ở [sect_rigs.py](../forge/sect_rigs.py) phụ thuộc phiên bản GLB. Kiểm tra lại khi đổi nguồn.

```powershell
python forge/sect-motion.py E:/VoLamKyTruyen/data/raw/models/war3mapImported > logs/sect-fit.log
& $G --headless --path godot --log-file "$PWD/logs/sect-bake.log" --script res://tools/sect-preview.gd -- bake
& $G --headless --path godot --log-file "$PWD/logs/sect.log" --script res://tools/sect-preview.gd -- audit-packed
& $G --headless --path godot --script res://tests/sect-studio-test.gd
& $G --headless --path godot --script res://tests/sect-frame-test.gd
& $G --path godot --resolution 800x500 --disable-vsync --log-file "$PWD/logs/sect-render.log" --script res://tools/sect-preview.gd -- render
python forge/sect-review.py
```

Dừng khi một bước lỗi. Bước bake tạo `godot/studio/sect-motion.res` trên máy, dùng khi [xuất Windows](improve-engine.md). Kiểm tra log có `SECT_BAKED 190` và EXE có `STUDIO_SECT groups=19 clips=190`. Khi không có tệp đã bake, studio vẫn chạy với thư viện chuẩn. [sect-preview.cmd](../sect-preview.cmd) mở bản xem từ dữ liệu trung gian. Không đưa GLB gốc, bảng khớp hay ảnh đối chiếu vào bản Windows.

Trong `.build/sect/`, mở `index.html` để xem theo nhóm, `review.mp4` để xem tám động tác. `catalog.json` lưu cả mục bỏ qua và lý do, thời lượng nguồn và sau chỉnh, độ rộng thế chân, đỉnh tốc độ cổ tay theo hông. Đỉnh này chỉ gợi ý nhịp.

## Chọn và kiểm tra

Khởi tạo `$G` theo [hướng dẫn agent](agent-guide.md). Chạy từ gốc kho. Xem trường `animations` của `--catalog` để lấy ID, giây, cờ lặp, nguồn và các mốc theo tỷ lệ thời lượng 0–1. Các tên bắt đầu Walk ghép từ bước Walk của Aster và tư thế thân trên gồm WalkGuard, WalkCast, WalkCharge, WalkShield, WalkTorch, WalkLantern, WalkTalking. Dùng Walk đơn khi đo tốc độ. AnimationPlayer điều khiển clip, lớp ghép được tính sẵn khi bake. Không bật thêm AnimationTree ghi cùng xương trong lúc dùng bộ điều khiển này.

```powershell
& $G --headless --path godot -- --catalog
& $G --headless --path godot --script res://tests/motion-test.gd
& $G --path godot -- --qa motion-demo --preset wolf --focus combat --force
& $G --path godot --resolution 1152x720 --disable-vsync -- --capture actions --recipe "$PWD\results\soi-tuyet\recipe.json"
```

Xem `logs/motion-metrics.json`, `logs/qa/motion-demo/report.json`, `combat.png` và chuỗi PNG trong `.build/actions`. Dùng `--capture poses` để lấy 48 khung nhỏ trong `.build/poses`. Video đầu ra tham khảo ở [bản Sói Tuyết](../release/Soi-Tuyet-Actions.mp4). Khi xuất video mới chỉ dùng số khung của lượt vừa chạy. Kiểm tra cả chuyển tiếp và đổi trang bị. Ảnh bốn tư thế không đánh giá được nhịp đòn.

- Kiểm tra mọi clip trên bốn mẫu, đo trượt ngang cổ chân theo bước Walk và trong các thế trụ cố định. Khoảng cách tay phụ tới vị trí trên trượng đo bằng hệ trục cổ tay. Phép đo không chứng minh ngón tay không xuyên cán.
- Sàn là mặt phẳng của nhân vật. Chuyển động bơi, trên không, lăn, ngã và trượt có quy tắc riêng. Game quản lý va chạm, địa hình, tốc độ và dịch chuyển. Chưa tự khớp với mọi bàn ghế, vật cầm hoặc đối thủ.
- Thử vũ khí ngắn trước. Kiểm tra lại góc quay khi dùng trượng, đại kiếm và khiên. Không dùng thời điểm đánh làm xác nhận sát thương. Mốc sự kiện dành cho phát xuôi bình thường, không dùng để chạy lại lịch sử khi tua.
- Lệnh chạy, sự kiện, điểm gắn, trang bị và cách đưa scene vào game nằm ở [mục 5](agent-guide.md#5-đưa-vào-game).

## Kiểm định và chỉnh nhịp

Ưu tiên [nhóm động tác thường dùng](../logs/qa/audit-after/common.jpg) và [video Sói Tuyết](../release/Soi-Tuyet-Everyday.mp4). Trong studio, chọn **Nhặt cốc · uống · đặt** khi tay phụ trống. Dùng `play_clip` để chuyển từ tư thế sau IK. Gọi thẳng `player.play` dành cho lấy mẫu hoặc khi game tự quản lý chuyển tiếp.

```powershell
& $G --headless --path godot --script res://agent/motion-audit.gd -- check-before
# Sau khi chỉnh nguồn và bake lại nếu cần
& $G --headless --path godot --script res://agent/motion-audit.gd -- check-after
& $G --headless --path godot --script res://tests/contact-test.gd
& $G --path godot --resolution 480x300 --disable-vsync -- --capture library --preset wolf
& $G --path godot --resolution 960x600 --disable-vsync -- --capture everyday --preset wolf
python forge/review-motion.py check-before check-after --sheets
```

Mỗi mã kiểm định ghi đè `logs/qa/<mã>/motion.json`. Dùng mã mới. Quét bốn vóc dáng, 15 khớp, chia đều thời lượng với số khoảng bằng thời lượng nhân 60 làm tròn lên. Mỗi giá trị enter, leave, peak, rotation và loop có thứ tự mm, khớp, độ, khớp. Enter và leave đo bước 1/60 s đầu khi đổi từ 57% clip sang Idle và ngược lại. Mốc rà soát là 65 mm hoặc 35° cho chuyển tiếp, 65° giữa hai mẫu trong clip, 2 mm hoặc 1° ở biên lặp. Script trả mã khác 0 nếu có cảnh báo. Kiểm tra cả lỗi trong log. Kết quả chưa bao gồm mọi cặp chuyển tiếp.

Khi bake, [bộ chỉnh nhịp](../godot/tools/motion-refine.gd) thử nhiều phân bố thời gian trên nhóm đòn nhanh. Giữ thời lượng, tư thế ở mốc sự kiện và thứ tự khóa. Chỉ đổi nhịp nếu đỉnh tốc độ góc của chuỗi thân và tay giảm ít nhất 2%. Sau đó so kết quả cuối trên nhân vật. `review-motion.py` dùng Pillow, từ chối so hai bộ mẫu khác cấu trúc, ưu tiên clip chính và ghi `review.json`. Xem lại các thay đổi vượt 15% cộng biên 15 mm cho bước lớn nhất, 20 mm cho chuyển tiếp hoặc 5° cho góc. Không tự động duyệt mỹ thuật. Nếu có lỗi, giữ lại bản phát hành trước.

Ảnh chụp ghi vào `.build/library` và `.build/everyday`. Xác nhận REVIEW_OK và đọc index.json của lượt chạy trước khi ghép. Chỉ thêm `--sheets` khi đã chụp lại library. Mỗi clip có ba ảnh ở ba góc và pha khác nhau. Bảng tổng hợp dùng ảnh giữa. Video thử dùng JPEG ở 30 hình/giây. Chuyển động tại chỗ cần game dịch chuyển theo tốc độ tương ứng.

## Tạo lại thư viện chuẩn

Hai bản Standard của [Quaternius 1](https://quaternius.itch.io/universal-animation-library) và [Quaternius 2](https://quaternius.itch.io/universal-animation-library-2) đều có License.txt CC0 1.0. Dùng hai tệp GLB trong Unreal-Godot, bản không có hậu tố RM. Chép thành `.build/ual.glb` và `.build/ual2.glb` nếu cần tạo lại dữ liệu. Với kho đã có `forge/actions.json.gz`, bỏ qua lệnh Python.

```powershell
python forge/retarget.py .build/ual.glb .build/ual2.glb --out forge/actions.json.gz
& $G --headless --path godot --script res://tools/bake-actions.gd
& $G --headless --path godot --script res://tests/motion-test.gd
```

Bộ chuyển dùng NumPy và SciPy, quy đổi hệ trục, tư thế chữ T về tay buông và lấy mẫu 30 Hz. Bộ bake chỉ cập nhật motion.res. Đặt biến thể ở `tools/gestures.gd`, mốc ở `character/actions.gd`, xử lý sau khi phối ở `character/contacts.gd`. Chạy các kiểm tra và đóng gói theo [hướng dẫn cải tiến](improve-engine.md).

## Nhập riêng

Chỉ dùng file cục bộ tin cậy có quyền sử dụng. Kiểm tra giấy phép trước khi chia sẻ. Clip riêng có thư viện tách biệt ở `.build/local-motion.res`, thay thế mỗi lần chạy. Sao chép sang tên riêng trong game trước khi nhập lượt tiếp theo. Dùng `actor.player.add_animation_library("local",load("res://my-motion.res"))` rồi `actor.play_clip("local/Attack")` nếu clip tên Attack. Các clip chưa duyệt cần kiểm tra hướng, gốc di chuyển, tiếp đất và cầm nắm. Không tự động đưa vào gói phát hành.

- Mixamo cần một FBX có skin, T-pose nghỉ, một action, đúng tên xương Mixamo, Y lên sau khi xuất GLB. Dùng Blender nền với đường dẫn đích GLB mới. Xem [FAQ của Adobe](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html). Không kèm file Adobe trong kho.
- Kimodo dùng NPZ SOMA77 chứa soma_global_rots, soma_root_pos, soma_hip_y và fps. Thay `.build/mix.glb` bằng đường dẫn NPZ trong lệnh Python thứ hai. Tên file nên là ID đơn giản.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --disable-autoexec --python-exit-code 1 --python forge/mixamo-glb.py -- .build/mix.fbx .build/mix.glb
python forge/retarget.py .build/mix.glb --out .build/custom.json.gz
& $G --headless --path godot --script res://tools/bake-actions.gd -- "$PWD\.build\custom.json.gz"
```

## Video thử nghiệm

Quay một người toàn thân, máy cố định, chính diện, đủ sáng, không lật hình. Tối đa 60 giây và 3.600 khung. Dùng môi trường riêng có mediapipe, numpy và OpenCV. Tải [Pose Landmarker Full](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task) vào `.build/pose.task`.

```powershell
python -m venv .build/pose-env
& .build/pose-env/Scripts/python.exe -m pip install mediapipe
& .build/pose-env/Scripts/python.exe forge/video-pose.py .build/take.mp4 .build/pose.task .build/take.npz
python forge/video-rig.py .build/take.npz .build/take.json.gz
& $G --headless --path godot --script res://tools/bake-actions.gd -- "$PWD\.build\take.json.gz"
```

Dừng khi một bước lỗi. Dữ liệu đầu ra tên VideoPose dùng xem thử, gốc tại chỗ. Từ chối nếu thiếu người trên 15% khung hoặc một khớp chính bị khuất quá lâu. Phương pháp này suy ra hướng chi, làm mượt nhiễu, không tái tạo chính xác độ xoắn, ngón tay, đường đi thế giới hoặc vũ khí. Không huấn luyện model từ video.

## Chuyển động dùng chung cho Three.js

Để gắn vật có chuyển động riêng vào xương, xem [Marmor trong Three.js](three-assets.md).

`three/motion/` cho mọi nhân vật dáng người trong Three.js dùng chung một bộ chuyển động: đi, chạy, đòn đánh, niệm phép, lướt, giật mình, nhìn theo mục tiêu, chớp mắt, tóc và vải đung đưa. Rig nhận được: Aster, Biped (Bip001), Mannequin, Mixamo, Humanoid, MMD.

| Phần | Nơi sửa |
|---|---|
| Đi, chạy, ngã, phản ứng (84 clip UAL, CC0) | bake bằng `forge/three_motion.py` ra `three/motion/library.bin` |
| Đòn đánh và chiêu dựng bằng thế chính | `three/motion/combat-acts.js` |
| Tên xương của một loại rig mới | `three/motion/rig-names.js` |
| Độ cứng của tóc, váy | `three/motion/springs.js` |

```powershell
cd three
node motion/lab-server.mjs 4177 "<thư mục chứa GLB>"      # phòng xem thử, http://127.0.0.1:4177
node --test tests/motion.test.mjs tests/character.test.mjs
node motion/export.mjs "<dự án>/src/aster-motion"         # chép bản dùng sang game
```

Dự án nhận chỉ dùng bản đã chép. Muốn đổi thì sửa ở đây rồi chép lại.

```js
const motion = createMotion(await (await fetch(url)).arrayBuffer())
const animator = new Animator(model, { ...motion, stance: 'blades' })
animator.rig.sockets.R.add(weapon)   // vũ khí dọc +Z, lưỡi hướng +Y
animator.play('blades.1', { hits: [.09, .21], seconds: .36 })  // co giãn theo nhịp trúng của game
animator.freeze(.04)                 // khựng khi trúng
animator.update(dt)
```

Tạo `Animator` khi model còn ở tư thế gốc, đã đúng cỡ và nhìn về +Z. Số phần tử của `hits` phải khớp số nhát của động tác. Đường này chưa thay phần chuyển động bên Godot.
