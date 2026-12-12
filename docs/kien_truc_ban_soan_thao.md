# Kiến trúc · Bàn soạn thảo VBHC (bản 1)

06/12/2026. Sản phẩm đầu tiên dùng mô hình pilot v6. Nguyên tắc chọn phạm vi: chỉ đưa vào thứ đã có số đo trên VBHC-Bench, phần còn lại ghi rõ là không làm.

## 1. Khách hàng và việc của họ

Văn thư và chuyên viên tổng hợp ở sở, UBND xã phường, văn phòng cơ quan. Mỗi ngày họ soạn công văn, thông báo, quyết định theo Nghị định 30/2020, soát thể thức trước khi trình ký, và vào sổ văn bản đến (số, ngày, cơ quan, trích yếu). Ba ràng buộc của họ: văn bản không được rời máy, người ký chịu trách nhiệm nên phải soát được, và họ không có thời gian học công cụ mới.

Vì vậy sản phẩm là một bàn làm việc ba ô, không phải khung chat tự do.

## 2. Phạm vi bản 1

| Ô | Chạy bằng | Bằng chứng | Giới hạn đầu vào |
|---|---|---|---|
| Soạn nháp | v6 + giao thức 2.1 | 85,4% bài sạch, 0,05 viện dẫn sai mỗi bài (41 đề; 34/40 trên bốn loại hỗ trợ) | 4 loại v6 đã học: công văn, thông báo, quyết định cá biệt, công điện |
| Rà thể thức | luật viết tay `scripts/the_thuc_nd30_v2.py`, không dùng mô hình | 95,7 điểm (94 đề cài một lỗi vào văn bản sạch) | **chỉ bản nháp soạn trong ứng dụng**; văn bản dán từ ngoài chưa mở, xem mục 7 |
| Trích thông tin | v6, kèm OCR Tesseract cho bản quét | 99,5 điểm (150 đề) | 4 trường: số ký hiệu, ngày, loại, trích yếu |

**Không làm ở bản 1**, kèm lý do:

- Hỏi đáp pháp luật, trò chuyện tự do, sửa nhiều lượt: chưa đo.
- Chỉ thị, kế hoạch, báo cáo: v6 chưa học; v7 có học nhưng chưa qua cổng (M9).
- Tìm lỗi thể thức bằng mô hình: 31,9 điểm, thua luật viết tay.
- Nhiều người dùng cùng lúc, máy chủ cấp tỉnh: chạy theo lô chỉ nhanh 1,3 lần và làm lệch đầu ra (M10.0).
- Windows, llama.cpp: chưa đo; đổi bộ chạy là phải chấm lại.
- Xuất .docx đủ lề, phông; ký số; nối hệ quản lý văn bản: ngoài nhiệm vụ lõi.
- Học từ dữ liệu người dùng: cần thoả thuận riêng.

## 3. Bốn lớp

```mermaid
flowchart TB
  U[Văn thư, chuyên viên] --> G
  subgraph MAC[Một chiếc Mac, không cần mạng]
    G[Bàn làm việc trên trình duyệt: Soạn nháp · Rà thể thức · Trích thông tin]
    G --> D[Điều phối: hàng đợi một việc một lúc]
    D --> L[Lõi tất định: nguồn sự thật bộ máy · tra cứu 24.874 văn bản · điền căn cứ · bộ kiểm trung thực · luật thể thức · chặn lặp · OCR]
    D --> M[Mô hình: Qwen3-8B 4-bit + v6, MLX]
    D --> N[Sổ nhật ký trong máy]
  end
```

1. **Bàn làm việc** (trình duyệt, chỉ mở ở `localhost`). Ba ô, mỗi ô một biểu mẫu. Kết quả luôn hiện kèm cờ kiểm.
2. **Điều phối** (máy chủ Python nhỏ trong máy). Xếp hàng, mỗi lúc một việc. Gọi đúng các hàm đường chấm đang dùng, không viết lại.
3. **Lõi tất định**. Mọi thứ không cần mô hình thì không dùng mô hình: `sot/bo_may.json`, `scripts/tra_cuu.py`, `scripts/dien_can_cu.py`, `scripts/kiem_trung_thuc.py`, `scripts/chan_lap.py`, luật thể thức, OCR.
4. **Mô hình**. Một bản v6 nạp sẵn, giải mã tham lam, phạt lặp 1,1. Chỉ làm hai việc: viết nháp và trích trường.

**Sổ nhật ký** ghi cho mỗi phiên: đầu vào, danh sách căn cứ đã đưa, bản nháp, cờ kiểm, bản người dùng chốt, thời gian. Từ đó tính mức người sửa trên mỗi bản nháp. Đây là số đo người thật đầu tiên của dự án. Nhật ký nằm trong máy, không gửi đi.

## 4. Luồng soạn nháp và ba điểm con người

