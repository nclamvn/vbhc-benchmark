# Kế hoạch v8: dạy Qwen3-8B (base cũ) viết văn bản theo ý chỉ đạo

Ngày 09/12/2026. Đầu mối quyết: "huấn luyện v8 nhưng trên base cũ không cần mô hình mới, cào lọc các phương pháp tốt nhất để kết quả tốt nhất" (QĐ-37). Chạy: `scripts/chay_v8_mac.sh`.

## 1. Vì sao cần v8

M13, M14 và M15 đều đo không huấn luyện, và cả ba cho cùng một chẩn đoán: v6 chưa từng học dạng đầu vào "ý chỉ đạo → văn bản".
- Khi có ý chỉ đạo, v6 viết dài hơn và bịa ít hơn.
- Nhưng nó không bám được các ý đã giao.
- Nó vẫn thua cách tự sửa văn bản cũ: công ròng 0,76–0,79 so với 0,74.

Kỹ năng v8 phải học gồm ba việc: đọc ghi chép; đưa đủ các ý đã giao vào văn bản; không thêm dữ kiện ngoài ghi chép.

## 2. Phương pháp đã cào và lọc

Chỉ giữ những phương pháp đạt cả ba điều kiện: có bằng chứng, hợp với bài toán, chạy được trên MacBook Pro M1 Max 32 GB bằng MLX.

| Phương pháp | Bằng chứng | Dùng thế nào ở v8 |
|---|---|---|
| **Chỉ dẫn ngược (reverse instructions)** | LongForm: lấy văn bản do người viết làm đầu ra, cho mô hình viết ngược chỉ dẫn. Tạo được dữ liệu rẻ, sạch, hợp với sinh văn bản dài. | Qwen3-8B gốc (không gắn bộ tinh chỉnh) viết "ghi chép của chuyên viên" ngược từ văn bản thật. Đầu ra học là văn bản thật, nên trong phần đích không có chữ nào do máy viết. |
| **Ít mà sạch (LIMA)** | Khoảng 1.000 ví dụ chọn kỹ đủ để dạy dạng trả lời. Chất lượng đích quan trọng hơn số lượng. | Chỉ lấy văn bản đích qua **mọi** luật thể thức, kể cả L11 (chức vụ người ký), có OCR ≥ 90 và không lẫn dấu "Cổng TTĐT … ĐẾN": được 1.044/2.370 văn bản. Kết quả kt2 trước đây thiếu dòng chức vụ, rất có thể vì đích bẩn. |
| **Tư liệu nhiễu (RAFT)** | Huấn luyện có tài liệu nhiễu giúp mô hình bỏ qua tài liệu không liên quan khi lúc dùng phải đọc top-k. | Giữ cách v6 trộn căn cứ thật với văn bản nhiễu trong tư liệu tra cứu. 15% ví dụ có thêm một dòng ghi chép của văn bản khác, đích không đổi. |
| **Học để trống thay vì bịa** | Tian và cộng sự (ICLR 2024) giảm lỗi sai sự thật bằng xếp hạng tự động. Cùng tinh thần đó, có thể dạy thẳng lúc học có giám sát. | Trong phần thân của đích, mọi ngày tháng, số liệu mà đề và ghi chép không có được thay bằng "…", theo đúng luật của cờ "Máy tự thêm". Ngày của viện dẫn (sau số ký hiệu, tên luật, dòng Căn cứ) giữ nguyên. DPO chỉ làm sau nếu vẫn còn bịa. |
| **LoRA mọi lớp tuyến tính, nhiều khối hơn** | Đặt LoRA ở mọi lớp tuyến tính quan trọng hơn tăng hạng. Hạng cao giúp tinh chỉnh chỉ dẫn gần bằng tinh chỉnh toàn phần, mà vẫn quên ít (Biderman và cộng sự, 2024). | mlx-lm đã đặt LoRA ở mọi lớp tuyến tính, nhưng v6 chỉ dùng 16/36 khối, hạng 16. v8 dùng hạng 32 trên 36 khối, hoặc 24 khối nếu đo bộ nhớ không vừa. |
| **Nới bộ tinh chỉnh, giữ nguyên v6** | Phần cộng thêm của mlx-lm là scale·(x·A)·B, không phụ thuộc hạng. | Chép A, B của v6 vào phần đầu của A, B mới, phần còn lại của B là 0. v8 bắt đầu đúng bằng v6: đã thử trên mô hình nhỏ thì logits lệch 0,0. Trên Mac có cổng tự kiểm: lệch ≤ 0,05 và token đứng đầu trùng ở mọi vị trí. |
| **Mỗi ví dụ học đúng một lần** | Lỗi của M9: khi chạy tiếp từ checkpoint, thứ tự dữ liệu bị sinh lại, nên chỉ học được 25% dữ liệu. | Chia tập thành các phần 250 ví dụ, lô 1, số vòng bằng số ví dụ. Theo mã mlx-lm 0.32.2, một lượt hoán vị đi qua đủ mọi ví dụ. Lỗi GPU thì chạy lại riêng phần đó. |
| **Che lời yêu cầu khi tính mất mát** | Đã dùng từ v3. | Giữ nguyên. |

