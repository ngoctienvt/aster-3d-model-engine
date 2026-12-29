# Cải tiến engine qua từng nhân vật

Một nhân vật mẫu tốt phải giúp agent tiếp theo tạo được nhân vật khác tốt hơn. Tìm trong [báo cáo đã có](../plans/reports/) theo tên bộ phận hoặc triệu chứng, rồi thử lại bằng [vòng chạy nhỏ](agent-guide.md). Chỉ sửa engine khi có bằng chứng thiếu khả năng hoặc một lỗi có thể lặp lại. Tôn trọng yêu cầu chỉ xem, phân tích hoặc không sửa mã của người dùng.

## Quyết định cần sửa ở đâu

| Dấu hiệu | Nơi kiểm tra đầu tiên | Bằng chứng cần có |
|---|---|---|
| Gõ đúng ý nhưng nhận sai đồ hoặc màu | [Bộ đọc mô tả](../godot/agent/describe.gd), [hình thể](../godot/agent/person.gd), [công thức](../godot/agent/recipe.gd) | Cặp câu có và không có đặc điểm. So sánh `report.input` với ý định, gồm trường hợp bỏ hoặc phủ định. |
| Chỉ sai ở ảnh | [Đọc ảnh](../godot/agent/vision.gd), [nhận dạng](../godot/agent/recognise.gd), [dữ liệu huấn luyện](../godot/tools/dataset.gd), [huấn luyện](../forge/train.py) | Giữ ảnh đối chứng tách khỏi ảnh dùng chỉnh mô hình. Kiểm tra cả trường hợp dễ nhầm. Không suy rộng độ chính xác từ ảnh studio sang ảnh ngoài đời. |
| Hình dáng sai ở mọi ánh sáng | [Bộ sinh](../forge/build.py), [hình học](../forge/shape.py), [biến dạng](../forge/morph.py), [khuôn mặt](../forge/sculpt.py) | Cùng máy quay, cùng tư thế, xem trước, nghiêng, sau. Thử ít nhất một biến thể khác dùng chung quy tắc. |
| Vai áo xuyên, tay rời cán, chân nổi | [Khớp và trọng số](../forge/rig.py), [cách cầm](../forge/grasp.py), [tầm vóc](../godot/character/stature.gd), [hoạt ảnh](../godot/tools/motion.gd), [chuyển động phụ](../godot/character/dynamics.gd) | Cố định clip và thời điểm dễ lỗi. Đo chuyển động sau biến dạng. Thử đổi món, cực trị kích thước và quay người. |
| Trông như nhựa, ánh sáng dính lên mặt, mắt thiếu chiều sâu | [Bề mặt](../godot/character/toon.gdshader), [vật liệu](../godot/character/paint.gd), [đèn](../godot/studio/stage.gd) | Giữ nguyên mesh. Thử ánh sáng dịu, xiên và ngược. Xem cả ở khoảng cách chơi. Kiểm tra UV, hướng pháp tuyến và phản xạ trước khi đổi màu toàn cảnh. |
| Trong studio đẹp, vào dự án khác bị lỗi | [Bộ xuất](../godot/agent/exporter.gd), [gói độc lập](../forge/make-kit.py), [phép thử dự án sạch](../godot/tests/kit-test.gd) | Scene do bản phát hành sinh, mở trong dự án mới chỉ có thư mục nhân vật. Kiểm tra vật liệu, animation, thay đồ và ngoại hình. |
| Phải xem lại ảnh cũ hoặc QA chọn sai góc | [Điều phối QA](../godot/agent/quality.gd), [bộ nhớ đệm](../godot/agent/compare.gd), [góc chụp](../godot/agent/proof.gd), [bài kiểm thử](../godot/tests/qa-test.gd) | Cùng mã QA, chạy lần đầu, lặp lại, đổi một đặc điểm rồi thử dữ liệu cũ. Đối chiếu vùng, số ảnh và số pixel. Khi thêm shader hoặc tham số, kiểm tra bộ nhớ đệm có theo dõi thay đổi đó. |

