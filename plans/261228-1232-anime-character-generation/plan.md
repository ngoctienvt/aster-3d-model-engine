---
title: "Tạo nhiều nhân vật anime trong Aster Atelier"
description: "Tạo nhân vật anime từ ảnh hoặc mô tả, xuất GLB chạy trong Three.js và giữ đường kiểm tra Godot 4.8."
status: in-progress
priority: P1
tags: [anime, character, threejs, godot]
created: 2026-12-28
---

# Tạo nhiều nhân vật anime trong Aster Atelier

**Phạm vi ngày 28/12/2026 đến hết nấc 1.5.** Ưu tiên nhân vật dùng trong RPG Three.js. Giữ Godot 4.8 để đối chứng. [Bằng chứng từ bản 80 xương](../reports/review-261228-1232-anime-humanoid.md) · [So sánh ba cách nhập](../../results/shore-audit-1228/input-comparison.png) · [Phiếu bàn giao nấc 1.5](../reports/anime-261228-step15-character-generation.md)

- [x] Dùng chung bộ sinh Python và công thức. Đóng gói một GLB mỗi phương án với một bộ xương, biểu cảm, dữ liệu bóng mặt, mái và vật liệu. Nạp độc lập bằng GLTFLoader, kiểm tra chuyển động, xem thử trên web và đo ảnh ngay trong Three.js. (`forge/three_glb.py`, `three/character.js`, `three/review.mjs`, `three/preview.mjs`, `three/check-viewer.mjs` đạt 5/5 `VIEWER_OK`.)
- [x] Dùng repo Three.js làm mốc kỹ thuật và mỹ thuật. Chỉ đưa tài nguyên gốc Aster hoặc tài nguyên có quyền sử dụng vào đầu ra RPG. Không chuyển hệ gameplay, viết kỹ năng hay mở rộng sang nấc 2. ([Đo phạm vi 7 danh tính + 3 ảnh ngoài repo](../../results/step15-benchmark/template-range-and-cues.json).)

- [x] Đo lại grip, chuyển clip, ảnh ẩn tên và che mắt [trước sửa](../../results/anime-generation-1301/before/).
- [x] Sửa nguồn điều khiển từng khớp, nhập GLB và kiểm tra trên clip thật. [Tám bộ test và log nhập](../../logs/anime-generation-1301/) · [Ca chuyển nguồn trên 84 clip](../../logs/anime-generation-1301/limb-after.txt). Mixamo và Godot dùng bản sao đổi tên xương, UAL dùng hai GLB gốc.
- [x] Hoàn thiện vòng ảnh/mô tả → dấu hiệu → ba phương án → khóa và chỉnh từng vùng → kiểm tra lại. ([Số liệu 15 ca](../../results/step15-benchmark/step15-metrics.json) · [Tổng quan ảnh](../../results/step15-benchmark/authoring-overview.png) · [Khóa & sửa cục bộ](../../results/step15-benchmark/revision-and-lighting.png).)
- [ ] Nghiệm thu độc lập sau [kiểm tra lại](../reports/review-261228-1922-three-step15.md). Giữ bộ ảnh cũ để hiệu chỉnh và kiểm tra hồi quy. Hai tiêu chí nhận diện và hoàn thiện đang chờ người chấm.

### Sửa độ giống khuôn mặt trong Three.js

- [x] Đối chiếu ba ca cũ bằng cùng ảnh, seed và góc máy. [Trước và sau](../../.build/character-1301/portrait-final/comparison.png) · [Biểu cảm](../../.build/character-1301/portrait-final/angles.png).
- [x] Sửa bộ khớp và lưới ở nguồn. Kiểm tra khóa, nạp lại GLB, đổi tóc, khép mí và phương án ở góc chơi. [Báo cáo](../reports/review-261229-0019-three-portrait.md).
- [x] Đóng băng mã và danh mục trước bộ thử mới. Đã dựng [hai lượt ghép cặp cùng danh tính](../../.build/character-1301/portrait-final/match.png) và ghi [số đo](../../.build/character-1301/portrait-final/review.json).
- [ ] Người chấm ghép hai lượt, nêu dấu hiệu và duyệt mức hoàn thiện theo vùng. Ca toàn thân chibi còn sai tỷ lệ và trâm. Chưa có kết luận đạt mỹ thuật.