**Không dùng:**
- Đổi mô hình nền: đầu mối đã loại.
- Tinh chỉnh toàn phần: không đủ bộ nhớ.
- GRPO hay RL trực tuyến: phải sinh nhiều lần, Mac chậm.
- Gộp v6 vào mô hình 4-bit rồi học bộ mới: lượng tử hoá lại gây sai số, và sản phẩm không còn là "base cũ + bộ tinh chỉnh".

## 3. Dữ liệu

- **Nguồn:** tập huấn luyện của kho v4 công khai, bốn loại v6 đã học.
  - Có 1.044 văn bản đích sạch: công văn 549, thông báo 333, quyết định cá biệt 103, công điện 59.
  - Đã loại toàn bộ văn bản của m3 test, m12 và các văn bản cũ của K3.
  - Không dùng kho v7, vì kho này chưa qua cổng che dữ liệu cá nhân.
- **Ghi chép ngược:** mỗi văn bản có hai ghi chép ở hai mức khác nhau (cùng đích, đầu vào giàu nghèo khác nhau), tổng 2.088 bản.
  - Ba mức: đủ ý 840, thiếu khoảng một phần ba 843, chỉ có bút phê 405.
  - Lý do có mức nghèo: hồ sơ AI ở K3 giàu hơn ghi chép thật (QĐ-34).
  - Tên cơ quan phải viết đủ, vì cờ "Bỏ sót ý" so tên nguyên văn.
- **Cổng tất định cho mỗi ghi chép** (có răng: `scripts/thu/thu_rang_v8.py`):
  1. mọi con số đều có trong văn bản;
  2. không có đoạn 9 chữ nào trùng văn bản (tên cơ quan được thay bằng một dấu trước khi so);
  3. ghi chép mức đủ phải chứa ít nhất nửa số cơ quan của văn bản;
  4. độ dài 40–400 chữ (bút phê: 8–120 chữ).

  Bản trượt cổng bị bỏ, không sửa tay. Phải giữ được ít nhất 50% và ít nhất 1.200 bản thì mới đi tiếp.
- **AI kiểm độc lập:** sau cổng, một tác tử không tham gia viết đọc mẫu 50 ghi chép.
  - Chấm hai điều: ghi chép có giống ghi chép của chuyên viên không, và có bịa hay chép không.
  - Kết quả ghi vào `v8/kiem_ai.json`. Kịch bản Mac dừng ở đây cho tới khi có `"dat": true`.
- **Tập v8:**
  - các cặp ý chỉ đạo → văn bản có tư liệu tra cứu, dùng đúng lời yêu cầu của ứng dụng (`loi.them_y_chi_dao`);
  - cộng khoảng 25% bài ôn của v6 (T2, T3, T4, rồi đến T1 không có ý chỉ đạo), đọc từ bản nén đã che;
  - khung tối đa 4.096 token;
  - 4% văn bản (theo mã băm docid) để thẩm định.

## 4. Huấn luyện