## Một vòng cải tiến có thể kiểm chứng

1. **Chốt mục tiêu nhìn thấy được.** Ghi loại model, tuổi, chiều cao, món rời cần thay, góc máy chơi, mức máy đích và yếu tố phải giữ nguyên. Khi có video, xem trực tiếp ít nhất hình toàn thân và cận cảnh có liên quan. Ghi mốc giây đã xem. Nếu chỉ đọc phụ đề, nói rõ chưa có căn cứ so sánh hình ảnh.
2. **Lưu mốc ban đầu.** Giữ một bản công thức, ảnh Godot, số đo và phiên bản. Không ghi đè bằng lần chạy tiếp. Dùng cùng góc, ánh sáng, tỉ lệ, tư thế và seed cho phép so sánh. Chọn lỗi có tác động lớn nhất ở khoảng cách sử dụng.
3. **Phân loại.** Nếu chỉ là lựa chọn cá nhân, chỉnh công thức. Nếu cả một nhóm nhân vật gặp lỗi, sửa quy tắc chung. Nếu thiếu cấu trúc, thêm bộ phận hoặc bộ sinh có tham số. Không rẽ nhánh theo tên kết quả, đường dẫn ảnh hoặc mã QA để làm riêng một ảnh cho đẹp.
4. **Tái hiện trước khi sửa.** Viết phép thử thất bại đúng nguyên nhân khi đo được. Với lỗi mỹ thuật, lưu cặp góc nhìn, mô tả điểm chưa đạt và phương án kiểm tra bằng mắt. Mỗi lượt chỉ đổi một nhóm yếu tố để biết điều gì tạo ra khác biệt.
5. **Kiểm chứng sau sửa.** Chạy đúng ca lỗi, một đối chứng dùng cùng quy tắc và một ca cũ có nguy cơ bị ảnh hưởng. So lại ảnh và số đo. Không giảm ngưỡng hoặc giấu lỗi để qua bài kiểm tra. Giữ kết quả tốt nhất có bằng chứng. Không tự ghi đè tệp do người dùng tạo.
6. **Để lại kiến thức.** Lỗi đã sửa cần có quy tắc, tài nguyên hoặc kiểm thử tái dùng được. Với lỗi chưa giải quyết, ghi vào phiếu bàn giao dưới đây. Đổi hướng dẫn khi thay đổi cách dùng. Cập nhật bản phát hành nếu bàn giao các tệp đó.

Ví dụ, thay đổi màu mắt của một con sói thuộc về công thức. Mí nhắm sai ở mọi sói thuộc về biến dạng mắt trong [wolf.py](../forge/wolf.py). Nếu mắt người cũng bị, kiểm tra cách truyền trọng số trong [wardrobe.gd](../godot/character/wardrobe.gd) trước khi chỉnh riêng từng đầu.

## Tiêu chí hướng tới AAA

Dùng từng hàng như một câu hỏi độc lập. Ghi **đạt**, **chưa đạt** hoặc **chưa kiểm tra** kèm bằng chứng và điều kiện xem. Lỗi lộ rõ ở khoảng cách chơi, chuyển động hỏng hoặc scene không tải được là lý do chưa thể đưa vào sản xuất. Không cộng trung bình để che lỗi lớn.

