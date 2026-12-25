# Bước 1. Thước đo và ngôn ngữ chấm

**Kết quả.** Agent không còn nhận xét "đẹp" hay "xấu". Mỗi nhận xét là một phiếu lỗi chỉ đúng chỗ, đúng số, đúng nơi sửa.

## Vì sao

Hai chữ "xấu đi" không cho agent biết phải làm gì. Cùng ca đó viết lại thành "đuôi 3 chỏm còn 0, lông ngực mất chỏm, 1 khối thành 4 mảnh" thì sửa được ngay. Nghiên cứu cũng nghiêng về câu hỏi có/không tách nhỏ: ổn định hơn điểm tổng ([CheckEval](https://arxiv.org/abs/2403.18771)).

## Bốn tầng chấm

1. **Máy đo.** Có số thì không hỏi AI.
2. **Danh sách kiểm có/không.** Viết từ bản vẽ, *trước khi* dựng, tối đa 20 câu. Người duyệt là lượt AI riêng, chỉ thấy ảnh, không thấy mã.
3. **So cặp.** Chỉ dùng khi hai bản đều qua tầng 1 và 2. Hỏi theo một thuộc tính có tên, đảo thứ tự hỏi lại, chỉ nhận khi hai lần trùng.
4. **Người dùng chọn.** Lựa chọn được lưu làm mẫu neo cho lần sau.

### Phép đo của máy

| Phép đo | Ngưỡng đầu | Ghi chú |
|---|---|---|
| Khớp hình bóng mỗi góc | ≥ 0,93, mục tiêu 0,95 | Bỏ vùng bản vẽ so le |
| Lệch mốc mắt, mũi, miệng, tai, vai, khớp | ≤ 2% chiều cao | Mốc ghi trong bản vẽ |
| Số chỏm nhọn, ngón, sừng | Đúng số trong bản vẽ | Chặn lỗi vừa gặp |
| Số khối rời, lỗ hở | 1 khối, 0 lỗ | Đã có trong `sculpt.py` |
| Tỉ lệ diện tích và lệch màu từng vùng | ≤ 5 điểm %, ΔE2000 ≤ 8 | Đo khi ánh sáng phẳng |
| Tương phản sáng tối giữa mặt và thân | Không thấp hơn bản vẽ quá 10% | Giữ điểm nhìn |
| Chân bám đất, tam giác, texture | Theo bước 3 và 4 | Phép đo đã có một phần |

Ngưỡng là điểm xuất phát. Hiệu chỉnh một lần bằng sói, hổ và ba bản cố ý làm hỏng, sau đó khóa lại.

### Dịch lời cảm tính sang việc làm được

| Người ta nói | Agent kiểm | Nơi sửa |
|---|---|---|
| Trông như nhựa | Độ nhám có giống nhau ở mọi chất liệu? Vệt sáng có cùng độ rộng trên vải và kim loại? | Vật liệu |
| Mặt vô hồn | Mí che bao nhiêu % tròng? Có đốm sáng mắt? Lông mày đổi góc theo biểu cảm? | Mặt |
| Cứng đờ | Hông, vai, đầu có lệch pha? Trọng tâm có dời trước khi nhấc chân? | Hoạt ảnh |
| Rối mắt | Chi tiết nhỏ chiếm bao nhiêu % diện tích? Có vùng trống quanh mặt? | Màu, chi tiết |
| Không ra con đó | Thu còn 64 px đen trắng, có nhận ra loài không? | Hình khối |
| Lông giả | Chỏm có cùng hướng mọc? Có ba cỡ lớn, vừa, nhỏ? | Chi tiết |

### Mẫu phiếu lỗi

```json
{"id":"tail-tips","where":"tail","view":"side","expect":"3 tips","seen":"0 tips",
 "measure":{"tips":0},"severity":"block","lever":"tail.tips","evidence":"crop/tail-side.png"}
```

`severity` là `block`, `fix` hoặc `note`. Phiếu thiếu `where`, `expect`, `seen` hoặc `lever` bị trả lại. Báo cáo không được dùng "đẹp", "xấu", "AAA", "tốt hơn" nếu không kèm phiếu hoặc số.

## Việc làm

- [x] `props/judge/sheet.py`: tách các góc, cân chiều cao và đường giữa, đo góc nghiêng thật, so độ cao mắt, tai, vai giữa các góc. Trả lỗi khi bản vẽ không dùng được.
- [ ] Mẫu lời nhắc vẽ bản chuẩn: trước, bên đúng 90°, sau; tư thế đứng thẳng; hai chân mỗi bên chồng nhau; nền phẳng; miệng khép; không bóng đổ. Vẽ mặt trước, rồi dùng nó làm ảnh mẫu cho góc khác.
- [x] `props/judge/measure.py`: dựng hình bóng, vùng màu, mốc, đếm chỏm, khối rời. Dùng lại `peek.raster`.
- [ ] `props/judge/cards.py`: kiểm mẫu phiếu, xếp theo mức chặn, xuất `report.json` và một ảnh ghép tối đa 1024 px.
- [ ] `props/judge/benchmark.py`: đo GLB mẫu theo [danh sách](benchmarks.md), xuất JSON. Hỏi người dùng trước khi tải từng mẫu, bắt đầu với Snow.
- [x] `props/judge/review.py` và `questions.json` (thay cho `review.md`): lời nhắc cho người duyệt riêng, từng câu một, bắt buộc chỉ vùng ảnh.
- [ ] `props/judge/anchors/`: cặp ảnh đã được người dùng chọn, kèm lý do bằng thuộc tính có tên.
- [ ] `props/tests/test_judge.py`: sói, hổ và ba bản hỏng (mất chỏm, lệch mắt 5%, sai màu một vùng).
- [ ] Tạo `characters/`, chuyển sói và hổ vào, thêm phép thử luật phụ thuộc và phép đo độc bản trong [lộ trình nhân vật](characters.md).
- [x] Thêm năm nguyên tắc phát triển (ưu tiên thành phẩm, được mở rộng khi thiếu, tách chung và riêng, bằng chứng trước sau, lưu kiến thức) cùng quy tắc phiếu lỗi vào [AGENTS.md](../../AGENTS.md) và [hướng dẫn cải tiến](../../docs/improve-engine.md).

## Đạt khi

- Cả ba bản hỏng bị bắt đúng bộ phận, sói và hổ gốc không có báo động giả ở mức `block` ngoài các lệch đã biết.
- Bản vẽ sói bị báo góc bên khoảng 50°. Bản vẽ hổ qua.
- Đo hết một con dưới 20 giây, không tốn quota.
- Hai lượt duyệt AI trên cùng ảnh trùng ít nhất 90% câu trả lời.