1. **Nới v6** thành hạng 32 với 36 khối và với 24 khối, có tự kiểm logits.
2. **Thử bộ nhớ** trên 30 ví dụ dài nhất. Chọn 36 khối nếu đỉnh bộ nhớ ≤ 22 GB và ≤ 40 giây/vòng; không thì chọn 24 khối nếu đỉnh ≤ 22 GB; không cấu hình nào vừa thì dừng.
3. **SFT:** mỗi ví dụ học đúng một lần, scale 20, dropout 0,05.
   - LR khởi động 50 vòng lên 1e-5, rồi cosine xuống 1e-6 trên toàn bộ tập, chia đều theo từng phần.
   - Ghi `phu_du_lieu.json`.
4. **Chọn checkpoint:** đo loss trên 60 ví dụ thẩm định cố định (hạt giống 0), ở cuối các phần lẻ và phần cuối.
5. **DPO:** chỉ làm nếu v8 trượt riêng cổng 2. Dùng mlx-lm-lora, ghim phiên bản; cặp tốt/kém do bộ kiểm tất định xếp. Phải đặt cổng riêng trước khi chạy.

## 5. Cổng nhận v8

Cổng được đặt trước khi có dữ liệu huấn luyện, và nằm ngay trong `scripts/v8/do_v8.py`. v6 và v8 chạy trên cùng mã hiện hành: giao thức 2.1, chỉ mục m11, sổ bộ máy v1.1, kt2.

Hai bộ việc:
- **k3:** 30 việc K3, ý chỉ đạo lấy từ hồ sơ AI.
- **m12moi:** 50 việc m12 khác (`v8/de_m12_moi.jsonl`). Ghi chép của bộ này là danh sách dữ kiện bóc tất định, khác hẳn giọng của tập dạy, nên v8 không thể đạt chỉ nhờ quen giọng.

| | Ngưỡng |
|---|---|
| 1. Công ròng trung vị của v8 | k3 ≤ 0,50 **và** m12moi ≤ 0,55 |
| 2. Không bịa thêm | trung vị "Máy tự thêm" của v8 ≤ của v6, trên từng bộ |
| 3. Bám ý | trung vị "Bỏ sót ý" của v8 ≤ ½ của v6 trên k3 |
| 4. Không thoái lui | trên 41 bài T1 (2.0 điền căn cứ thành 2.1): bài sạch ≥ v6 − 2 điểm %, viện dẫn sai ≤ v6 + 0,02/bài, thể thức ≥ v6 − 2; số bản "Chưa xong" của v8 ≤ của v6 |

Răng của bộ chấm đã thử trên máy chứa: lấy văn bản thật làm "v8" thì ĐẠT; lấy chính bản v6 làm "v8" thì KHÔNG ĐẠT (trượt cổng 1 và 3).

**Nhãn:** ghi chép của tập dạy và của cả hai bộ đo đều do máy viết hoặc bóc. Đạt cổng là điều kiện cần, chưa đủ; phép thử cuối vẫn là chuyên viên thật.

## 6. Thời gian dự kiến trên Mac

| Bước | Thời gian |
|---|---|
| Ghi chép ngược | khoảng 10–12 giờ (qua đêm) |
| Lọc và dựng tập | vài phút |
| Nới v6, thử bộ nhớ | khoảng 40 phút |
| SFT (khoảng 2.000–2.300 vòng) | khoảng 12–16 giờ |
| Chọn checkpoint | khoảng 1 giờ |
| Đo | khoảng 4–5 giờ |

Kịch bản chạy tiếp được sau mỗi bước.

## Nguồn

- LongForm: https://arxiv.org/abs/2304.08460
- LIMA: https://arxiv.org/abs/2305.11206
- RAFT: https://arxiv.org/abs/2403.10131
- Fine-tuning Language Models for Factuality: https://arxiv.org/abs/2311.08401
- LoRA Learns Less and Forgets Less: https://arxiv.org/abs/2405.09673
- mlx-lm-lora: https://github.com/Goekdeniz-Guelmez/mlx-lm-lora
- Vị trí đặt LoRA: https://sebastianraschka.com/faq/docs/where-to-insert-lora-adapters.html
