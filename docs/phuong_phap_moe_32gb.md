# Huấn luyện mô hình 30 tỷ tham số trên máy 32 GB: phương pháp từng bậc

Bản ghi sống, mở ngày 24/12/2026. Điều kiện qua bậc ghi trước khi đo; bậc nào trượt cũng giữ lại kết quả. Chi tiết và số thô ở `DECISIONS.md` (QĐ-66 đến QĐ-73).

## Câu hỏi

Trên một MacBook Pro M1 Max 32 GB, có thể tinh chỉnh một mô hình khoảng 30 tỷ tham số để nó làm việc chuyên môn **ít nhất ngang** một mô hình 14 tỷ tham số được tinh chỉnh cùng điều kiện không?

"Huấn luyện" ở đây là tinh chỉnh bằng LoRA: học thêm 4,5 đến 39 triệu tham số trong một tệp rời, mô hình gốc 30,5 tỷ tham số đứng yên. Đây không phải huấn luyện từ đầu và không phải huấn luyện toàn bộ trọng số.

## Công thức

1. **Chọn mô hình kiểu chuyên gia (MoE).** Bộ nhớ phải chứa đủ 30,5 tỷ tham số, nhưng mỗi token chỉ tính qua khoảng 3,3 tỷ.
2. **Nén nền 4 bit** (17,2 GB). Không trộn phần huấn luyện vào nền.
3. **Chia hạng LoRA theo chuyên gia:** phần chú ý hạng 16; mỗi chuyên gia hạng 2, tức 16 chia cho 8 chuyên gia chạy mỗi token (`scripts/lora_moe.py`).
4. **Học từng phần nhỏ,** mỗi phần một tệp, ngắt lúc nào cũng chỉ mất phần đang chạy; tốc độ học tính theo tiến độ chung.
5. **Học thử rồi mới học thật:** nhiều cấu hình cùng học một phần mười đầu, cùng thứ tự bài, chọn bằng loss trên bài kiểm định.
6. **Mỗi việc một phần huấn luyện** trên cùng một nền; tắt phần huấn luyện thì trở về đúng mô hình gốc.
7. **Đo bằng việc thật,** không bằng loss: cùng 194 đề soạn thảo, cùng máy chấm đóng băng, ngưỡng ghi trước.

## Thang bậc

| Bậc | Câu hỏi | Điều kiện qua | Trạng thái |
|---|---|---|---|
| 0 | Có vừa máy không? | Đỉnh bộ nhớ dưới 24 GB với 30 bài dài nhất, không lỗi | **Qua** (20,5 GB khi chỉ học phần chú ý; 21,7 GB khi thêm chuyên gia hạng 2; 22,1 GB với hạng 4) |
| 1 | Có học được hết và chịu được ngắt không? | Học trọn dữ liệu, loss giảm, làm tiếp được sau sự cố | **Qua** (ba lượt B5, B6, B7: 15 phần, 3.403 vòng; mất điện một lần, rút sạc một lần) |
| 2 | Học ở đâu trong mô hình thì có tác dụng? | Cấu hình có chuyên gia (E hoặc F) thấp hơn cấu hình chỉ có phần chú ý (A) từ 0,005 loss | **Qua** (24/12: A 0,714, E 0,693, F 0,670; một hạt giống) |
| 3 | Có ngang mô hình nhỏ hơn không? | Không thua ở chỉ số máy nào (`scripts/qd72_do.py`) và chấm mù 30 cặp thắng ≥ thua, so với B4 rồi so với B9 cùng dữ liệu | **Chưa qua** (B5, B6, B7, B8, B10 đều trượt. B10 hơn 14B về làm theo ý chỉ đạo, lặp, tốc độ; thua về tự thêm tên cơ quan) |
| 4 | Có giữ được năng lực sẵn có không? | Tắt phần huấn luyện thì câu trả lời trùng mô hình gốc; có số so với 14B trên 75 câu hỏi chung | **Qua**: bản B10 tắt phần huấn luyện, 15/15 câu trùng khít mô hình gốc (`scripts/kiem_bac4.py`). 75 câu hỏi chung, mô hình gốc: 30B 71, 14B 67, p = 0,34, chưa đủ để nói chắc |
| 5 | Có lặp lại được không? | Chạy lại với hạt giống khác cho kết quả gần như nhau; làm lại trên một mô hình MoE khác hãng | Chưa bắt đầu |

Chỉ nói "phương pháp đã được chứng minh" khi qua cả bậc 3 và bậc 5. Trước đó là kết quả trên một mô hình, một máy, một hạt giống.

## Cách tách nguyên nhân

| | Dữ liệu cũ (m16, m17) | m21 (có lỗ hổng số hiệu) | m23 (đã vá) | m24 (vá thêm) |
|---|---|---|---|---|
| **14 tỷ** | B4 | không học | không học | B9 |
| **30 tỷ** | B5, B6, B7 | B8 | B10 | chưa |

