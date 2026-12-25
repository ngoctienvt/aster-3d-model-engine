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
python props/fit/solve.py jade_tiger
bash props/creature/make.sh jade_tiger "$PWD/props/out/jade_tiger/next"
python props/judge/judge.py jade_tiger props/out/jade_tiger/next/jade_tiger.glb
```

1. **Khớp.** Máy uốn không gian để đường viền và mốc mặt trùng bản vẽ. Xem `props/out/<ten>/fit.png`: hàng trên là trước, hàng dưới là sau, đỏ là thiếu, xanh là thừa. Phần nào vẫn đỏ hoặc xanh là do cấu trúc trong `creature.py`, máy không tự sửa được.
2. **Dựng.** Đường dẫn đầu ra phải là đường dẫn đầy đủ. `REST=1` dựng bản chưa khớp để so sánh. Nhiều con cùng lúc thì đặt `STAGE=model`, sau đó chụp lần lượt bằng `STAGE=view`.
3. **Chấm.** Mọi lỗi là một phiếu có vị trí, điều cần có, điều đang thấy và nơi sửa. Có phiếu `block` thì chưa giao. Phiếu `fix` và `note` phải được nêu khi bàn giao.

Bản mới để ở `next/`. Chỉ thay bản đã giao khi người dùng đã xem cặp trước và sau.

## Nét khắc

Tọa độ tính bằng mét trên thiết kế gốc, chưa khớp. Nét đi theo khi khớp lại. Bán kính nhỏ nhất 12 mm, vì bề mặt được lấy mẫu mỗi 5 mm.

```json
{"strokes": [{"id": "cheekbone", "kind": "raise", "points": [[0.20, -0.36, 0.70], [0.22, -0.33, 0.66]], "radius": 0.04, "depth": 0.01}]}
```

`kind` là `raise`, `groove`, `crease` hoặc `flatten` (thêm `normal`). Ngoài bán kính, bề mặt không đổi.

## Kiểm tra

```bash
python -m unittest discover -s props/tests
```

Khi sửa phần chung, dựng lại với `REST=1` và so với bản cũ. Con hổ phải trùng từng byte nếu thay đổi không nhằm vào hình dáng.