| Hạng mục | Phép đánh giá |
|---|---|
| Ngôn ngữ tạo hình | Hình bóng có nhận ra ngay ở cỡ chơi không? Tỷ lệ đầu, vai, thân, tay và chân có cùng ngôn ngữ thiết kế không? So cả mặt trước, nghiêng và sau với tham chiếu được phép dùng. |
| Mặt và biểu cảm | Xem chính diện, ba phần tư, nghiêng và nhắm mắt. Kiểm tra chiều sâu hốc mắt, đồng tử, mí, miệng và mõm khi đổi biểu cảm. |
| Tóc, lông và vật liệu | Có hướng mọc và phân nhóm lớn nhỏ hợp lý không? Vải, da thuộc, kim loại, mắt và lông có phản xạ khác nhau không? Tìm đường nối, chi tiết lặp, nhiễu, bề mặt cháy sáng và viền răng cưa. |
| Lưới, UV và độ chi tiết | Kiểm tra lưới ở khớp, cạnh hở ngoài ý muốn, mặt trùng, UV kéo giãn, vùng bị che, pháp tuyến và LOD. Một tấm khăn một lớp có mép hở là chủ đích. Chỉ tuyên bố đã có atlas, PBR hoặc bản đồ bake khi kiểm tra được dữ liệu đó. |
| Mặc đồ và hoạt ảnh | Thử đổi từng món khi đang đi, chào, xoay và dừng. Xem tay bám cán, tiếp đất, chân trượt, xuyên đồ, rung đuôi, khăn xuyên lưng. Thử cả dáng khác, chiều cao biên và tổ hợp nhiều lớp. |
| Dùng trong game | Thử trong dự án sạch trên máy đích. Ghi GPU, độ phân giải, số nhân vật, thời gian khung hình, draw call và LOD. So với ngân sách dự án. Không tự đặt một số tam giác hay FPS chung cho mọi game. |
| Duyệt cuối | Xem trực tiếp ảnh lớn và chuyển động trong Godot. Nêu rõ phần nào đã khớp và phần nào còn lệch. Khi chưa có người phụ trách mỹ thuật duyệt hoặc thiếu phép thử, ghi rõ đây là mẫu thử. |

## Sửa bộ sinh và kiểm tra

Làm việc ở thư mục gốc. Khởi tạo `$G` theo [hướng dẫn agent](agent-guide.md). Bộ dựng trên máy phát triển dùng Python 3.11, NumPy, SciPy và Numba cho [bóng tiếp xúc](../forge/occlusion.py). Kiểm tra môi trường bằng `python -c "import numpy, scipy, numba"`. Xem từng script trước khi chạy các tác vụ huấn luyện, xử lý ảnh hoặc đóng gói. Không cần Python khi chỉ dùng scene đã dựng.

**Khi thêm một mảnh.** Đăng ký bộ sinh ở [build.py](../forge/build.py) và khai báo đúng loại biến dạng ở [morph.py](../forge/morph.py). Giữ hệ tọa độ và thứ tự xương. Mảnh cứng bám xương phù hợp, mảnh mềm dùng trọng số liên tục. Đồng bộ danh mục và cách chọn ở [slots.gd](../godot/character/slots.gd), bộ đọc mô tả và [giao diện](../godot/studio/customize.gd). Kiểm tra cấu hình cũ qua `Slots.complete`. Thêm loại vật liệu ở cuối danh sách nếu shader đang dùng số thứ tự. Không tự đổi thứ tự nhãn đã huấn luyện. Thêm mẫu trong catalog chưa đủ để bộ nhận dạng ảnh biết mẫu đó.

**Làm nhẹ và thêm vân cho một món đồ (thử nghiệm).** `python props/finish/piece.py cuirass` tạo lưới nhẹ và ảnh bề mặt trong `props/out/pieces/`, không đụng tài nguyên đã giao. `python props/tests/check_piece.py cuirass` đo chuyển động và đường viền. `& $G --path godot --script res://tools/piece.gd -- cuirass` chụp trước và sau. Chọn vân cho từng mảnh vải trong `props/finish/weaves.json`. Đã thử trên 12 món áo, váy, quần. Đừng làm việc này để tăng tốc: phép đo `godot/tests/piece-speed.gd` không thấy khác biệt, xem [báo cáo](../plans/reports/261225-bake-do-vai.md).