Mục tiêu là từ một ảnh hoặc mô tả, tạo được nhân vật anime 3D có nét riêng dù chưa có preset. Người dùng chọn và khóa những đặc điểm quan trọng, thay đồ rồi nhận scene có thể kiểm tra ngay trong game. Giữ bốn nấc ban đầu và thêm **nấc 1.5 về tạo hình**. Các ngưỡng mới là đề xuất cho bản thử.

## Trình tự

| Nấc | Việc nên làm | Dấu hiệu có thể đi tiếp |
|---|---|---|
| 1 · Hoàn tất rig | Giữ rig 80 xương. Xử lý từng tay, xung đột với Grip và tên xương GLB. | Qua cả clip sẵn có và các ca nhập mới bên dưới. |
| 1.5 · Tạo hình | Phân tích nét riêng, khớp mặt, sinh lưới và vật liệu mới, tự so ảnh và sửa. | Nhận ra đúng nhân vật từ ảnh chưa có preset, giữ nét khi đổi đồ và đạt mức hoàn thiện đã duyệt. |
| 2 · Diễn xuất | Look-at, chớp mắt, biểu cảm theo clip, chuyển tư thế ngón. Sau đó thêm spring bone có va chạm. | Đọc được ánh mắt ở cả hai góc hội thoại. Không giật khi chuyển clip hoặc đổi đồ. |
| 3 · Vật liệu và LOD | Phân biệt chất liệu, bảo vệ đường viền khi giảm lưới, đo chi phí cả khung hình. | Người duyệt chấp nhận hình ở khoảng cách chơi, đạt ngân sách của cảnh đích. |
| 4 · Thư viện chuyển động | Tách phong cách khỏi danh tính nhân vật. Thử cùng hành động trên nhiều dáng người. | Một công thức đổi phong cách mà vẫn giữ tiếp đất, cầm nắm và biểu cảm. |

Bản Three.js của nấc 2 (nhìn theo, chớp mắt, lò xo chưa có va chạm) và nấc 4 (một chuyển động cho nhiều dáng người) đã có trong `three/motion/`. Xem `plans/reports/motion-261228-three-motion-runtime.md`. Phần Godot chưa làm.

## 1 · Khép các lỗi còn hở trước khi thêm chuyển động

- [Bộ giải tay](../../godot/character/humanoid.gd) cần chọn nguồn điều khiển cho **từng tay, từng đốt**. Khi Grip đang giữ cán, triệt tiêu phần gập do xương trên đúng tay đó hoặc dùng riêng tư thế cầm đã hiệu chỉnh. Khi tay rảnh, giữ track có dữ liệu và chỉ bổ sung phần thiếu. Chuyển mềm giữa các nguồn.
- Thử cùng một `Idle_Loop` với đủ track, chỉ phải, chỉ trái, không track. Lặp khi gắn kiếm, khiên, cốc và khi thả. Theo dõi thay đổi góc qua từng frame của `Idle → Guard → Idle`. Thử một bên mũi chân có track, bên còn lại dùng bộ giải.
- [Bộ nhập](../../forge/retarget.py) cần nhận diện trọn bộ tên UAL, Mixamo, Godot Humanoid và báo xương thiếu trước khi chuyển. Kiểm tra tư thế nghỉ, trục, chiều cao và tiếp đất sau khi áp dụng. Dùng GLB thực có quyền sử dụng. Thử riêng quy trình chuyển FBX/BVH khi cần hỗ trợ chúng.
- Chạy lại 8 bộ test, kiểm tra clip cũ và mới trên nhân vật tay trần, áo dài tay và giày cứng. Chỉ cho giày mềm dùng trọng số mũi chân khi cần.

## 1.5 · Tạo nhân vật có nét riêng từ một ảnh