1. Người nhập năm trường: loại, cơ quan, số ký hiệu, ngày, trích yếu. *(mục tiêu)*
2. Máy tra 8 văn bản ứng viên và chèn khối bộ máy theo ngày từ nguồn sự thật.
3. Mô hình viết nháp, có chặn lặp.
4. Máy điền số và ngày của căn cứ, chạy bộ kiểm và luật thể thức, gắn cờ.
5. Người soát căn cứ theo cờ, sửa, duyệt và ký. *(nghiệm thu)*

Điểm con người thứ ba là **chọn căn cứ trước khi viết** *(tiêu chuẩn)*. Nó nhắm vào đúng điểm yếu nhất (danh sách tra cứu chỉ đúng 8,5%), nhưng làm đổi lời yêu cầu so với đường đã chấm, nên chưa bật ở bản 1. Điều kiện bật: chạy 41 đề với danh sách chỉ gồm căn cứ đúng (mô phỏng người chọn đúng), đo bài sạch và căn cứ đúng chỗ, rồi mới đặt ngưỡng trên số đo đó.

## 5. Tiêu chuẩn nghiệm thu bản 1

| # | Đo gì | Cổng |
|---|---|---|
| A | Bản nháp từ ứng dụng so với đường chấm, 41 đề | trùng từng token 41/41 |
| B | Rà thể thức và trích thông tin so với đường chấm, 94 + 150 đề | đầu ra giống hệt |
| C | Chạy khi tắt mạng (`HF_HUB_OFFLINE=1`, tắt Wi-Fi) | cả ba ô chạy được, không có kết nối ra ngoài |
| D | Thời gian một bản nháp trên M1 Max | trung vị không quá 60 giây |
| E | Nhật ký | mỗi phiên đủ sáu mục, tính được mức sửa |

Dừng: A hoặc B không đạt thì không phát hành, vì khi đó số trên bảng xếp hạng không còn đúng cho sản phẩm.

## 6. Các mốc

- **K1 · Lõi và giao diện lập trình.** Bọc đường chấm thành ba hàm, qua cổng A, B, C.
- **K2 · Bàn làm việc.** Ba ô trên trình duyệt, qua cổng D, E.
- **K3 · Dùng thử.** 3 đến 5 văn thư thật, hai tuần. Thu mức sửa, đồng thời có người chấm nội dung và kiểm thông tin cá nhân.
- **Sau K3**, theo số đo: bật chọn căn cứ, thêm loại văn bản khi có mô hình qua cổng, cân nhắc Windows.

Giả định đang dùng: người dùng thử có Mac Apple Silicon từ 16 GB. Nếu khách chỉ có Windows thì K1 phải thêm bước đo lại trên llama.cpp trước mọi việc khác.

## 7. K1 · kết quả phần không cần mô hình (06/12)

Mã: `ban_soan_thao/loi.py` (ba hàm, lớp chặn đầu vào), `ban_soan_thao/kiem_k1.py` (cổng). Chạy `python3 ban_soan_thao/kiem_k1.py may_chua`:

| Phép thử | Kết quả |
|---|---|
| Lời yêu cầu soạn dựng từ năm trường trùng đề | 41/41 |
| Lời yêu cầu có tra cứu trùng đường chấm | 41/41 |
| Lời yêu cầu trích trùng đề | 150/150 |
| Điền căn cứ: từ bản 2.0 đã công bố ra đúng bản 2.1 đã công bố | 41/41 |
| Cờ "sạch" của sản phẩm trùng bộ kiểm trung thực | 41/41 |
| Rà thể thức trùng mốc luật | 94/94 |
| Chặn đầu vào (từ chối 3 loại chưa học, thiếu trường, sai ngày; cảnh báo 2026) | 9/9 |

Phần cần mô hình (cổng A, B phần trích, C) chạy trên Mac bằng `scripts/chay_k1_mac.sh`.

**Phát hiện làm hẹp phạm vi ô Rà thể thức.** Điểm 95,7 đo trên văn bản đã lọc sạch rồi cài đúng một lỗi. Đo thêm trên văn bản thật đã ban hành trong kho v7 (`kiem_k1.py bao_nham`, `ban_soan_thao/ket_qua_bao_nham_the_thuc.json`):

| Nguồn chữ | Văn bản | Bị báo ít nhất một lỗi |
|---|---|---|
| Bản quét qua OCR | 5.840 | 59,1% |
| PDF có lớp chữ sẵn | 727 | 25,3% |

Đọc tay 15 cờ trên nhóm lớp chữ sẵn: 13 là báo nhầm (lớp chữ thật ra là OCR nhúng, số ký hiệu có dấu cách "87 /2026/QĐ-UBND" bị đọc sai loại, phụ lục nằm sau chữ ký, bố cục hai cột), 1 là lệch nhỏ có thật ("Lưu: HS, VT"), 1 chưa rõ. Vậy với văn bản dán từ ngoài, phần lớn cờ là báo nhầm, và con số 95,7 không nói gì về trường hợp này.