**Vòng dựng.** Ví dụ dưới dựng riêng đầu và bờm khi các mảnh còn lại đã tồn tại. Nếu đổi xương, mã xuất, quy tắc dùng chung hoặc chuẩn bị phát hành, chạy `python forge/build.py` thay dòng có `--only`. Chỉ lượt dựng đầy đủ mới làm mới [danh sách GLB](../models/parts.json). Sau khi đổi GDScript hay shader thông thường, chỉ chạy lại phép thử liên quan. Sau khi đổi animation được bake, lưới hoặc rig, phải bake lại. Không sửa tay nội dung `models/` hay `godot/character/parts/`.

```powershell
python forge/build.py --only wolf mane
if ($LASTEXITCODE -ne 0) { throw 'Lỗi dựng GLB' }
& $G --headless --path godot --script res://tools/bake.gd
if ($LASTEXITCODE -ne 0) { throw 'Lỗi bake' }
& $G --headless --path godot --script res://tests/measure.gd
if ($LASTEXITCODE -ne 0) { throw 'Lỗi lấy mẫu' }
python forge/verify.py
if ($LASTEXITCODE -ne 0) { throw 'Lỗi kiểm tra GLB' }
```

[Kiểm tra GLB](../forge/verify.py) đọc dữ liệu tư thế do lệnh trước tạo và kiểm tra tiếp đất của `greaves`. Với bàn chân khác, dùng QA của chính nhân vật. Nhật ký `logs/build.log` giúp truy nguyên mảnh hỏng. Khi thay đổi nhiều nhân vật, chạy các phép thử liên quan với nhật ký cục bộ.

```powershell
$Tests = [ordered]@{
    'motion-test'   = '^MOTION_TEST failures=0$'
    'contact-test'  = '^CONTACT_TEST errors=0$'
    'qa-test'       = '^QA_TEST_COMPLETE checked=[1-9]\d* failed=0$'
    'wardrobe-test' = '^TESTS_COMPLETE passed=[1-9]\d* failed=0$'
    'fit-test'      = '^FIT_COMPLETE failures=0$'
    'dynamics-test' = '^DYNAMICS_COMPLETE checked=[1-9]\d* failed=0$'
}
foreach ($Test in $Tests.Keys) {
    $Log = "logs/$Test.log"
    & $G --headless --path godot --script "res://tests/$Test.gd" *> $Log
    if ($LASTEXITCODE -ne 0 -or
        (Select-String -LiteralPath $Log -Quiet -Pattern '(^|\s)ERROR:') -or
        -not (Select-String -LiteralPath $Log -Quiet -Pattern $Tests[$Test])) {
        throw "Kiểm tra $Log"
    }
    Get-Content -LiteralPath $Log -Tail 1
}
```

Rà soát cảnh báo. Khi đổi nhận dạng, chạy [bài thử ảnh](../godot/tests/image-test.gd) với bộ ảnh mẫu sẵn có. Đối số ảnh bổ sung của bài này chỉ dành cho ca kiểm tra nhân vật cầm quạt. [Benchmark](../godot/tests/benchmark.gd) cần GPU. Truyền `-- wolf` sau đường dẫn script để đo đúng sói. Lượt đo ghi lại ảnh `shots/bench-*.png`, hãy lưu ảnh đối chứng trước khi chạy lại.

### Đá ngọc và đồ nghi lễ

Trong `props/kit.py`, `collar(center, radius, width, mat, sides)` tạo đai kín tiết diện thoi. `ql_jade` và `ql_jade_gold` dùng mạch xiên theo tọa độ thế giới, không phủ rêu. Với chi tiết cong gấp, hạ `UV_ANGLE` trong recipe từ mặc định 66 độ, rồi kiểm lại `uv_overlap_px` và mật độ texel bằng `props/check.py`.

## Khi bàn giao bản phát hành

