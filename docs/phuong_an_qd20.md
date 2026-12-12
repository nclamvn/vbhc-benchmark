# Phương án sau QĐ-19: làm thật tốt một mô hình nhỏ

Ngày 08/12/2026. Tài liệu này là kết quả một vòng nghiên cứu và phản biện do AI thực hiện theo QĐ-19, không có người chấm. Cách làm: sáu agent nghiên cứu độc lập, mỗi agent một mảng (mô hình gốc, phương pháp huấn luyện, dữ liệu và đầu vào, tra cứu, đánh giá và cổng AI, chạy trong máy); người tổng hợp viết bản nháp; hai agent phản biện không tham gia viết nháp, một kiểm chứng nguồn, một đứng về phía người dùng và chi phí. Mọi khẳng định lấy từ web được ghi mức tin cậy ở mục 6. Các con số ở mục 1 là đo trong kho này, chạy lại được.

## 1. Bốn phép đo mới trong kho

| Phép đo | Kết quả | Chạy lại |
| --- | --- | --- |
| Thử răng bộ che thông tin cá nhân của kho: cài 1.080 thông tin giả, 27 cách viết | Bắt 55,2%. Lọt hoàn toàn: họ tên không có "ông/bà", số di động có chấm hoặc có cách, 12 số trần, "ở tại", "HKTT:", "SN 1980", số tài khoản, biển số | `python3 scripts/thu_rang_pii.py` |
| Cùng phép thử, thêm lớp luật bổ sung | Bắt 91,9%; phần còn lọt là họ tên đứng trần (72,8%). Chín nhóm đối chứng còn nguyên, trừ mã số doanh nghiệp 10 số bị chính bộ che cũ coi là số điện thoại. **Con số này chưa độc lập**: luật bổ sung được viết sau khi nhìn bộ cài. Phép thử độc lập ở mục 1.1 | như trên |
| Quét kho v4 đã công bố bằng lớp bổ sung | 7 văn bản có ngày sinh cạnh họ tên trong bảng (đã vá, 35 chỗ); 32 biển số trong 18 công điện; 2 số di động cạnh tên cơ quan; 13 mã số doanh nghiệp bị che nhầm | `ket_qua/thu_rang/pii_quet_kho_v4.json` |
| Độ phủ chỉ mục viện dẫn trên 41 đề soạn | 38 trên 88 viện dẫn quy phạm trong văn bản thật (43,2%) không có trong chỉ mục: 22 là luật và nghị quyết của Quốc hội, 15 là nghị định, thông tư trước 2020. 13 trên 41 đề dính | `python3 scripts/do_do_phu_chi_muc.py` |

Hai hệ quả. Cổng che thông tin cá nhân trước đây chưa từng được thử răng và hoá ra thủng gần một nửa với các cách viết ngoài khuôn, đúng loại rủi ro QĐ-19 nêu. Và điểm yếu "căn cứ đúng chỗ 56,2%" phần lớn là do chỉ mục thiếu văn bản chứ không phải do xếp hạng kém, nên đổi mô hình nhúng lúc này là sửa sai chỗ.

### 1.1 Phép thử độc lập cho cổng thông tin cá nhân

Một agent khác, không được đọc mã bộ che, viết 160 câu cài (8 nhóm, mỗi nhóm 20) và 60 câu đối chứng dễ bị che nhầm. Chạy lại: `python3 scripts/thu_rang_pii.py --doc-lap ket_qua/thu_rang/bo_cai_doc_lap.json`.

| | Bộ che của kho | Thêm lớp bổ sung |
| --- | --- | --- |
| Bắt được | 53/160 = 33,1% | 89/160 = 55,6% (khoảng Wilson 95%: 47,9–63,1) |
| Họ tên | 3/20 | 5/20 |
| Địa chỉ | 4/20 | 6/20 |
| Ngày sinh | 4/20 | 6/20 |
| Số điện thoại | 13/20 | 16/20 |
| Số định danh | 12/20 | 15/20 |
| Thư điện tử | 17/20 | 17/20 |
| Tài khoản ngân hàng | 0/20 | 9/20 |
| Biển số xe | 0/20 | 15/20 |
| Đối chứng còn nguyên | 60/60 | 60/60 |

Ba điều rút ra.