Quyết định: ở bản 1, luật thể thức chỉ chạy trên bản nháp soạn trong ứng dụng (chữ sạch, biết trước loại và số ký hiệu, đúng cách điểm thể thức của T1 được chấm). Rà văn bản dán từ ngoài chỉ mở khi có số đo độ đúng của cờ trên văn bản thật: gán nhãn tay một mẫu cờ, sửa các luật báo nhầm nhiều, đo lại.

## 8. K1 · kết quả trên Mac (06/12): đạt

MacBook M1 Max 32 GB, mlx_lm 0.32.2, mlx 0.32.4. Số liệu: `ban_soan_thao/ket_qua_k1_mac.json`.

| Cổng | Kết quả |
|---|---|
| A1 · bản nháp thô trùng tệp 2.0 đã công bố | 41/41 |
| A2 · bản nháp sau điền căn cứ trùng tệp 2.1 đã công bố | 41/41 |
| B · trích thông tin trùng tệp v6 đã công bố | 150/150, đủ bốn trường 150/150 |
| C · kết nối ra ngoài trong lúc chạy | 0 |
| Thời gian một bản nháp, trung vị | 25,9 giây |
| Thời gian một lần trích, trung vị | 10,6 giây |

Hai điều rút ra khi chạy:
- Nạp mô hình bằng tên kho không chạy được khi không mạng (thư viện gọi Hugging Face để đối chiếu, và bản lưu trong máy lúc đó thiếu tệp trọng số). Sản phẩm tách bước chuẩn bị có mạng (`ban_soan_thao/chuan_bi.py`, một lần) và nạp mô hình bằng đường dẫn trong máy.
- Chạy lại ngày 06/12 ra đúng từng ký tự tệp ngày 26/11, tức đường suy luận tất định trên máy này với bản thư viện này. Đổi máy hoặc đổi bản mlx thì phải chạy lại cổng A.

K1 đóng. Mốc kế tiếp là K2 (bàn làm việc trên trình duyệt).

## 9. K2 · bàn làm việc trên trình duyệt (06/12): phần không cần mô hình

Thêm bốn tệp trong `ban_soan_thao/`, không thêm thư viện nào ngoài Python chuẩn.

| Tệp | Việc |
|---|---|
| `may_chu.py` | Máy chủ chỉ nghe ở 127.0.0.1. Một hàng đợi, một việc một lúc. Từ chối ngay ở cửa (422, có lý do) trước khi xếp hàng. Chặn mọi kết nối ra ngoài và đếm số lần bị chặn. |
| `trang.html` | Một trang duy nhất, không gọi tài nguyên ngoài. Bốn mục: Soạn nháp, Trích thông tin, Rà thể thức (chưa mở, ghi rõ lý do và số đo), Nhật ký. |
| `nhat_ky.py` | Sổ JSONL trong máy. Mỗi phiên hai sự kiện (tạo, chốt), đủ sáu mục: đầu vào, căn cứ đã đưa, bản nháp, cờ, bản chốt, thời gian. Mức sửa = 1 − tỷ lệ giống nhau theo từ giữa bản nháp và bản chốt. |
| `kiem_k2.py` | Cổng nghiệm thu K2, hai chế độ: `gia` (mô hình giả, máy nào cũng chạy) và `mac` (mô hình thật qua đường HTTP). |

Ba điểm con người trên màn hình Soạn nháp: điền năm trường (mục tiêu), đọc bảng cờ và danh sách tám căn cứ máy đã đưa cho mô hình (tiêu chuẩn), sửa rồi bấm Chốt (nghiệm thu). Bấm Chốt là lúc sổ ghi mức sửa.

Kết quả chế độ `gia`, 12/12 phép thử đạt (`ban_soan_thao/ket_qua_k2_gia.json`): trang không gọi tài nguyên ngoài; từ chối ngay Kế hoạch, Báo cáo, Chỉ thị, thiếu trường, sai ngày, văn bản rỗng; bốn việc gửi liền nhau xong theo đúng thứ tự vào và báo số việc đứng trước; bản nháp đi qua đường HTTP trùng từng ký tự tệp 2.1 đã công bố; chốt nguyên bản cho mức sửa 0, có sửa cho mức sửa lớn hơn 0; sổ đủ sáu mục ở mọi phiên đã chốt; Host lạ bị 403, yêu cầu không phải JSON bị 415.

Đã mở trang bằng Chrome không màn hình, đi hết bốn mục, không có lỗi trên bảng điều khiển ngoài mã 422 của lần từ chối cố ý.

