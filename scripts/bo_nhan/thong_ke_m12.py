#!/usr/bin/env python3
"""Đo tham số "kiểu nháp m12" từ 153 bản nháp thật (ket_qua/m12/p20_v6_m11.jsonl, trường `tra_loi`).

Tham số này dùng cho `dung_dau_vao.py` (đầu vào kiểu (b) "nháp m12"). Nó được đo trên bản nháp mô hình,
KHÔNG suy từ PDF hay từ bộ suy nhãn, để chỗ đặt dòng trống không mớm ranh giới vàng (H_C §2a.2).

Cách đo (mỗi dòng của JSON ra là một tham số; `n` là cỡ mẫu, `dem` là số lần gặp):
- `cach_cot_dau`: số dấu cách ngay trước "CỘNG HÒA/HOÀ" ở dòng có Quốc hiệu (phân bố).
- `ke_dau_tien_to`: tỉ lệ bản nháp có dòng thứ hai bắt đầu bằng ≥3 ký tự kẻ (—, _, ―, -) rồi tới Tiêu ngữ.
- `ke_dau_rieng`: tỉ lệ bản nháp có một dòng chỉ gồm ký tự kẻ trong 6 dòng đầu.
- `ke_sau_trich_yeu`: tỉ lệ bản nháp TB/QĐ có dòng chỉ gồm ký tự kẻ ngay sau khối tên loại + trích yếu.
- `trong_sau_dau`: tỉ lệ có dòng trống ngay sau dòng có "Số:" (hoặc ngay sau khối V/v).
- `thut_than`: tỉ lệ bản nháp mà ≥ 30% số dòng thân bắt đầu bằng dấu cách.
- `trong_giua_doan`: P(dòng trống | ranh giới đoạn) trong thân. "Ranh giới đoạn" ước bằng: dòng trước kết thúc
  bằng . ; : ! ? hoặc dòng sau mở bằng dấu hiệu đầu mục (1. a) - + Điều Căn cứ I.).
- `trong_trong_cau`: P(dòng trống | không phải ranh giới đoạn) — dòng trống chen giữa câu.
- `trong_giua_cau_that`: P(dòng trống | dòng trước kết bằng chữ thường hoặc dấu phẩy VÀ dòng sau mở bằng chữ thường) —
  dòng trống chắc chắn nằm giữa câu. Đo được ≈ 0 nên bộ dựng nháp KHÔNG chèn dòng trống giữa câu.
- `ngat_cung`: tỉ lệ đoạn (khối giữa hai dòng trống trong thân) có > 1 dòng.
- `nn_cung_dong_ky`: tỉ lệ "Nơi nhận:" có chữ khác cùng dòng (chức vụ người ký).
- `cach_cot_cuoi`: số dấu cách giữa "Nơi nhận:" và chữ cùng dòng (phân bố).
- `trong_giua_nn`: P(dòng trống trước một mục "- " của nơi nhận, trừ mục đầu).
- `trong_truoc_ho_ten`: tỉ lệ có dòng trống ngay trước dòng cuối (họ tên người ký).
Dùng: python3 -I thong_ke_m12.py [đường_dẫn_jsonl] > tham_so_nhap_m12.json
"""
import sys, json, re, hashlib, os
from collections import Counter

DUONG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../ket_qua/m12/p20_v6_m11.jsonl')
RE_QH = re.compile(r'CỘNG\s+H(?:OÀ|ÒA)\s+XÃ')
RE_KE = re.compile(r'^\s*[—_―\-–]{3,}\s*$')
RE_MO = re.compile(r'^\s*([-–+•]\s|\d{1,2}[.)]\s|[a-zđ][.)]\s|Điều\s+\d|Căn\s+cứ|[IVXLC]+\.\s)')
RE_TEN = re.compile(r'^\s*(THÔNG BÁO|QUYẾT ĐỊNH|CÔNG ĐIỆN|CHỈ THỊ)\s*$')


