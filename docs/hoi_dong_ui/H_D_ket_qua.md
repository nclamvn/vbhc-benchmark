# H_D · Bộ suy nhãn `suy_ban_hanh_v0.2`, `doi_chieu.js` và ba răng

Kỹ sư D, ngày 10/12/2026. Nhãn của mọi số đo: **AI kiểm**, không có người chấm. Chưa commit.

**Phạm vi dữ liệu.** Chỉ chạy trên tập phát triển, gồm 18 văn bản ghi trong `scripts/bo_nhan/tap_phat_trien.json`:
- 6 văn bản pilot của H_B;
- 9 văn bản H_C đã mở;
- 3 công điện điều phối bổ sung qua `docs/bo_nhan/phat_trien_them.json`.

Tôi không mở PDF nào thuộc `docs/bo_nhan/mau_kiem.json`. `suy_nhan.py` và `dung_dau_vao.py` tự từ chối nếu docid hoặc sha256 của tệp nằm trong mẫu kiểm.

**Phiên bản dùng khi đo**

| Thành phần | sha256 |
|---|---|
| `vb.js` (không sửa) | `8d9d15a38d500f71…` |
| `suy_nhan.py` | `db965616accc9b0d…` |
| `doi_chieu.js` | `7bf6fa21b1a9aa6d…` |
| `dung_dau_vao.py` | `80d2ce79977b34b3…` |
| `anh_xa.json` | `79ea1843dcd0eaaf…` |
| `tham_so_nhap_m12.json` | `a13ef5038b0c21ab…` |

Công cụ khác: pdfplumber 0.11.10, node v22, LibreOffice 24.2.7.2.

## 1. Kết quả ba răng (ngưỡng đặt trước, không nới)

| Răng | Kết quả | Số đo |
|---|---|---|
| 1. `rang_doi_chieu` | **ĐẠT** | Bắt 200/200 lỗi cài: đổi vai 67/67, dời ranh giới 67/67, xoá khối 66/66. Thêm phép đối chứng chống báo nhầm (chặt hơn yêu cầu): 0/50 thay đổi vô hại bị báo sai. |
| 2. `rang_vong_biet_truoc` | **ĐẠT** | 486/488 khối `chac` đúng (99,59%, ngưỡng 99%). Có 20 cây (CV 6, TB 6, QĐ 4, CĐ 4), trong đó 3 cây là biến thể lệch: nơi nhận cỡ 14, Điều đậm cả dòng, căn cứ in đứng. |
| 3. `rang_dong_thuan` | **ĐẠT** | Bộ 1 → bộ 2: 564/565 (99,82%). Bộ 2 → bộ 1: 574/574 (100%). Ngưỡng 97% áp cho cả hai chiều. |

**Ghi chú về răng 2.** Hai khối sai đều ở cây CĐ M12-0090: hai mục dưới dòng "… điện:" bị gán `doan` thay vì `dien_muc`.

**Ghi chú về răng 3.**
- Bộ thứ hai `doc_lap_v1` được đọc từ `/tmp/e_dev/out`, chỉ dùng đầu ra.
- Bộ này **thiếu 615_tb-vpcp** và có thừa 591_tb-vpcp, là văn bản ngoài tập phát triển. Cả hai đều không được tính và được báo riêng.

## 2. Nhãn trên 18 văn bản phát triển (chỉ khối phần chính, bỏ `khac`)

| Loại | `chac` | `vua` | `khong_ro` |
|---|---|---|---|
| Công văn (5) | 169 | 5 | 2 |
| Thông báo (5) | 204 | 6 | 2 |
| Quyết định (5) | 242 | 4 | 1 |
| Công điện (3) | 0 | 0 | 158 |

**Phụ lục.** Có 2 khối `pl_tieu` (`khong_ro`). Phần còn lại của phụ lục là khối `khac` gắn `phan: "phu_luc"`, mỗi trang một khối; tn-80768 có 34 trang phụ lục.

**Công điện.** Cả 3 công điện bổ sung đều là **bản quét có lớp chữ OCR**: Creator là PaperStream Capture, không có phông đậm hay nghiêng. Theo luoc_do.md, độ tin tối đa của loại tệp này là `vua`. Ở đây bộ suy không nhận ra phần đầu, nên mọi khối đều là `khong_ro`. Vì vậy chưa có công điện lớp chữ thật nào để chỉnh luật; phần luật cho công điện chỉ được thử qua răng 2.

**Kiểm bất biến** trên cả 18 tệp, kết quả 0 vi phạm:
- không khối nào có `dua_vao_chu` mà lại `chac`;
- không khối ký nào nằm ở phụ lục;
- vai đều thuộc bộ vai của luoc_do;
- tệp nào cũng có `bbox`, `trang`, `phan` và `dau_hieu` dạng số.

**Hai bộ suy trên mẫu số.** Không có khối nào hai bộ khác vai. Có 10–13 khối khác ranh giới; số này được tính là bất đồng.

**Đối chiếu `vb.js`** (chỉ để chẩn đoán, không tính điểm). Mẫu số khoảng 550 khối.

| Đầu vào | Vai | Ranh giới | Văn bản thấp nhất | Sai vai không cờ | Cổng |
|---|---|---|---|---|---|
| layout | 96,9% | 96,9% | — | 4 | KHÔNG KẾT LUẬN |
| nháp m12 | 80,1% | 85,3% | 51% | 1 | KHÔNG KẾT LUẬN |
| nháp không dòng trống | 80,1% | 83,9% | — | 1 | KHÔNG KẾT LUẬN |

