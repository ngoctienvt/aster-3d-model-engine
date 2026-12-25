# Dựng thú và sinh vật

Mỗi nhân vật là một thư mục trong `characters/<ten>/`. Phần dùng chung nằm trong `props/` và không được nhắc tên nhân vật nào.

| File | Ai viết | Chứa gì |
|---|---|---|
| `design.jpg`, `sheet.json` | Agent | Bản vẽ, tỉ lệ pixel, góc nhìn, vị trí mắt và mũi |
| `creature.py` | Agent | Hình, màu, xương riêng của nhân vật |
| `strokes.json` | Agent, khi cần | Nét khắc cục bộ |
| `fit.json` | Máy | Phần uốn tìm được khi khớp. Không sửa tay |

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