**Kết quả cần đạt.** Với một ảnh anime chưa có trong thư viện, người dùng nhận ba phương án 3D giữ cùng những nét đã thấy. Chỉ thay đổi phần chưa rõ hoặc các chi tiết được phép sáng tạo. Cho phép chọn, khóa từng vùng và làm lại riêng phần chưa ưng. Một ảnh chỉ cho biết một số góc, nên ghi rõ cách suy ra phần khuất và cho phép thay bằng ảnh bổ sung.

**Hai tiêu chí duyệt độc lập.** Dùng ảnh đầu vào để đánh giá độ đúng nhân vật. Dùng [bản Shorekeeper trong Aster](../../results/shore-audit-1228/final/portrait.png) và [ảnh toàn thân](../../results/shore-audit-1228/outfit.png) để đối chiếu mức độ hoàn thiện của mắt, tóc, đường viền, nếp vải và phụ kiện. Mỗi nhân vật giữ tỷ lệ, bảng màu và ngôn ngữ tạo hình của riêng mình.

### Năm năng lực cần bổ sung

1. **Phân tích nét riêng.** Trước khi ghép đồ, xác định góc máy, phạm vi ảnh, các vùng bị che và độ chắc chắn. Lưu trong `brief.md` ba dấu hiệu người xem có thể nhận ra, chẳng hạn mí ngoài hơi rũ, mái lệch thành hai tầng và khóa áo hình quạt. Đánh dấu từng đặc điểm là quan sát được, người dùng yêu cầu hoặc suy đoán. Với ảnh chân dung, kể cả chế độ `flat`, để trống vũ khí ngoài khung và ghi rõ phần trang phục tự đề xuất. Đối chiếu [bộ nhận ảnh](../../godot/agent/recognise.gd) với `image_labels` và các mảnh thực sự có trong `--catalog`.
2. **Tự điêu khắc khuôn mặt.** Ước lượng hướng đầu, biểu cảm và phối cảnh trước khi khớp tỷ lệ. Đưa [đầu mẫu](../../forge/anime.py) về nét trung tính rồi khớp từng vùng mắt, mí và mi, sống mũi, môi, gò má, hàm, cằm và chiều sâu. Khóa vùng đã duyệt. Bảo toàn vòng cạnh quanh mắt và miệng, thứ tự đỉnh, UV, pháp tuyến, trọng số và blend shape. Thêm morph hiệu chỉnh khi nhắm mắt, cười hoặc há miệng làm biến dạng mặt. Chỉ tách đầu mẫu mới khi hình dáng vượt phạm vi biến đổi an toàn.
3. **Sinh hình học độc bản.** Phân loại từng mảnh thành dùng được, cần chỉnh phom hoặc cần dựng mới. Với phần thiếu, tạo lọn tóc theo đường dẫn, lớp áo và váy theo đường cắt, độ rủ và nếp gấp, phụ kiện theo đường bao và độ dày. Dựng thử từng mảnh từ tham số, kiểm tra hình bóng trước khi làm UV, gắn xương và ghép vào slot. Dùng [tóc](../../forge/mist.py), [mũ](../../forge/tide_veil.py) và [váy](../../forge/tide_gown.py) làm ví dụ kỹ thuật. Khi bộ sinh chưa diễn đạt được hình dạng, báo rõ phần cần thiết kế riêng, giữ nguyên yêu cầu gốc và ghi nhận mức can thiệp thủ công.
4. **Mỹ thuật vật liệu theo từng nhân vật.** Tách shader dùng chung khỏi dữ liệu riêng gồm hoa văn, màu chuyển trên tóc, cấu trúc tròng mắt, mặt nạ phản sáng, bóng mặt và bóng mái. Tạo lại [bản đồ SDF](../../forge/anime_maps.py) khi đổi phom mặt hoặc mái có ảnh hưởng đến bóng. Kiểm tra trong [shader mặt](../../godot/character/anime.gdshader) và [shader tóc](../../godot/character/anime-hair.gdshader) dưới ba hướng sáng. Lưu phiên bản bản đồ cùng công thức. Nấc 3 tối ưu cách đóng gói và chi phí hiển thị.
5. **Tự đánh giá và chỉnh sửa.** Dựng ảnh Godot cùng camera với ảnh đầu vào, thêm chính diện, ±35°, ±60°, nghiêng, ngước nhẹ, sau lưng và cỡ chơi. Ở góc có tham chiếu, đo sai lệch mốc mặt theo khoảng cách hai mắt khi thấy rõ cả hai, so đường bao tóc và vị trí phụ kiện. Ở góc khuất, kiểm tra độ liền khối, xuyên đồ và biến dạng. Mỗi lượt ghi vùng lỗi, nguyên nhân, tham số đã đổi và ảnh trước/sau. Dùng [ảnh kiểm chứng](../../godot/agent/proof.gd) và [so sánh ảnh](../../godot/agent/compare.gd) để khoanh vùng thay đổi. Duyệt riêng độ giống và tính thẩm mỹ.

