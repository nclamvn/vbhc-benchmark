# Nguồn của kho luật

- `nguon.jsonl`, `nguon_bo_sung.jsonl`: biển đảo, biên giới, Hiến pháp, sắp xếp đơn vị hành chính (xem QĐ-67 trở đi trong DECISIONS.md).
- `dan_su.jsonl`, `dan_su_so.json`: dựng bằng `scripts/dung_kho_dan_su.py` từ hai bộ dữ liệu công khai trên Hugging Face, giấy phép CC-BY-4.0:
  [th1nhng0/vietnamese-legal-documents](https://huggingface.co/datasets/th1nhng0/vietnamese-legal-documents) (chép từ vbpl.vn) và
  [vohuutridung/vietnamese-legal-documents](https://huggingface.co/datasets/vohuutridung/vietnamese-legal-documents) (chép từ thuvienphapluat.vn).
  Trường `doi_chieu` là 2 khi hai bản trùng chữ. Luật Đất đai 2024, Luật Hôn nhân và gia đình 2014, Công văn 02/TANDTC-PC và phần Luật 85/2025 sửa mới có một bản.
- Án lệ 16, 26, 55: tóm tắt bằng lời của hệ thống, không phải nguyên văn.
- Đây không phải bản chính thức. Khi dùng cho hồ sơ thật phải đối chiếu Công báo hoặc cơ sở dữ liệu quốc gia về văn bản pháp luật.