Mô hình giả chỉ để thử máy chủ và giao diện: nó trả lại văn bản đã công bố cho đề trong bộ thử. Trang hiện dải "Chế độ thử giao diện" khi chạy với nó, để không ai nhầm với mô hình thật.

Còn lại của K2, chỉ chạy được trên Mac (`scripts/chay_k2_mac.sh`, khoảng 6 phút): 5 bản nháp và 5 lần trích qua đường HTTP với mô hình thật, đối chiếu từng ký tự với tệp đã công bố; cổng D đo thời gian từ lúc gửi tới lúc nhận qua máy chủ (trung vị không quá 60 giây); cổng E trên sổ thật; số kết nối ra ngoài bằng 0.

Chưa làm ở K2, để sau khi có số đo từ K3: nhập PDF hoặc ảnh quét (cần OCR), xuất .docx, chọn căn cứ trước khi viết. Thời gian trong múi giờ của máy; sổ không ghi tên người dùng.

Dùng hằng ngày sau khi K2 đạt: `bash scripts/mo_ban_soan_thao.sh` (thêm `--gia` để chỉ xem giao diện).

## 10. K2 · kết quả trên Mac (06/12): đạt

Số liệu: `ban_soan_thao/ket_qua_k2_mac.json`. Mô hình thật, mọi yêu cầu đi qua máy chủ.

| Cổng | Kết quả |
|---|---|
| Bản nháp qua HTTP trùng tệp 2.1 đã công bố | 5/5 |
| Trích qua HTTP trùng tệp v6 đã công bố | 5/5 |
| D · thời gian một bản nháp, trung vị | 27,0 giây (ngắn nhất 15,9, dài nhất 59,2) |
| Thời gian một lần trích, trung vị | 6,2 giây |
| E · nhật ký đủ sáu mục, mức sửa tính được | 1/1, chốt nguyên bản cho mức sửa 0 |
| Kết nối ra ngoài | 0 |

Lượt chạy đầu không đạt: cả 10 việc lỗi sau 3 đến 6 giây. Vòng làm việc khi đó chạy ở luồng phụ còn mô hình nạp ở luồng chính. Sửa: luồng chính nạp mô hình rồi chạy hàng đợi, máy chủ HTTP sang luồng phụ; sau khi sửa, cùng bộ đề chạy đạt. Phép thử máy chứa đã lọt lỗi này vì mô hình giả chạy ở luồng nào cũng được, nay mô hình giả cũng chỉ chạy ở luồng đã tạo ra nó, và có phép thử riêng xác nhận nó báo lỗi khi bị gọi sai luồng.

Lưu ý cho K3: bản nháp dài nhất trong 5 đề mất 59,2 giây. Cổng D đặt trên trung vị nên đạt, nhưng người dùng thật sẽ gặp những lần chờ gần một phút. Trang đã hiện số giây đang chạy; nếu K3 cho thấy người dùng bỏ giữa chừng thì việc kế tiếp là hiện chữ dần khi mô hình viết.

K2 đóng. Mốc kế tiếp là K3 (dùng thử với văn thư thật).

## 11. K3 · chuẩn bị (06/12)

Kế hoạch và tiêu chuẩn: `docs/k3_ke_hoach.md`. Tờ hướng dẫn cho người dùng thử: `docs/k3_huong_dan_dung_thu.md`.

Thêm vào sản phẩm để đo được K3, không đổi đường mô hình:
- Sổ ghi lần bị từ chối ở cửa (chỉ loại và lý do). Danh sách loại trên trang có thêm nhóm "Chưa hỗ trợ ở bản này", chọn vào thì máy báo chưa hỗ trợ và ghi nhận nhu cầu.
- Sự kiện chốt ghi thêm thời gian từ lúc có bản nháp đến lúc chốt.
- Nút "Chốt và sao chép" thay nút "Sao chép", để phiên chép sang Word không bị mất khỏi sổ.

Bộ tổng hợp `ban_soan_thao/k3_tong_hop.py` có bốn lệnh: `moc` (số mốc từ bộ đề), `xuat_so` (bản số không có chữ của văn bản), `bao_cao` (gộp các máy, ra kết luận theo luật), `phieu` (phiếu chấm cho người thật). Phép thử `ban_soan_thao/kiem_k3.py` đạt 11/11, gồm phép thử bản số không lọt chữ và luật kết luận ở từng vùng, ở biên.

Số mốc đo trước: viết lại bản nháp để ra đúng văn bản thật cần mức sửa trung vị 0,715; lấy một văn bản thật khác cùng loại ra sửa là 0,861. Khoảng cách rõ ở quyết định và công văn (khoảng 0,18), ít ở công điện và thông báo (khoảng 0,05). Người soạn vẫn phải viết lại phần lớn, nên cần dự liệu việc kế tiếp sau K3 là thêm đầu vào cho ô soạn.