### Giữ nét riêng khi thay đồ và sinh hàng loạt

- **Dùng chung** bộ xương, cấu trúc topology, bộ sinh, shader, vật lý, thư viện chuyển động và công cụ kiểm tra. **Lưu riêng** hình dáng mặt và người, mi và tròng mắt, lọn tóc, phom đồ, họa tiết, phụ kiện, thần thái và phong cách chuyển động. Tách biểu cảm nhất thời khỏi khuôn mặt gốc. Ghi seed, phiên bản tài nguyên và các vùng đã khóa trong [công thức](../../godot/agent/recipe.gd).
- **Khớp trang phục** theo mốc trán, thái dương, gáy, vai, ngực, hông và cổ tay. Khai báo lớp trong, ngoài, vùng được che và khoảng hở cần bảo vệ. Chỉnh hình học mép mũ và lọn tóc trước. Giới hạn hiệu ứng xuyên tóc ở vùng mái được duyệt. Khi mảnh không vừa, nêu vị trí xung đột và gợi ý chỉnh phom hoặc thay mảnh.
- **Tách phần riêng khỏi lõi** theo [lộ trình nhân vật](../261225-2104-tu-khop-va-hoan-thien/characters.md). Giữ thiết kế trong `characters/<ten>/`, tách cách dựng thành bộ sinh chung khi nhân vật thứ hai cần tới. Không rẽ nhánh theo tên nhân vật trong lõi. Mỗi sửa đổi dùng chung phải thử lại trên mẫu khác và mẫu cũ đã duyệt.
- **Giới hạn vòng sửa** ở tối đa bốn lượt theo [kế hoạch tự khớp](../261225-2104-tu-khop-va-hoan-thien/plan.md). Mỗi lượt sửa một nhóm lỗi, giữ bản tốt nhất còn thỏa các khóa và kiểm tra kỹ thuật. Dừng khi đạt, khi không còn cải thiện hoặc khi cần thêm thông tin. Trả bản tốt nhất kèm phần còn lệch, phần suy đoán và vùng cần người làm mỹ thuật duyệt.

### Bộ đối chiếu Three.js cho nấc 1.5 và 3