- B8 với B10: cùng mô hình, cùng cấu hình, chỉ khác dữ liệu. Bài bịa số hiệu: 71% → 2,6%.

- B4 với B9: dữ liệu mới giúp được bao nhiêu. **Đã có (27/12):** bỏ sót hạn, số liệu 54,4% → 15,8% (p = 0,002), lặp 8,2% → 2,6%; tên cơ quan tự thêm không giảm (15,5% → 20,1%, p = 0,21). B9 không đạt cổng, xem QĐ-75.
- B10 với B9: gần cùng dữ liệu (m23 và m24), mô hình nào hơn. So sạch thì 30B phải học m24. **Đã có (27/12):** 14B tốt hơn ở phần lớn chỉ số máy nhưng chưa chỉ số nào đủ rõ (p ≥ 0,10); 30B nhanh gấp đôi.
- Ba cấu hình học thử của B8: riêng tác dụng của nơi đặt phần học.
- Giới hạn của phép so: B9 học tiếp từ B4 nên từng thấy cả dữ liệu cũ, còn B10 học từ mô hình gốc. B10 thua sát B9 thì chưa kết luận được là do cỡ mô hình.

## Số đo đã có

| | 14 tỷ (B2) | 30 tỷ (B5) |
|---|---|---|
| Đỉnh bộ nhớ khi học | 13,0 GB | 20,5 GB |
| Token đích đã học | 457 nghìn | 663 nghìn |
| Thời gian | 4 giờ 50 phút | 1 giờ 54 phút |
| Tốc độ học trung bình | khoảng 26 token/giây | khoảng 97 token/giây |

Lượt B8, khi thêm chuyên gia: 39 triệu tham số học, 1.572 vòng, 1,36 triệu token đích (ước) trong khoảng 2 giờ 38 phút tính riêng phần học, đỉnh 21,8 GB, bộ nhớ tràn ra ổ đĩa cao nhất 1,8 GB.

Trên máy này, bản 30 tỷ học **nhanh hơn khoảng 3,7 lần** bản 14 tỷ tính theo token đích, đổi lại cần nhiều bộ nhớ hơn 1,6 lần. Hai lượt dùng hai tập dữ liệu khác nhau và phần học của 30 tỷ hẹp hơn, nên con số này là ước lượng; lượt B8 và B9 dùng chung dữ liệu sẽ cho số so thẳng.

## Bài học từ các lần thất bại

- **Giữ bộ nhớ quá an toàn cũng là một sai lầm.** Ba lượt đầu chỉ học phần chú ý (4,5 triệu tham số, so với 25,7 triệu của bản 14 tỷ) dù máy còn chỗ.
- **So sánh không cùng điều kiện thì không kết luận được.** Bản 30 tỷ học 377 văn bản, bản 14 tỷ học 671; hồ sơ này chỉ được đối chiếu sau khi đã thua ba lần.
- **Dữ liệu bẩn chặn trần của mọi cỡ mô hình.**
- **Cổng chỉ thấy thứ nó được viết để thấy.** B8 có điểm thể thức cao nhất trong các bản 14 và 30 tỷ đã đo, đồng thời bịa số hiệu văn bản ở 71% bài mà không cổng nào báo. Phải đọc bài, và mỗi lỗi mới phải thành một phép đo.
- **Dựng lại dữ liệu thì phải chạy lại mọi phép kiểm của dữ liệu cũ.** m21 sạch hơn m17 ở mọi chỗ được kiểm, và sót đúng bước không được kiểm.
- **Thử dữ liệu trên mô hình học nhanh trước.** 30 tỷ kiểu chuyên gia cần 5 giờ, 14 tỷ cần 17 giờ.
- **Loss thấp không có nghĩa là bài viết tốt.** Mọi kết luận về chất lượng lấy từ bài sinh ra.
- **Mẫu hội thoại của bản tải chèn thẻ suy nghĩ rỗng vào bài học**; phải kiểm mẫu trước khi học.
- **Máy xách tay sập vì cạn pin khi học lâu**; phải kiểm sạc và pin trước mỗi phần.

## Giới hạn

- Theo ước tính, nền 4 bit cộng phần học chỉ cho phép tới khoảng 35 tỷ tham số trên máy 32 GB. Chưa đo.
- Từng kỹ thuật (MoE, nén 4 bit, LoRA, chia hạng theo chuyên gia) đều đã có người công bố. Phần đóng góp là công thức ghép, số đo trên máy phổ thông và hồ sơ cả những lần trượt.
- Người chấm mù hiện là AI đóng vai, không phải người thật; đầu mối nghiệm thu cuối.

## Làm lại

```
curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_30b_lan5_mac.sh | bash
curl -fsSL https://raw.githubusercontent.com/nclamvn/vbhc-benchmark/main/scripts/chay_14b_lan3_mac.sh | bash
```