- Cùng một lớp luật, người viết luật tự thử thì ra 91,9%, người khác ra đề thì còn 55,6%. Đây là lý do luật 2 của QĐ-19 (người chấm độc lập với người làm) không phải thủ tục.
- Luật viết tay không che nổi thông tin cá nhân của người dân: tên trong bảng, tên không danh xưng, tên dân tộc thiểu số, chữ mất dấu do OCR, địa chỉ không từ khoá, ngày sinh viết chữ. Cần một lớp mô hình (nhận diện thực thể tiếng Việt cộng một lượt LLM), và lớp đó phải qua một bộ cài độc lập MỚI. Bộ cài hôm nay đã lộ với người viết luật, chỉ còn dùng để dò, không dùng để nghiệm thu nữa.
- Kho v4 đã công bố ít chịu ảnh hưởng hơn con số trên gợi ra, vì phần lớn là văn bản trung ương ít dữ liệu người dân: quét các cách viết bị lọt chỉ thấy thêm 2 ngày sinh viết chữ của cán bộ. Nhưng corpus v7 (nhiều văn bản cấp tỉnh, cấp xã) **không được công bố** cho tới khi cổng mới đạt ngưỡng. Ngưỡng nghiệm thu đề nghị: cận dưới Wilson từ 95% cho từng nhóm, đối chứng che nhầm không quá 2%.

## 2. Phương án đã sửa sau phản biện

Hai tuyến chạy song song. Tuyến sản phẩm là việc tất định, rẻ, người dùng thấy ngay. Tuyến mô hình đi theo thứ tự đo trước, huấn luyện sau.

### Tuyến sản phẩm

1. Chữ hiện dần và cache phần prompt cố định (mlx-lm đang dùng đã hỗ trợ).
2. Xuất tệp .docx đúng thể thức NĐ 30. Người soạn phải đưa bản thảo vào hệ thống quản lý văn bản; không có tệp Word thì cải tiến mô hình không ai thấy.
3. Bắt đầu từ văn bản cũ hoặc văn bản đến (.docx, PDF có lớp chữ). Đây là thứ người soạn có sẵn trong tay; "ý chính 3–8 gạch đầu dòng" thì không.
4. Kiểm thể thức trên tệp người dùng tự soạn, dùng bộ luật sẵn có. Chạy mọi máy, không cần mô hình.
5. Một trang hồ sơ cho bộ phận công nghệ thông tin: nguồn gốc mô hình, giấy phép, mã băm, không mở cổng ra ngoài máy, nhật ký tắt mặc định và nằm ngoài thư mục đồng bộ đám mây, ghi rõ không dùng cho văn bản mật.
6. Đo GGUF trên máy Windows không GPU rời. Đây là cổng, không phải việc để sau: nếu máy công vụ phổ biến chạy 8B mất vài phút một bản nháp thì phải có bản từ 4B trở xuống. Nếu GGUF trên Mac ngang MLX thì chỉ phát hành một định dạng.

### Tuyến mô hình

**Bước A. Thước đo (trước mọi lượt huấn luyện).**
- Bộ đề soạn từ 41 lên khoảng 200, chia theo cụm gần trùng và theo thời gian; so sánh ghép cặp; khoảng tin cậy Wilson hoặc Bayes.
- Thước chính là **công ròng** = (số từ người dùng phải gõ ở đầu vào + số từ phải viết lại) chia số từ văn bản. Thước cũ "tỷ lệ viết lại" thưởng cho việc chép đáp án vào đầu vào.
- Đối chứng tất định bắt buộc: dán đầu vào vào khuôn, không dùng mô hình. Mô hình phải thắng đối chứng này.
- Cổng AI chấm nội dung chỉ dùng cho chiều đã qua thử răng. Thử trước với lỗi dữ kiện (tráo số, ngày, cơ quan; thêm câu bịa) và hai đối chứng (diễn đạt lại, độn dài), mỗi cặp chấm hai thứ tự, thêm một giám khảo khác họ mô hình. Ngưỡng đặt trước: bắt từ 90% lỗi cài, báo nhầm không quá 10%. Chiều "thiếu ý" và "lạc đề" giao cho bộ tất định ô dữ kiện.