Dùng [danh sách ở bản 9fbe00ebf164](https://github.com/ZaneAtega/Three-js-Anime-Shader/blob/9fbe00ebf16449e38cf55a1db37dca3fb1b2c879/README.md) và [cấu hình vật liệu](https://github.com/ZaneAtega/Three-js-Anime-Shader/blob/9fbe00ebf16449e38cf55a1db37dca3fb1b2c879/src/config/chars.js) làm mốc quan sát. Có **7 danh tính trong 10 FBX nhân vật**. Bốn bản Denia cùng một danh tính. Mỗi tệp có một đối tượng hình học kiểu Mesh. Số nút `LimbNode` thay đổi từ 365 đến 1.112, riêng Shorekeeper là 365. Số nút không cho biết phần da nào bị lược bỏ.

**Phạm vi.** Dùng ảnh được phép sử dụng để đối chiếu cục bộ. Chỉ ghi đặc điểm, số đo, nguồn, góc máy và điều kiện ánh sáng trong phiếu thử. Không tách hoặc đưa mesh, texture, rig, animation hay ảnh tham chiếu của repo vào tài nguyên phát hành của Aster. Hình học và vật liệu mới do Aster tự dựng.

| Nhóm tạo hình cần thử | Mẫu dùng khi chỉnh | Mẫu giữ lại để thử mù | Đặc điểm cần quan sát |
|---|---|---|---|
| Mặt sắc, đường nét rõ | Augusta | Galbrena | Góc hàm, cằm, độ xếch mắt, khoảng cách mày và mí |
| Mặt thanh, ánh nhìn dịu | Shorekeeper | Iuno | Cung mí, gò má, độ thuôn của hàm, khóe miệng |
| Nét tròn, biểu cảm linh hoạt | Anna, Denia | Aemeath | Độ mở mắt, tỷ lệ tròng, bề rộng má và miệng |

**Phân nhóm trên là giả thuyết mỹ thuật.** Xác nhận bằng ảnh trước khi gắn nhãn. Tách theo danh tính trước khi điều chỉnh. Toàn bộ góc chụp và trang phục của một người luôn ở cùng nhóm. Shorekeeper đã có preset nên chỉ dùng làm đối chứng. Nếu một mẫu thử mù đã được dùng để chỉnh tham số, chuyển mẫu đó sang nhóm hiệu chỉnh và chọn mẫu chưa xem khác để nghiệm thu.

1. **Đo phạm vi đầu mẫu.** Ưu tiên ảnh trung tính ở 0°, ±35° và nghiêng nếu có. Ghi rõ góc thiếu. Căn tỷ lệ và góc nhìn trước khi thử `Jaw`, `Chin`, `Cheeks`, `Eyes`, `EyeTilt`, `Almond`, `Brows`, `Mouth`. Theo [giới hạn thật](../../godot/character/stature.gd), `Almond` chạy từ 0 đến 1, bảy trường còn lại từ −1 đến 1. [Preset Shorekeeper](../../godot/character/slots.gd) đã có `Jaw = −1` và `Almond = 1`. Với mỗi ảnh, lưu cấu hình tốt nhất, tham số chạm biên, vùng còn sai và kết luận khớp được, thiếu khả năng tạo hình hoặc thiếu góc tham chiếu. Chỉ thêm morph hiệu chỉnh nếu sai lệch vẫn còn sau khi loại ảnh hưởng của góc máy, biểu cảm, tóc và mũ. Kiểm tra lại mí, môi và nhân vật cũ.
2. **Thử giữ nhận diện với Denia.** Dùng bốn biến thể Default Outfit, Breakdown Form, Solar5 Outfit và White Dress để quan sát phần nào đổi, phần nào giữ. Với Aster, khóa cùng một gương mặt gốc rồi thay bốn tổ hợp đồ do Aster tự dựng. So mốc mắt, hàm và miệng sau khi trả về tư thế trung tính. Chấm khả năng giữ mặt riêng với khả năng phân biệt trang phục. Chỉ tính một danh tính khi tổng hợp.
3. **Kiểm tra `--image` không gợi ý.** Đóng băng bộ sinh và nhãn trước lượt thử. Dùng tên tệp ẩn danh, mỗi lần chỉ truyền một ảnh. Tách ca chân dung và toàn thân khi có. Các góc khác chỉ dùng để chấm sau khi sinh. Ghi kết quả đầu tiên và sau hiệu chỉnh cho loại đầu `anime`, tông màu, kiểu tóc, phom đồ và phụ kiện nhìn thấy. Đếm cả lỗi rơi về `head`, tự thêm vũ khí, bỏ sót chi tiết hoặc gán chắc chắn cho vùng khuất. Tách lỗi nhận diện khỏi trường hợp chưa có bộ sinh. Báo số ca đạt trên số ca quan sát được theo từng nhóm. Giữ thêm ảnh ngoài repo để kiểm tra khả năng áp dụng với nguồn hình khác.

### Bản thử đầu tiên

| Ca | Cách đánh giá |
|---|---|
| Ảnh chân dung đã có | Chạy lại ảnh gốc. Kiểm tra đúng loại đầu, tông tóc, mắt, mũ và không thêm vật cầm ngoài khung. Không dùng tên file để đoán. |
| Ba mẫu đối chứng | Shorekeeper, Yên và Mai. Giữ cùng tóc bob rồi đổi sang tóc mái và mũ. So ở 0°, ±35°, ±60° và khi chớp, cười, nói. |
| Che mắt ở góc hội thoại | Với kiểu để lộ cả hai mắt, thử ngưỡng cảnh báo dưới 60% diện tích mắt so với cùng góc khi ẩn tóc và mũ ở ±35°. Xem riêng đồng tử gần camera và duyệt bằng mắt. Kiểu che mắt chủ đích có quy tắc riêng. |
| Ảnh mới chưa có preset | Dùng ít nhất hai ảnh anime có quyền sử dụng, từng ảnh chạy độc lập, ẩn tên và không truyền preset. Chọn một ảnh cận mặt và một ảnh thấy trọn trang phục. Ghi ba dấu hiệu từ từng ảnh trước khi sinh. Giữ ca thử tách khỏi mẫu dùng để xây bộ sinh. |
| Nhận ra đúng nhân vật | Trộn thứ tự bản dựng và ảnh nguồn, ẩn tên. Người duyệt ghép đúng từng cặp và tự nêu ít nhất 2 trong 3 dấu hiệu đã ghi. Lặp với cùng tóc, màu mắt và ánh sáng để kiểm riêng hình dáng mặt. Ở lượt này, chỉ chấm những nét mặt còn thấy sau khi bỏ phụ kiện. Ghi trường hợp thiếu dữ liệu thay vì tự kết luận đúng. |
| Chi tiết chưa có trong kho | Chọn ảnh có ít nhất một chi tiết nhận diện bị thiếu trong danh mục. So danh mục trước và sau, kiểm lưới mới, UV, trọng số, hình bóng và chuyển động. Ghi riêng phần tự sinh, phần dựng tay. Đổi màu hoặc phóng to mảnh cũ không tính là tạo hình mới. |
| Giữ nét đã khóa | Thay ba kiểu tóc và hai bộ đồ trên cùng khuôn mặt, đổi biểu cảm rồi trả về trung tính. Lưu và nạp lại scene. So thông số đã khóa, mốc mặt và ảnh cùng góc. Phải giữ nguyên các lựa chọn đã khóa. |
| Độ hoàn thiện | So riêng mặt, tóc, trang phục và vật liệu với mốc Shorekeeper ở cùng kích thước hiển thị, ánh sáng và tư thế. Người duyệt ghi đạt, cần sửa hoặc chưa thấy cho từng vùng. Không bù lỗi nhận diện bằng điểm chất liệu hay điểm hiệu năng. |
| Mô tả chưa có preset | Hai mô tả mới, chẳng hạn người dẫn đường tóc ngắn, áo khoác bất đối xứng và pháp sư tóc tết có dải vải dài. Không thêm nhánh nhận diện theo tên. Ghi số lần chỉnh tay, thời gian từ đầu vào tới scene được duyệt và tỷ lệ phương án dùng được ngay. |
| Độ ổn định | Sau khi các mẫu chính đạt, chạy lô 20 seed cố định cộng ca biên chiều cao, vai, hàm và khoảng cách mắt. Đánh dấu trường hợp xuyên đồ, mất mí, lệch khớp hoặc khó nhận diện. So sánh lại cùng seed sau mỗi sửa đổi. |

Đo riêng thời gian tới bản duyệt, số lần chỉnh tay, số lượt tự sửa và tỷ lệ nhân vật đạt cả hai tiêu chí ngay lần đầu. Tách kết quả nhập ảnh mới, nhập mô tả và gọi preset. Báo cả ca thất bại. Nếu người dựng phải viết thêm mã riêng, ghi rõ công đoạn đó khi đánh giá mức độ tự động hóa.

## 2–4 · Mở rộng sau khi hình dáng đã ổn

- **Diễn xuất.** Cho mắt dẫn hướng, đầu theo sau với giới hạn và giảm chấn. Tách chớp, ánh nhìn, cảm xúc và khẩu hình khỏi mặt gốc. Đồng bộ bằng mốc trong clip. Đo lại độ che mắt khi nhìn ngang. Trước khi viết bộ giải vật lý, kiểm tra từng lọn và tà váy có đỉnh thực sự chịu ảnh hưởng của chuỗi xương nào. Thử va chạm vai, thân và đùi ở 30/60/120 FPS, khi chạy, dừng, dịch chuyển tức thời và đổi đồ.
- **Vật liệu.** So sánh ba hướng sáng trên da, tóc, vải, bạc và đá. Tách phản sáng kim loại khỏi nếp vải. Dùng atlas và bản đồ ID cho chi tiết dùng chung, normal cho chi tiết nông, alpha có kiểm soát cho ren. Giữ hình học ở viền mũ, mí và phom váy. Kiểm tra rung viền, bóng mũ và chuyển LOD.
- **Hiệu năng.** Thử 35–55 nghìn tam giác ở LOD chơi nếu đạt chi tiết mong muốn. Giữ LOD cận riêng. So cùng cảnh, độ phân giải, ánh sáng, 1 và 12 nhân vật. Đo p95 thời gian khung hình, GPU, số lệnh vẽ, bộ nhớ và mức thay đổi hình. Thử gộp bề mặt vật liệu tương thích sau khi chốt đồ, vẫn giữ công thức chỉnh sửa. Chốt trên phần cứng đích, có bóng đổ, bối cảnh và hiệu ứng thật.
- **Chuyển động.** Duyệt một bộ ngắn đứng, đi, chạy, quay, thi triển và trúng đòn trên hai tính cách trước khi mở rộng thư viện. Đo trượt chân trong pha chịu lực, bàn tay so với cán, chuyển động phụ và độ liên tục khi đổi clip. Thử một nhân vật khác mỗi khi sửa quy tắc dùng chung.

### Danh mục phom đồ và vật liệu cần thử ở nấc 3

Đối chiếu với danh mục thực tế của Aster trước khi bổ sung mảnh. Nấc 1.5 dựng phom và độ vừa. Nấc 3 xử lý bề mặt, ánh sáng và chi phí. Các ưu tiên dưới đây chỉ dùng khi nhận ra đặc điểm đó trong ảnh đã duyệt.

| Gợi ý từ mẫu | Phom hoặc vật liệu cần hỗ trợ | Ca kiểm tra trên thiết kế riêng của Aster |
|---|---|---|
| Anna | Mũ vành, lớp cắt alpha | Xoay đầu, đổi tóc, nhìn từ dưới và kiểm tra vành che mắt, răng cưa khi lùi camera. |
| Augusta | Áo khoác, giáp vai, kim loại trên vải | Nâng tay và vung kiếm. Kiểm tra vai xuyên giáp, nếp áo và độ tách phản sáng kim loại. |
| Galbrena, Denia | Đồ ôm, áo khoác ngắn, nhiều lớp | Đổi tỷ lệ thân, đi và ngồi. Kiểm tra hở da, xuyên lớp, nếp kéo và độ ổn định của hoa văn. |
| Denia và các mẫu có chi tiết tương ứng | Lông, ren, lớp trong suốt | Thử nền sáng và tối, ánh sáng ngược, thứ tự hiển thị lớp, viền và chuyển LOD. |
| Shorekeeper | Mũ trùm, tóc mái, vải rủ và trang sức | So lại [độ che mắt theo góc](../../results/shore-audit-1228/eye-visibility.png) và phản sáng trên da, vải, kim loại. |

**Trình tự thử.** Với mẫu giữ lại, chốt kết quả thử mù trước khi dùng ảnh đó để thiết kế mảnh hoặc chỉnh shader. Lưu ảnh trước/sau, số lệnh vẽ và thời gian GPU. Ưu tiên chi tiết cải thiện hình bóng hoặc dễ thấy trong gameplay.

## Điều kiện bàn giao

Xuất scene, công thức có phiên bản, tài nguyên phù hợp, ảnh và báo cáo của đúng lượt chạy. Mở lại trong dự án Godot sạch. Chặn lỗi kỹ thuật lặp lại bằng kiểm thử. Duyệt nhận diện, đường nét, chuyển động và chất liệu riêng với người phụ trách mỹ thuật. Chỉ đánh giá mục tiêu AAA sau khi có cả duyệt mỹ thuật và kết quả trên máy đích.

**Chưa chốt** — nền tảng tối thiểu, số nhân vật đồng thời trong gameplay và ngân sách khung hình của game đích.