def do(dong_jsonl):
    raw = open(dong_jsonl, 'rb').read()
    L = [json.loads(l) for l in raw.decode('utf-8').splitlines() if l.strip()]
    c = Counter(); cach_dau = Counter(); cach_cuoi = Counter()
    for x in L:
        t = x['tra_loi'].replace('\r', ''); D = t.split('\n')
        c['n'] += 1
        # phần đầu
        for d in D[:3]:
            m = RE_QH.search(d)
            if m and m.start() > 0:
                k = len(d[:m.start()]) - len(d[:m.start()].rstrip(' ')); cach_dau[k] += 1; break
        if len(D) > 1 and re.match(r'^\s*[—_―\-–]{3,}\s*\S', D[1]): c['ke_dau_tien_to'] += 1
        if any(RE_KE.match(d) for d in D[:6]): c['ke_dau_rieng'] += 1
        iso = next((i for i, d in enumerate(D[:8]) if re.search(r'Số\s*:', d)), None)
        if iso is not None:
            c['n_so'] += 1; j = iso + 1
            while j < len(D) and D[j].strip() and (D[j].lstrip().startswith('V/v') or (j > iso + 1 and not re.match(r'^\s*(Kính|THÔNG|QUYẾT|CÔNG|CHỈ)', D[j]))) and j < iso + 6: j += 1
            if j < len(D) and not D[j].strip(): c['trong_sau_dau'] += 1
        # tên loại + trích yếu
        it = next((i for i, d in enumerate(D) if RE_TEN.match(d)), None)
        if it is not None:
            c['n_ten_loai'] += 1; j = it + 1
            while j < len(D) and D[j].strip() and not RE_KE.match(D[j]): j += 1
            k = j
            while k < len(D) and not D[k].strip(): k += 1
            if (j < len(D) and RE_KE.match(D[j])) or (k < len(D) and RE_KE.match(D[k])): c['ke_sau_trich_yeu'] += 1
        # thân: từ dòng sau phần đầu tới "Nơi nhận"
        inn = next((i for i, d in enumerate(D) if re.match(r'^\s*N[ơo]i\s+nh[ậa]n\s*:', d)), len(D))
        b0 = (iso + 1) if iso is not None else 0
        than = D[b0:inn]
        co_chu = [d for d in than if d.strip()]
        if co_chu:
            c['n_than'] += 1
            if sum(1 for d in co_chu if d.startswith(' ')) >= 0.3 * len(co_chu): c['thut_than'] += 1
        prev = None; trong = 0; doan_dong = 0
        for d in than:
            if not d.strip():
                trong += 1
                if doan_dong: c['so_doan'] += 1; c['doan_nhieu_dong'] += doan_dong > 1; doan_dong = 0
                continue
            if prev is not None and re.search(r'[a-zà-ỹđ,]\s*$', prev) and re.match(r'^\s*[a-zà-ỹđ]', d):
                c['giua_cau'] += 1; c['giua_cau_trong'] += trong > 0
            if prev is not None:
                ranh = bool(re.search(r'[.;:!?]\s*$', prev)) or bool(RE_MO.match(d))
                if ranh: c['ranh'] += 1; c['ranh_trong'] += trong > 0
                else: c['khong_ranh'] += 1; c['khong_ranh_trong'] += trong > 0
            prev = d; trong = 0; doan_dong += 1
        if doan_dong: c['so_doan'] += 1; c['doan_nhieu_dong'] += doan_dong > 1
        # phần cuối
        if inn < len(D):
            c['n_nn'] += 1
            m = re.match(r'^\s*N[ơo]i\s+nh[ậa]n\s*:( *)(\S.*)?$', D[inn])
            if m and m.group(2): c['nn_cung_dong_ky'] += 1; cach_cuoi[len(m.group(1))] += 1
            muc = 0; trong = 0
            for d in D[inn + 1:]:
                if not d.strip(): trong += 1; continue
                if re.match(r'^\s*[-–+]\s', d):
                    if muc: c['muc_nn'] += 1; c['muc_nn_trong'] += trong > 0
                    muc += 1
                trong = 0
            co = [i for i, d in enumerate(D) if d.strip()]
            if len(co) >= 2 and co[-1] - co[-2] > 1: c['trong_truoc_ho_ten'] += 1
    ty = lambda a, b: round(c[a] / c[b], 4) if c[b] else None
    return {
        'nguon': os.path.relpath(dong_jsonl), 'sha256_nguon': hashlib.sha256(raw).hexdigest(), 'so_ban_nhap': c['n'],
        'cach_cot_dau': {'phan_bo': dict(sorted(cach_dau.items())), 'n': sum(cach_dau.values())},
        'ke_dau_tien_to': {'p': ty('ke_dau_tien_to', 'n'), 'dem': c['ke_dau_tien_to'], 'n': c['n']},
        'ke_dau_rieng': {'p': ty('ke_dau_rieng', 'n'), 'dem': c['ke_dau_rieng'], 'n': c['n']},
        'ke_sau_trich_yeu': {'p': ty('ke_sau_trich_yeu', 'n_ten_loai'), 'dem': c['ke_sau_trich_yeu'], 'n': c['n_ten_loai']},
        'trong_sau_dau': {'p': ty('trong_sau_dau', 'n_so'), 'dem': c['trong_sau_dau'], 'n': c['n_so']},
        'thut_than': {'p': ty('thut_than', 'n_than'), 'dem': c['thut_than'], 'n': c['n_than']},
        'trong_giua_doan': {'p': ty('ranh_trong', 'ranh'), 'dem': c['ranh_trong'], 'n': c['ranh']},
        'trong_trong_cau': {'p': ty('khong_ranh_trong', 'khong_ranh'), 'dem': c['khong_ranh_trong'], 'n': c['khong_ranh']},
        'trong_giua_cau_that': {'p': ty('giua_cau_trong', 'giua_cau'), 'dem': c['giua_cau_trong'], 'n': c['giua_cau']},
        'ngat_cung': {'p': ty('doan_nhieu_dong', 'so_doan'), 'dem': c['doan_nhieu_dong'], 'n': c['so_doan']},
        'nn_cung_dong_ky': {'p': ty('nn_cung_dong_ky', 'n_nn'), 'dem': c['nn_cung_dong_ky'], 'n': c['n_nn']},
        'cach_cot_cuoi': {'phan_bo': dict(sorted(cach_cuoi.items())), 'n': sum(cach_cuoi.values())},
        'trong_giua_nn': {'p': ty('muc_nn_trong', 'muc_nn'), 'dem': c['muc_nn_trong'], 'n': c['muc_nn']},
        'trong_truoc_ho_ten': {'p': ty('trong_truoc_ho_ten', 'n_nn'), 'dem': c['trong_truoc_ho_ten'], 'n': c['n_nn']},
    }


if __name__ == '__main__':
    print(json.dumps(do(DUONG), ensure_ascii=False, indent=1))