- Cả ba dòng đều KHÔNG KẾT LUẬN vì công điện có 100% khối `khong_ro`.
- Ở kiểu layout, 4 khối sai vai không cờ là:
  - 3207: địa danh ngày tháng bị gán thành `co_quan`;
  - 4869: V/v bị gán thành `doan`;
  - 5147: 2 mục Kính gửi bị gán thành `doan`.
- Ở kiểu nháp, `vb.js` gắn `khong_nhan_ra_phan_dau` cho mọi văn bản cấp tỉnh. Phần đầu ở đó chỉ cách cột một dấu cách, giống m12 (137/153 bản nháp).

## 3. Cách lấy tham số kiểu nháp m12

`thong_ke_m12.py` đo trên 153 bản nháp thật (`ket_qua/m12/p20_v6_m11.jsonl`, trường `tra_loi`) rồi ghi ra `tham_so_nhap_m12.json`. Các số đo chính:

| Tham số | Giá trị đo được |
|---|---|
| Số dấu cách cách cột ở phần đầu | 1: 137 bản; 3: 3; 4: 1; 15: 12 |
| Tiền tố "—————" ở dòng tiêu ngữ | 89,5% |
| Dòng trống sau Số/V/v | 99,3% |
| Bản nháp có thụt thân | 9,2% |
| Dòng trống ở ranh giới đoạn | 63,2% |
| Dòng trống giữa câu | 0,3% |
| "Nơi nhận:" cùng dòng chức vụ | 100% |
| Số dấu cách cách cột ở phần cuối | 1: 111 bản; 40: 9; 52: 1 |
| Dòng trống giữa các mục nơi nhận | 71,9% |
| Dòng trống trước họ tên | 92,6% |

**Chỗ đặt dòng trống.** Dòng trống chỉ đặt ở chỗ PDF có khoảng hở dọc, nghĩa là khoảng cách hàng lớn hơn trung vị của trang cộng 2,5 pt. Đây là tín hiệu giãn đoạn do văn thư đặt, và bộ suy không dùng nó. Dòng trống được đặt với các xác suất ở bảng trên, hạt giống `docid|nhap_m12|20261210`. Tôi **không** dựa vào chỗ bộ suy mở đoạn.

**Đo kiểm rò rỉ.** Trong phần chính có 375 dòng trống. 371 dòng rơi đúng ranh giới khối nhãn và 4 dòng nằm trong một đoạn. Số dòng trống này phủ khoảng 49% số ranh giới; phần còn lại `vb.js` phải tự tách.

**Kiểu layout** dùng đầu ra thật của `pdftotext -layout`, chỉ bỏ các cụm dòng chữ của dấu ký số.

## 4. Giới hạn còn lại

1. **Công điện chưa được kiểm trên PDF lớp chữ thật**, vì 3 tệp bổ sung đều là bản quét. Răng 2 cho thấy mục "- …" dưới dòng "… điện:" có thể bị gán `doan` khi danh sách sát lề.
2. **Bản quét OCR:** mọi khối là `khong_ro`, vì luật vai dựa vào phông đậm và nghiêng. Chưa có chế độ suy theo chữ cho bản quét. Nếu mẫu kiểm có bản quét thì loại đó sẽ ra KHÔNG KẾT LUẬN; nên dùng văn bản dự phòng.
3. **Răng 2 chạy với Liberation Serif** thay Times New Roman, cùng số đo nhưng khác tên phông. Cây đáp án do `vb.js` dựng nên có thể thiên về những cấu trúc `vb.js` nhận ra được.
4. **Đồng thuận hai bộ rất cao** (99,8–100%). Hai bộ do cùng họ AI viết và đều đọc cùng đặc tả, nên có thể có điểm mù chung, ví dụ ô 12 cùng dòng "Lưu". Đây vẫn chưa phải người kiểm.
5. **Bản nháp giữ ngắt dòng theo hàng PDF.** 29% số đoạn một dòng trong m12 chưa được mô phỏng.
6. **Phần `dau_hieu.can` của ô phần đầu và phần cuối** được tính theo trang, nên ra "trai/phai", không theo cột.
7. **Hàng nằm trong bảng ở phần thân** được ghi `khac`/`khong_ro`. Tôi đã loại lưới giả do tô nền từng chữ (599 trang 5).
8. **Quy ước KHÔNG KẾT LUẬN** đang tính tỉ lệ `khong_ro` trên khối phần chính, không tính phụ lục và `khac`. Văn bản bị thiếu nhãn bộ 2 được báo riêng (`thieu_nhan2`), không tính là bất đồng.

## 5. Lệnh chạy lại

```sh
cd /home/claude/vbhc-benchmark
sh scripts/bo_nhan/chay_phat_trien.sh /home/claude/hoi_dong/H_D/ra /tmp/e_dev/out   # mã thoát ≠ 0 nếu một răng HỎNG
python3 -I scripts/bo_nhan/thong_ke_m12.py > scripts/bo_nhan/tham_so_nhap_m12.json  # đo lại tham số m12
```

Kết quả nằm trong `/home/claude/hoi_dong/H_D/ra/`:
- `nhan/` là các tệp nhãn;
- `dau_vao/` là 3 đầu vào cho mỗi văn bản;
- `doi_chieu_*.json`;
- `rang_*.json`.

Chạy lại cho kết quả trùng nhau (đã thử hai lần).