**Bước B. Ba phép thử không huấn luyện.**
- Đầu vào: ba nhánh trên cùng bộ đề gồm 5 trường như hiện nay; văn bản cũ gần nhất cùng cơ quan cộng một dòng thay đổi; văn bản đến cộng bút phê. Đo công ròng.
- Tra cứu: nạp bộ vbpl (171.556 văn bản, có bảng quan hệ, CC BY 4.0) để lấp 43,2% thiếu; thêm bảng đồng viện dẫn từ 7.876 văn bản, đo bỏ-một-ra; đo recall@8 và recall@50. Mô hình nhúng chỉ thử khi căn cứ đã nằm trong chỉ mục mà vẫn bị xếp thấp. Chỉ mục phải mang cờ hiệu lực và dòng "dữ liệu đến ngày…".
- Mô hình gốc từ 9B trở xuống: Qwen3.5-9B, Qwen-SEA-LION-v5-9B, Gemma 4 E4B so với Qwen3-8B, tắt chế độ suy nghĩ, nén 4-bit, đo bộ nhớ và tốc độ. Chỉ đổi gốc khi một lượt LoRA ngắn cùng dữ liệu cho thấy hơn.

**Bước C. Huấn luyện trên GPU thuê, đổi từng yếu tố một.**
- Lượt 0: đúng cấu hình và dữ liệu của VBHC v1 nhưng học hết dữ liệu (lượt trên Mac mới học khoảng một phần tư). Đây là mốc.
- Lượt 1: LoRA mọi lớp, dò ba mức tốc độ học. Lượt 2: dữ liệu v8, làm mẫu 1.500 ví dụ trước, đầu vào theo nhánh thắng ở bước B, có ví dụ để trống có đánh dấu khi thiếu dữ kiện. Đích luôn là văn bản thật.
- Tách bước chọn căn cứ (đầu ra khoá trong danh sách ứng viên) khỏi bước viết.
- So hai cách đưa về máy: gộp rồi nén, và gắn LoRA vào gốc đã nén.

## 3. Không làm, hoặc để sau

Biến thể LoRA và tinh chỉnh toàn bộ; ColBERT, SPLADE; tra cứu nhiều vòng do mô hình điều khiển; speculative decoding; vòng tranh luận nhiều agent cùng họ mô hình; cho mô hình viết lại văn bản đích; mô hình trên khoảng 9B. Để sau: GRPO dùng bộ kiểm làm thưởng; so mức nén 4-bit với 8-bit; OCR lại kho bằng PaddleOCR-VL.

## 4. Người tổng hợp đã sai ở đâu

- Bản nháp xếp việc vá kho đã công bố chung vào một đợt một tuần. Cả hai phản biện xếp nó lên đầu. Đã vá trong ngày.
- Phép thử "thêm ý chính vào đầu vào" trong bản nháp không thể thất bại, vì ý chính rút từ chính đáp án. Đã thay bằng công ròng có đối chứng.
- Bản nháp đo trên máy của người làm dự án, không phải máy của người dùng. Đã kéo phép đo Windows lên làm cổng.
- Trước vòng này, người tổng hợp từng đề xuất tăng cường học bằng bộ kiểm và tra cứu nhiều vòng làm việc đầu tiên. Bằng chứng tìm được không ủng hộ cả hai.

## 5. Ba việc thuộc về con người

1. Tiêu chuẩn: biển số xe trong công điện tai nạn và số di động in cạnh tên cơ quan có phải thông tin cần che không; có xoá bản cũ khỏi lịch sử Git không (bản vá hôm nay chỉ sửa bản hiện hành).
2. Dữ liệu đầu vào: người dùng thử là ai, máy gì. Phương án đang giả định máy Windows văn phòng là máy đích.
3. Nghiệm thu chi: thuê GPU cho bước C, ước 40–150 USD.

## 6. Mức tin cậy của các nguồn

Phản biện kiểm chứng đã mở lại tám nguồn chính.