1. Lưu bản cũ. Đóng cửa sổ chạy thử của dự án. Kiểm tra [cấu hình xuất](../godot/export_presets.cfg) và template Windows khớp đúng bản Godot. Bản dựng đầy đủ cần `.build/windows_release_x86_64.exe` theo cấu hình hiện tại.
2. Sau khi đổi rig, tạo lại các scene mẫu và công thức từ đầu vào đã lưu. Kiểm tra danh sách `SAMPLES` trong [make-kit.py](../forge/make-kit.py). Lệnh `--examples` trong [examples.gd](../godot/tools/examples.gd) ghi đè các mẫu của dự án và cần ảnh gốc cho mẫu nhận dạng. Chỉ chạy khi đã xác định đúng ảnh, quyền dùng và bản sao lưu.
3. Chạy các lệnh sau khi đã kiểm tra đầu vào. Gói Windows và ZIP trong `release/` sẽ được thay mới. Không đưa log, ảnh riêng của người dùng hay đường dẫn bí mật vào gói.

```powershell
& $G --headless --path godot --export-release 'Windows Desktop' *> logs/export.log
if ($LASTEXITCODE -ne 0 -or (Select-String -Path logs/export.log -Quiet -Pattern '(^|\s)ERROR:')) { throw 'Kiểm tra logs/export.log' }
$Probe = python forge/make-kit.py
if ($LASTEXITCODE -ne 0 -or -not $Probe) { throw 'Lỗi tạo ZIP' }
& $G --headless --path $Probe --script res://probe.gd *> logs/clean-kit.log
if ($LASTEXITCODE -ne 0 -or (Select-String -Path logs/clean-kit.log -Quiet -Pattern '(^|\s)ERROR:') -or
    -not (Select-String -Path logs/clean-kit.log -Quiet -Pattern '^KIT_TEST scenes=[1-9]\d* failed=false$')) { throw 'Kiểm tra logs/clean-kit.log' }
Get-Content logs/clean-kit.log -Tail 1
```

Mở EXE vừa xuất, lưu một mẫu mới và thử scene đó cùng gói sạch. Có thể thay dòng tạo `$Probe` bằng `$Probe = python forge/make-kit.py --standalone $Folder` với `$Folder` là thư mục kết quả của EXE. Mẫu này chỉ được thêm vào dự án thử. [Phép thử độc lập](../godot/tests/kit-test.gd) kiểm tra nạp scene, thông số, xương và đổi đồ khi đi. Kiểm tra hình ảnh bằng GPU riêng. Hướng dẫn `ASTER-IMPORT.txt` trong gói lấy từ mục đưa vào game của [hướng dẫn agent](agent-guide.md), nên mở lại tệp đó sau khi sửa tài liệu.

## Phiếu bàn giao một lỗi hoặc một cải tiến

Đặt báo cáo theo quy ước của dự án trong `plans/reports/`. Tìm và cập nhật ca đang theo dõi trước khi tạo báo cáo mới. Đặt tên theo bộ phận và triệu chứng để tìm lại được. Ghi trạng thái **còn mở**, **đã sửa và kiểm tra lại** hoặc **chưa tái hiện**. Nếu chỉ phối nhân vật bằng chức năng sẵn có và không có phát hiện mới, ghi ngắn ngay trong kết quả gửi người dùng.

```text
Mục tiêu và điều kiện chơi
Đầu vào tái hiện được, phiên bản, lệnh, tên file công thức
Tham chiếu đã xem, vùng chưa thấy và giả định
Vấn đề, ảnh trước, nguyên nhân đã chứng minh
Sửa ở bộ sinh nào, nhân vật khác nào hưởng lợi
Ảnh sau cùng điều kiện, số đo và bài kiểm thử đã chạy
Điểm chưa đạt hoặc chưa kiểm tra, bước tiếp theo có thể tái hiện
Đường dẫn scene, tài nguyên đi kèm và cách hoàn tác riêng thay đổi này
```

Điểm khởi đầu của lần sau là ca tái hiện nhỏ nhất. Nếu cùng lỗi tái diễn, thêm kiểm tra ở nơi gây lỗi để mọi nhân vật mới đều được bảo vệ.