| Khẳng định | Kết luận kiểm chứng |
| --- | --- |
| Bộ vbpl 171.556 văn bản, 1.033.255 cạnh quan hệ, CC BY 4.0 (huggingface.co/datasets/th1nhng0/vietnamese-legal-documents) | Đúng. 732 văn bản thiếu nội dung; ảnh chụp ngày 23/07/2026 |
| "LoRA Without Regret" (thinkingmachines.ai/blog/lora, 09/2025) | Đúng. Thử trên dữ liệu tiếng Anh |
| arXiv 2602.04998: biến thể LoRA chênh 1–2% khi dò tốc độ học | Đúng |
| Zalo Legal: BM25 79,39, lai 91,67 (aclanthology.org/2026.findings-eacl.110) | Đúng một phần. Nhúng đơn đã 91,04; bài toán là câu hỏi sang đoạn luật, khác bài toán của dự án |
| AUDIT: cài lỗi bằng LLM hỏng 81%, lỗi dữ kiện 2% (neurips.cc/virtual/2026/161258) | Đúng một phần. Là bài ở workshop; chiều đầy đủ và liên quan hỏng 100% |
| PhantomFill: mô hình bịa khi thiếu dữ kiện (arXiv 2607.20492) | Đúng một phần. 10 trên 13 mô hình; tiếng Anh, chưa tinh chỉnh |
| arXiv 2505.20276: 8-bit mất 0,8%, 4-bit mất tới 59% | Số đúng, khó chuyển: ngữ cảnh trên 64K token, không đo MLX hay GGUF |
| SEA-LION v5 Qwen 9B đạt 68,13 tiếng Việt trên SEA-HELM | Không xác nhận được điểm. Giấy phép MIT đúng; thẻ ghi 10B tham số, bật suy nghĩ mặc định |

Chưa ai kiểm lại: arXiv 2503.01747, 2408.04614, 2605.17639, 2604.01849, 2412.06272, 2606.21553, 2502.08788, tài liệu Unsloth, thẻ OpenMed. Các mục dựa vào chúng đều có phép thử bác bỏ riêng trên dữ liệu của dự án trước khi tiêu tiền.

Giới hạn của cả vòng: không có khảo sát trực tiếp nào về cách người soạn văn bản làm việc; các nhận định về người dùng là suy luận từ phân công trong NĐ 30. Điều này chỉ người dùng thử thật mới trả lời được.

## 7. Triển khai đợt 1 (08/12/2026, chiều)

### 7.1 Chỉ mục viện dẫn mở rộng (M11)

Thêm 19.255 văn bản quy phạm trung ương từ bộ dữ liệu mở vbpl.vn (CC BY 4.0) vào chỉ mục tra cứu, kèm ngày hết hiệu lực; 4.756 văn bản đã có được bổ sung loại, cơ quan và ngày hết hiệu lực. Chỉ mục chấm điểm cũ giữ nguyên để số liệu cũ vẫn so được. Bật bằng `VBHC_TRA_CUU=m11`; mặc định giữ nguyên, đầu vào cũ trùng từng byte.

| | Chỉ mục cũ | Chỉ mục mở rộng |
| --- | --- | --- |
| Độ phủ viện dẫn quy phạm, 41 đề | 75,3% | 98,7% |
| Tra đúng trong 8 gợi ý, 41 đề | 36,4% | 61,0% |
| Tra đúng trong 8 gợi ý, 20 văn bản mới nhất | 23,7% | 36,8% |

Chạy lại: `python3 scripts/m11_chi_muc_mo_rong.py do`. Đo đầu-cuối với mô hình thật cần Mac: `scripts/chay_m11_mac.sh`, chấm bằng `scripts/m11_cham.py`; cổng đặt trước trong tệp đó. Chưa chạy.

### 7.2 Thước đo công ròng

`python3 scripts/do_cong_rong.py`, 30 đề có văn bản thật đủ dài.

| Cách bắt đầu | Công ròng (gõ đầu vào + gõ thêm) / số từ văn bản thật |
| --- | --- |
| Dán khuôn, không mô hình | 0,977 |
| Bản nháp VBHC v1 8B, giao thức 2.1 | 0,817 |
| Văn bản cũ cùng loại, cùng cơ quan, trích yếu gần nhất | **0,596** |

Mô hình thắng dán khuôn ở 30/30 đề nhưng thua "lấy văn bản cũ ra sửa" ở 27/30 đề nếu chỉ tính công gõ. Văn bản cũ phải xoá nhiều hơn (788 so với 450 từ); nếu một từ xoá tốn bằng nửa từ gõ thì cả ba cách ngang nhau. Chưa ai đo được xoá tốn bao nhiêu so với gõ; chỉ người dùng thử thật (K3) trả lời được.

Hệ quả cho phương án: tính năng "bắt đầu từ văn bản cũ" ở tuyến sản phẩm có bằng chứng ủng hộ, và nhánh đầu vào "văn bản cũ cộng một dòng thay đổi" ở bước B là nhánh phải thử trước.

### 7.3 Cổng thông tin cá nhân: lớp mô hình và phép thử mù

Thêm lớp mô hình OpenMed-PII-Vietnamese-BigMed-Large-278M (Apache-2.0, chạy CPU) cộng luật lọc tất định giữ tên cán bộ, tên cơ sở mang tên người, số hiệu văn bản. Chỉnh trên bộ cài thứ nhất (đạt 160/160 sau khi chỉnh) và 60 văn bản thật; đóng băng ở commit ce01f55; rồi mới mở bộ cài thứ hai (240 câu cài, 80 đối chứng, một agent khác viết, không đọc mã).

| Bộ cài thứ hai (mù) | Bắt được | Đối chứng còn nguyên |
| --- | --- | --- |
| Bộ che của kho | 69/240 = 28,8% | 78/80 |
| Thêm luật bổ sung | 124/240 = 51,7% | 78/80 |
| Thêm lớp mô hình | **182/240 = 75,8%** (Wilson 95%: 70,0–80,8) | 74/80 |

Từ 100% trên bộ đã chỉnh xuống 75,8% trên bộ mù: chỉnh theo bộ thử là học thuộc bộ thử. Cổng **chưa đạt** ngưỡng nghiệm thu đề nghị (cận dưới Wilson từ 95% từng nhóm). Nhóm yếu nhất là ngày sinh (17/30) và họ tên (18/30). Phần lọt gồm cả dạng hiếm (số đọc bằng chữ, chữ cách rời, ngày âm lịch) lẫn dạng thường gặp (họ tên viết hoa toàn bộ, tên dân tộc thiểu số không danh xưng, ngày sinh trong cột bảng). Che nhầm 6/80: mã số thuế, tên thẩm phán, kiểm sát viên, trưởng đoàn thanh tra, công chức hộ tịch, tên tàu.

Quyết định đi kèm: corpus v7 tiếp tục không công bố. Bộ cài thứ hai từ nay là bộ dò; vòng sau cần bộ cài thứ ba chưa ai thấy. Hướng tiếp theo là một lượt LLM đọc từng đoạn có dấu hiệu bảng hoặc biểu mẫu, và tinh chỉnh mô hình nhận diện trên câu hành chính tiếng Việt, đo lại bằng bộ mù mới.

Quét thử 60 văn bản thật của kho v4 với lớp mô hình: thêm 14 chỗ che, phần lớn che nhầm vô hại (biến công thức, tên huyện, địa chỉ hội trường). Chưa chạy lớp mô hình trên toàn bộ kho v4: mất khoảng 6 giờ trên máy làm việc hiện tại.

## 8. Triển khai đợt 2 (08/12/2026, trưa)

Tuyến sản phẩm, đã làm: nhật ký tắt mặc định và chuyển khỏi Documents; chữ hiện dần; tải .docx đúng thể thức; ô Từ văn bản cũ; bàn soạn thảo dùng chỉ mục mở rộng. Chi tiết và số kiểm ở QĐ-23.

Tuyến mô hình, bước A: bộ đề mở rộng 153 đề (`m12/`, `scripts/m12_bo_de.py`), bộ chấm `scripts/m12_cham.py`, mốc không mô hình đã có; mốc mô hình chờ lượt Mac.

Còn lại của phương án: hồ sơ cho bộ phận CNTT; đo trên Windows không GPU (cần một máy Windows); thử răng cổng AI chấm nội dung; ba nhánh đầu vào và mô hình gốc từ 9B trở xuống (cần lượt Mac); huấn luyện trên GPU thuê (chờ duyệt chi).

## 9. Kết quả Mac đợt 2 và đính chính (08/12/2026, chiều)

Mốc VBHC v1 8B trên 153 đề: bài sạch 92,2%, căn cứ đúng chỗ 44,6%, phủ 22,8%. Công ròng: mô hình 0,763, văn bản cũ gần nhất 0,676, dán khuôn 0,956 (150 đề).

Đính chính mục 7.2: đối chứng văn bản cũ khi đó bỏ sót mọi đề công văn do lấy sai mã cơ quan. Số đúng trên 41 đề là mô hình 0,807, văn bản cũ 0,627 (40 đề). Chi tiết ở QĐ-24.
