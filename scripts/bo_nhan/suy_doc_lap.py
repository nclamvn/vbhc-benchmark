#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bộ suy nhãn độc lập `doc_lap_v1` (kỹ sư E).

Suy vai trò khối theo ô NĐ 30/2020 (Phụ lục I, Mục IV) từ HÌNH HỌC và KIỂU CHỮ
của lớp chữ PDF (pdfplumber: toạ độ, fontname, cỡ chữ). Chữ chỉ là dấu hiệu phụ:
một khối mà vai chỉ dựa vào chữ thì không được ghi `chac`.

Cách chạy:
    python3 scripts/bo_nhan/suy_doc_lap.py <pdf> <thu_muc_ra> <loai> [--in]

<loai>: cong_van | quyet_dinh | thong_bao | cong_dien | khac
--in : in khối + vai + dấu hiệu ra màn hình để soát tay.

Đầu ra: <thu_muc_ra>/<docid>.nhan.json, docid = tên tệp PDF bỏ đuôi.
Lược đồ: docs/bo_nhan/luoc_do.md.
"""
import hashlib
import json
import os
import re
import statistics
import sys
from collections import Counter

import pdfplumber
from pdfplumber.utils.text import WordExtractor

NGUON = "doc_lap_v1"

O_ND30 = {
    "quoc_hieu": "1", "tieu_ngu": "1", "co_quan": "2", "so_ky_hieu": "3",
    "dia_danh_ngay": "4", "ten_loai": "5a", "trich_yeu": "5a", "vv": "5b",
    "do_khan": "10b", "kinh_gui": "9a", "kinh_gui_muc": "9a", "chu_the": "6",
    "can_cu": "6", "menh_lenh": "6", "dieu": "6", "muc": "6", "doan": "6",
    "nn_tieu": "9b", "nn": "9b", "o12": "12", "ky_chuc_vu": "7a,7b",
    "ky_ho_ten": "7c", "pl_tieu": "—", "khac": "—", "dien": "9a", "dien_muc": "9a",
}

LOAI_ALIAS = {
    "cong_van": "cong_van", "công văn": "cong_van", "cv": "cong_van",
    "quyet_dinh": "quyet_dinh", "quyết định": "quyet_dinh", "qd": "quyet_dinh",
    "quyet_dinh_ca_biet": "quyet_dinh", "quyết định (cá biệt)": "quyet_dinh",
    "thong_bao": "thong_bao", "thông báo": "thong_bao", "tb": "thong_bao",
    "cong_dien": "cong_dien", "công điện": "cong_dien", "cd": "cong_dien",
}


# ---------------------------------------------------------------- chặn mẫu kiểm vòng 2

GOC_REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAU_KIEM_V2 = os.path.join(GOC_REPO, "docs", "bo_nhan", "mau_kiem_v2.json")
DONG_BANG_V2 = os.path.join(GOC_REPO, "docs", "bo_nhan", "dong_bang_v2.json")


def kiem_cam_mo(pdf_path):
    """Từ chối mở PDF thuộc mẫu kiểm vòng 2 (khớp docid hoặc sha256), trừ khi
    VBHC_CHAY_CONG=2 VÀ mọi sha256 trong dong_bang_v2.json["sha256"] khớp tệp thật.
    Chỉ băm byte của tệp để so; không phân tích PDF trước khi qua cổng này."""
    if not os.path.exists(MAU_KIEM_V2):
        return
    with open(MAU_KIEM_V2, encoding="utf-8") as f:
        mau = json.load(f).get("mau", [])
    ids = {m.get("docid") for m in mau}
    shas = {m.get("sha256") for m in mau if m.get("sha256")}
    docid = os.path.splitext(os.path.basename(pdf_path))[0]
    trung = docid in ids
    if not trung:
        trung = sha256_file(pdf_path) in shas
    if not trung:
        return
    if os.environ.get("VBHC_CHAY_CONG") != "2":
        raise SystemExit(f"TỪ CHỐI: {docid} thuộc mau_kiem_v2.json (cần VBHC_CHAY_CONG=2 và công cụ đóng băng)")
    if not os.path.exists(DONG_BANG_V2):
        raise SystemExit("TỪ CHỐI: thiếu docs/bo_nhan/dong_bang_v2.json")
    with open(DONG_BANG_V2, encoding="utf-8") as f:
        bang = json.load(f).get("sha256", {})
    if not bang:
        raise SystemExit("TỪ CHỐI: dong_bang_v2.json không có trường sha256")
    lech = []
    for duong, sha in bang.items():
        tep = duong if os.path.isabs(duong) else os.path.join(GOC_REPO, duong)
        if not os.path.exists(tep) or sha256_file(tep) != sha:
            lech.append(duong)
    if lech:
        raise SystemExit("TỪ CHỐI: sha256 công cụ không khớp dong_bang_v2.json: " + ", ".join(lech))


# ---------------------------------------------------------------- tiện ích

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def la_dam(fontname):
    f = fontname.lower()
    return "bold" in f or "black" in f or "heavy" in f or "semibold" in f


def la_nghieng(fontname):
    f = fontname.lower()
    return "italic" in f or "oblique" in f


def ti_le_hoa(text):
    """Tỉ lệ chữ in hoa trên tổng chữ cái (kiểu chữ, không phải nghĩa chữ)."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if c.isupper()) / len(letters)


def chi_gach(text):
    t = text.replace(" ", "")
    return len(t) >= 3 and all(c in "_-–—.…*=" for c in t)


def r1(x):
    return round(float(x), 1)


def la_rac(text):
    """Mảnh chữ rác (thường do OCR đọc con dấu, chữ ký): rất ít chữ cái."""
    t = text.replace(" ", "")
    chu = sum(1 for c in t if c.isalpha())
    return chu < 3 or chu / max(len(t), 1) < 0.5


RE_DIEN = re.compile(r"^\s*[ĐđD]i[ệêe]n\s*:?", re.I)


# ---------------------------------------------------------------- đơn vị

class Tu:
    __slots__ = ("x0", "x1", "top", "bottom", "text", "size", "dam", "nghieng", "nchar")

    def __init__(self, w):
        self.x0 = float(w["x0"]); self.x1 = float(w["x1"])
        self.top = float(w["top"]); self.bottom = float(w["bottom"])
        self.text = w["text"]
        self.size = float(w["size"])
        self.dam = "B" in w["fontname"]
        self.nghieng = "I" in w["fontname"]
        self.nchar = len(w["text"])


class Dong:
    """Một dòng (hoặc một mảnh dòng trong một cột)."""

    def __init__(self, tus, trang):
        self.tus = sorted(tus, key=lambda t: t.x0)
        self.trang = trang
        self.x0 = min(t.x0 for t in tus); self.x1 = max(t.x1 for t in tus)
        self.top = min(t.top for t in tus); self.bottom = max(t.bottom for t in tus)
        self.text = " ".join(t.text for t in self.tus)
        n = sum(t.nchar for t in tus) or 1
        cs = Counter()
        for t in tus:
            cs[round(t.size * 2) / 2] += t.nchar
        self.size = cs.most_common(1)[0][0]
        self.f_dam = sum(t.nchar for t in tus if t.dam) / n
        self.f_nghieng = sum(t.nchar for t in tus if t.nghieng) / n
        self.hoa = ti_le_hoa(self.text)
        # chạy đậm ở đầu dòng (số ký tự đậm liền từ đầu)
        k = 0
        for t in self.tus:
            if t.dam:
                k += t.nchar
            else:
                break
        self.dam_dau = k / n
        self.can = "?"
        self.thut = 0.0

    @property
    def dam(self):
        return self.f_dam >= 0.6

    @property
    def nghieng(self):
        return self.f_nghieng >= 0.6

    def dam_dau_dong(self):
        """Dòng tiêu đề đậm trọn dòng (không nối đoạn thường vào sau)."""
        return self.f_dam >= 0.95

    @property
    def cx(self):
        return (self.x0 + self.x1) / 2


def gom_dong(tus, trang):
    """Gom từ thành dòng theo chồng lấn dọc."""
    tus = sorted(tus, key=lambda t: (t.top, t.x0))
    lines = []
    for t in tus:
        mid = (t.top + t.bottom) / 2
        best = None
        for L in lines[-6:]:
            if L["top"] - 1 <= mid <= L["bottom"] + 1 and abs(t.top - L["top"]) < 0.55 * max(t.size, 8):
                best = L
        if best is None:
            lines.append({"top": t.top, "bottom": t.bottom, "tus": [t]})
        else:
            best["tus"].append(t)
            best["bottom"] = max(best["bottom"], t.bottom)
    return [Dong(L["tus"], trang) for L in lines]


def tach_manh(dong, nguong):
    """Tách một dòng thành các mảnh khi khoảng trống ngang > nguong."""
    parts, cur = [], [dong.tus[0]]
    for a, b in zip(dong.tus, dong.tus[1:]):
        if b.x0 - a.x1 > nguong:
            parts.append(cur); cur = [b]
        else:
            cur.append(b)
    parts.append(cur)
    if len(parts) == 1:
        return [dong]
    return [Dong(p, dong.trang) for p in parts]


# ---------------------------------------------------------------- khối

class Khoi:
    def __init__(self, dongs, vai, do_tin, vung, ghi=None):
        self.dongs = dongs
        self.vai = vai
        self.do_tin = do_tin
        self.vung = vung
        self.ghi = ghi or {}

    def to_json(self, ctx):
        ds = self.dongs
        d0 = ds[0]
        n = sum(sum(t.nchar for t in d.tus) for d in ds) or 1
        cs = Counter()
        for d in ds:
            for t in d.tus:
                cs[round(t.size * 2) / 2] += t.nchar
        dam = sum(sum(t.nchar for t in d.tus if t.dam) for d in ds) / n
        ngh = sum(sum(t.nchar for t in d.tus if t.nghieng) for d in ds) / n
        dh = {
            "co_pt": cs.most_common(1)[0][0],
            "dam": dam >= 0.6,
            "nghieng": ngh >= 0.6,
            "can": d0.can,
            "thut_pt": r1(d0.thut),
            "vung": self.vung,
            "ti_le_dam": round(dam, 2),
            "ti_le_nghieng": round(ngh, 2),
            "ti_le_hoa": round(ti_le_hoa(" ".join(d.text for d in ds)), 2),
            "so_dong": len(ds),
        }
        if len(ds) > 1:
            gaps = [b.top - a.top for a, b in zip(ds, ds[1:]) if b.trang == a.trang]
            if gaps:
                dh["buoc_dong_pt"] = r1(statistics.median(gaps))
        if d0.dam_dau and d0.dam_dau < 0.6:
            dh["dam_dau"] = round(d0.dam_dau, 2)
        if hasattr(d0, "gap_tren") and d0.gap_tren is not None:
            dh["khoang_tren_pt"] = r1(d0.gap_tren)
        dh.update(self.ghi)
        return {
            "vai": self.vai,
            "o_nd30": O_ND30[self.vai],
            "chu": "\n".join(d.text for d in ds),
            "trang": d0.trang,
            "bbox": [r1(min(d.x0 for d in ds)), r1(min(d.top for d in ds)),
                     r1(max(d.x1 for d in ds)), r1(max(d.bottom for d in ds))],
            "do_tin": self.do_tin,
            "dau_hieu": dh,
        }


# ---------------------------------------------------------------- nhận diện chữ (dấu hiệu phụ)

RE_SO = re.compile(r"^\s*S[ốô]\s*[:.]", re.I)
RE_VV = re.compile(r"^\s*V/v\b", re.I)
RE_KG = re.compile(r"^\s*K[íi]nh\s+g[ửu]i", re.I)
RE_NN = re.compile(r"^\s*N[ơo]i\s+nh[ậa]n", re.I)
RE_DIEU = re.compile(r"^\s*Đi[ềe]u\s+\d+", re.I)
RE_LAMA = re.compile(r"^\s*[IVXL]{1,5}\s*[.)-]\s")
RE_CC = re.compile(r"^\s*(C[ăa]n\s+c[ứu]|X[ée]t|Theo\s+đ[ềe]\s+ngh[ịi])", re.I)
RE_KHAN = re.compile(r"^\s*(TH[ƯU][ỢO]NG\s+KH[ẨA]N|KH[ẨA]N|H[ỎO]A\s+T[ỐO]C)\b")
RE_PL = re.compile(r"^\s*PH[ỤU]\s+L[ỤU]C|^\s*Ph[ụu]\s+l[ụu]c", re.I)
RE_LUU = re.compile(r"^\s*-?\s*L[ưu]u\s*:", re.I)
RE_SOTRANG = re.compile(r"^\s*-?\s*\d{1,3}\s*-?\s*$")


# ---------------------------------------------------------------- bộ suy

class BoSuy:
    def __init__(self, pdf_path, loai):
        self.pdf_path = pdf_path
        self.loai = LOAI_ALIAS.get(loai.strip().lower(), loai.strip().lower())
        self.khois = []
        self.do = {}
        self.ocr = False
        self.loai_suy = None
        self.ky_het = None      # (trang, y đáy) của vùng ký: mốc chia phần chính / phụ lục

    # -- đọc trang
    def doc(self):
        self.trangs = []
        with pdfplumber.open(self.pdf_path) as pdf:
            for i, p in enumerate(pdf.pages, 1):
                p = p.dedupe_chars()
                # chuẩn hoá tên phông về mã kiểu (R/B/I/BI) để không cắt từ khi chỉ đổi
                # tiền tố phông nhúng (AH+, BB+...); cỡ làm tròn 0.1
                chars = []
                for c in p.chars:
                    c2 = dict(c)
                    c2["fontname"] = ("B" if la_dam(c["fontname"]) else "") + ("I" if la_nghieng(c["fontname"]) else "") or "R"
                    c2["size"] = round(float(c["size"]), 1)
                    chars.append(c2)
                ws = WordExtractor(x_tolerance=2.5, y_tolerance=3, keep_blank_chars=False,
                                   extra_attrs=["fontname", "size"]).extract_words(chars)
                tus = [Tu(w) for w in ws if w["text"].strip()]
                bangs = []
                try:
                    for tb in p.find_tables():
                        x0, y0, x1, y1 = tb.bbox
                        nrow = len(tb.rows); ncol = max((len(r.cells) for r in tb.rows), default=0)
                        if not (nrow >= 2 and 2 <= ncol <= 14 and (y1 - y0) > 25):
                            continue
                        # ranh cột: không được cắt ngang từ (lưới giả do nền chữ / khung trang trí)
                        bx = sorted({round(c[0], 1) for r in tb.rows for c in r.cells if c} |
                                    {round(c[2], 1) for r in tb.rows for c in r.cells if c})
                        inner = [x for x in bx if x0 + 2 < x < x1 - 2]
                        ws_in = [w for w in tus if w.x0 >= x0 - 1 and w.x1 <= x1 + 1 and w.top >= y0 - 1 and w.bottom <= y1 + 1]
                        cat = sum(1 for w in ws_in if any(w.x0 + 1 < x < w.x1 - 1 for x in inner))
                        if ws_in and cat / len(ws_in) > 0.15:
                            continue
                        # lưới giả do nền tô từng dòng chữ: mỗi hàng chỉ có MỘT ô có chữ
                        ex = tb.extract()
                        hang_nhieu_o = sum(1 for r in ex if sum(1 for c in r if c and c.strip()) >= 2)
                        if hang_nhieu_o < 0.5 * max(len(ex), 1):
                            continue
                        # bảng dàn trang (không phải bảng dữ liệu): ô đầu văn bản ở trang 1, hoặc khối
                        # ký + nơi nhận đặt trong bảng
                        if i == 1 and y0 < 0.3 * float(p.height):
                            continue
                        if any(c and RE_NN.match(c) for r in ex for c in r):
                            continue
                        bangs.append((x0, y0, x1, y1, nrow, ncol))
                except Exception:
                    pass
                # đường kẻ ngang vẽ (nét): dùng cho vùng đầu trang
                ke = []
                for ln in p.lines:
                    if abs(ln["top"] - ln["bottom"]) < 1.5 and abs(ln["x1"] - ln["x0"]) > 15:
                        ke.append((float(ln["x0"]), float(ln["top"]), float(ln["x1"])))
                for rc in p.rects:
                    if float(rc["height"]) <= 2 and 15 < float(rc["width"]) < 0.6 * float(p.width):
                        ke.append((float(rc["x0"]), float(rc["top"]), float(rc["x1"])))
                # lớp chữ OCR: một ảnh phủ gần kín trang và không có biến thể đậm/nghiêng nào
                dt = float(p.width) * float(p.height)
                anh_phu = max((float(im["width"]) * float(im["height"]) for im in p.images), default=0.0) / dt
                co_kieu = any(c["fontname"] != "R" for c in chars)
                ocr = anh_phu >= 0.85 and not co_kieu and bool(chars)
                self.trangs.append({"so": i, "w": float(p.width), "h": float(p.height),
                                    "tus": tus, "bangs": bangs, "ke": ke, "ocr": ocr,
                                    "anh_phu": anh_phu})

    # -- số đo toàn văn bản
    def do_van_ban(self, dongs):
        cs = Counter()
        for d in dongs:
            for t in d.tus:
                cs[round(t.size * 2) / 2] += t.nchar
        co_than = cs.most_common(1)[0][0] if cs else 14.0
        # lề trái thân = mode x0 của các dòng dài cỡ chữ thân
        w1 = self.trangs[0]["w"]
        cung_kho = {t["so"] for t in self.trangs if abs(t["w"] - w1) <= 30}
        dongs = [d for d in dongs if d.trang in cung_kho] or dongs     # bỏ trang khổ ngang khi đo lề
        if self.ocr:
            # cỡ chữ OCR dao động theo dòng: không lọc theo cỡ
            dai = [d for d in dongs if (d.x1 - d.x0) > 0.55 * self.trangs[0]["w"]]
        else:
            dai = [d for d in dongs if d.size == co_than and (d.x1 - d.x0) > 0.55 * self.trangs[0]["w"]]
        if not dai:
            dai = [d for d in dongs if d.size == co_than] or dongs
        # lề trái thân = cụm x0 TRÁI NHẤT có đủ dòng dài (dòng đầu đoạn thụt lề nằm ở cụm khác)
        xs = sorted(d.x0 for d in dai)
        need = max(3, int(0.12 * len(xs)))
        L0 = xs[0]
        for x in xs:
            if sum(1 for y in xs if abs(y - x) <= 2.5) >= need:
                L0 = min(y for y in xs if abs(y - x) <= 2.5)
                break
        xs1 = sorted(d.x1 for d in dai)
        R0 = xs1[int(0.9 * (len(xs1) - 1))] if xs1 else self.trangs[0]["w"] - 60
        pitches = []
        for a, b in zip(dai, dai[1:]):
            g = b.top - a.top
            if a.trang == b.trang and 0.9 * co_than < g < 2.2 * co_than:
                pitches.append(g)
        buoc = statistics.median(pitches) if pitches else co_than * 1.25
        th = Counter(round(d.x0 - L0) for d in dongs if (self.ocr or d.size == co_than) and 8 <= d.x0 - L0 <= 60)
        thut_dau = float(th.most_common(1)[0][0]) if th else 35.0
        self.do = {"co_than": co_than, "L0": L0, "R0": R0, "C0": (L0 + R0) / 2, "buoc": buoc,
                   "thut_dau": thut_dau}

    def le(self, d):
        """Lề trái/phải áp cho dòng d: lề cục bộ (OCR, trang scan nghiêng) hoặc lề trang/văn bản."""
        if getattr(d, "le_cuc_bo", None) is not None:
            return d.le_cuc_bo
        return self.le_trang.get(d.trang, (self.do["L0"], self.do["R0"]))

    def gan_le_cuc_bo(self, dongs):
        """OCR: trang scan có thể nghiêng nên lề trái trôi theo chiều dọc; lấy lề từ các dòng dài lân cận."""
        rong = self.do["R0"] - self.do["L0"]
        for d in dongs:
            ln = [e for e in dongs if e.trang == d.trang and abs(e.top - d.top) <= 120 and (e.x1 - e.x0) > 0.88 * rong
                  and max((b.x0 - a.x1 for a, b in zip(e.tus, e.tus[1:])), default=0) < 30]   # bỏ dòng hai cột
            if len(ln) >= 2:
                d.le_cuc_bo = (min(e.x0 for e in ln), max(e.x1 for e in ln))

    def gan_can(self, d):
        L0, R0 = self.le(d)
        C0 = (L0 + R0) / 2
        d.thut = d.x0 - L0
        trai = abs(d.x0 - L0) <= 3
        phai = abs(d.x1 - R0) <= 4 or d.x1 > R0
        # canh giữa: hai lề đối xứng; nếu lề trái rơi vào dải thụt đầu dòng thường lệ thì
        # phải đối xứng chặt (<=6pt) VÀ dòng đậm (tránh dòng đầu đoạn ngắn tình cờ cân giữa)
        lg, rg = d.x0 - L0, R0 - d.x1
        giua = False
        if lg > 12 and rg > 12:
            if lg > self.do["thut_dau"] + 8:
                # dòng ngắn thụt sâu: chấp nhận lệch tâm tỉ lệ với khoảng trống hai bên
                giua = abs(lg - rg) <= max(20.0, 0.2 * (lg + rg))
            else:
                # trùng khít thụt đầu dòng (±1.5pt) => đầu đoạn thụt lề, không phải canh giữa
                giua = abs(lg - rg) <= 6 and d.dam and abs(lg - self.do["thut_dau"]) > 1.5
        if giua:
            d.can = "giua"
        elif (trai or 8 <= d.thut <= 60) and phai:
            d.can = "deu"
        elif trai:
            d.can = "trai"
        elif 8 <= d.thut <= 60:
            d.can = "thut"
        elif d.x0 > C0 - 30:
            d.can = "phai"
        else:
            d.can = "khac"

    # -- vùng đầu trang 1 (hai cột)
    def tach_dau(self, dongs1, W):
        """Trả về (cot_trai, cot_phai, phan_con_lai) theo hình học hai cột."""
        if not dongs1:
            return [], [], []
        # đường chia cột: khoảng trống lớn nhất nằm giữa 0.25W..0.65W ở các dòng đầu
        x_chia = None
        for d in dongs1[:4]:
            best = 0
            for a, b in zip(d.tus, d.tus[1:]):
                g = b.x0 - a.x1
                m = (a.x1 + b.x0) / 2
                if g > 8 and 0.25 * W < m < 0.65 * W and g > best:
                    best = g; x_chia = m
            if x_chia:
                break
        if x_chia is None:
            x_chia = 0.47 * W
        self.do["x_chia_dau"] = x_chia
        trai, phai, con = [], [], []
        tam_trai = tam_phai = None
        het = False
        da_ngay = False      # đã gặp dòng nghiêng cột phải (địa danh, ngày)
        da_so = False        # đã gặp dòng thường cột trái tách khỏi tên cơ quan
        hang_ngay = None     # toạ độ trên của dòng địa danh-ngày
        for i, d in enumerate(dongs1):
            if het or d.top > 0.42 * self.trangs[0]["h"]:
                con.append(d); het = True; continue
            # mảnh dòng (tách ở khoảng trống > 6pt); mảnh vắt qua đường chia mà tâm gần tâm
            # vùng chữ của trang => khối canh giữa trang (tên loại, kính gửi...) => hết vùng đầu
            manh = tach_manh(d, 6.0)
            C0 = self.do["C0"]
            vat = any(m.x0 < x_chia < m.x1 and abs(m.cx - C0) < 40 for m in manh)
            if vat:
                con.append(d); het = True; continue
            L = [t for m in manh if m.cx < x_chia for t in m.tus]
            R = [t for m in manh if m.cx >= x_chia for t in m.tus]
            pL = Dong(L, d.trang) if L else None
            pR = Dong(R, d.trang) if R else None
            ok = True
            for part, col, tam in ((pL, trai, tam_trai), (pR, phai, tam_phai)):
                if part is None:
                    continue
                gap = part.top - col[-1].bottom if col else 0.0
                noi_tiep = bool(col) and gap < 0.9 * part.size          # dòng nối tiếp sát dòng trên
                hop_tam = tam is None or abs(part.cx - tam) <= 45       # tâm khớp tâm cột
                # sau khi ô số / ngày đã xuất hiện, khoảng trống lớn = hết vùng đầu
                xa = (da_ngay or da_so) and bool(col) and gap > 1.3 * part.size
                # ô số có thể nằm dưới hàng ngày (tên cơ quan nhiều dòng): dòng thường đầu tiên ở
                # cột trái, đúng tâm cột, khoảng trống < 3 cỡ chữ vẫn thuộc vùng đầu
                if (xa and col is trai and not da_so and not part.dam and not part.nghieng
                        and hop_tam and gap < 3 * part.size and not self.ocr and hang_ngay is not None
                        and part.top > hang_ngay + 6
                        and not any(abs(x.top - hang_ngay) <= 6 for x in trai)):
                    xa = False
                if xa or not (noi_tiep or hop_tam):
                    ok = False
            if not ok:
                con.append(d); het = True; continue
            if pL is not None:
                if tam_trai is None:
                    tam_trai = pL.cx
                if trai and not pL.dam and not pL.nghieng and not chi_gach(pL.text) and (pL.top - trai[-1].bottom) > 0.9 * pL.size:
                    da_so = True
                pL.cot = "trai"; trai.append(pL)
            if pR is not None:
                if tam_phai is None:
                    tam_phai = pR.cx
                if pR.nghieng and not chi_gach(pR.text):
                    if not da_ngay:
                        hang_ngay = pR.top
                    da_ngay = True
                pR.cot = "phai"; phai.append(pR)
        self.do["tam_cot_trai"] = tam_trai
        self.do["tam_cot_phai"] = tam_phai
        return trai, phai, con

    def gan_vai_dau(self, trai, phai):
        out = []
        for d in trai + phai:
            d.thut = d.x0 - self.do["L0"]
            col_c = self.do["tam_cot_trai"] if d in trai else self.do["tam_cot_phai"]
            d.can = "giua_cot" if col_c is not None and abs(d.cx - col_c) <= 12 else "lech_cot"
        if self.ocr:
            return self.gan_vai_dau_ocr(trai, phai)
        # cột phải: dòng đậm hoa đầu tiên -> quốc hiệu; dòng đậm kế -> tiêu ngữ; nghiêng -> địa danh
        seen_qh = seen_tn = False
        i = 0
        while i < len(phai):
            d = phai[i]
            if chi_gach(d.text) or (len(d.text) <= 2 and not d.text.isalnum()):
                out.append(Khoi([d], "khac", "chac", "dau_phai", {"duong_ke_chu": True})); i += 1; continue
            if d.dam and not seen_qh and d.hoa >= 0.9:
                seen_qh = True
                out.append(Khoi([d], "quoc_hieu", "chac", "dau_phai")); i += 1; continue
            if d.dam and seen_qh and not seen_tn and d.hoa < 0.6:
                seen_tn = True
                out.append(Khoi([d], "tieu_ngu", "chac", "dau_phai")); i += 1; continue
            if d.nghieng and not d.dam:
                grp = [d]; i += 1
                while i < len(phai) and phai[i].nghieng and not phai[i].dam and phai[i].top - grp[-1].bottom < 0.8 * d.size:
                    grp.append(phai[i]); i += 1
                out.append(Khoi(grp, "dia_danh_ngay", "chac" if seen_tn else "vua", "dau_phai"))
                continue
            if d.dam and d.hoa >= 0.9 and RE_KHAN.match(d.text):
                out.append(Khoi([d], "do_khan", "vua", "dau_phai")); i += 1; continue
            out.append(Khoi([d], "khac", "khong_ro", "dau_phai")); i += 1
        # hàng của dòng địa danh-ngày (nghiêng, cột phải): dòng cột trái cùng hàng là ô số
        ngay = next((d for d in phai if d.nghieng and not d.dam and not chi_gach(d.text)), None)
        # cột trái: các dòng hoa đầu (đậm hoặc thường) -> cơ quan; đường kẻ; dòng thường kế -> số; sau đó -> V/v
        state = "cq"
        i = 0
        while i < len(trai):
            d = trai[i]
            if chi_gach(d.text) or (len(d.text) <= 2 and not d.text.isalnum()):
                out.append(Khoi([d], "khac", "chac", "dau_trai", {"duong_ke_chu": True}))
                if state == "cq":
                    state = "so"
                i += 1; continue
            if RE_KHAN.match(d.text) and len(d.text) <= 25 and (d.dam or d.hoa >= 0.9):
                # độ khẩn ở góc trái trên (trên tên cơ quan hoặc dưới ô số): chỉ nhận ra nhờ chữ
                out.append(Khoi([d], "do_khan", "vua", "dau_trai", {"khop_chu_khan": True})); i += 1; continue
            prev_d = trai[i - 1] if i > 0 else None
            gap = (d.top - prev_d.bottom) if prev_d is not None else 0.0
            # kẻ vẽ nằm giữa dòng trước và dòng này, trong cột trái
            ke_tren = any(prev_d is not None and prev_d.bottom - 1 <= ky <= d.top + 1 and kx1 < self.do["x_chia_dau"] + 5
                          for (kx0, ky, kx1) in self.trangs[0]["ke"])
            if state == "so" or ke_tren:
                state = "so" if state == "cq" else state
            tach = state == "so" or ke_tren or gap > 0.9 * d.size
            cung_hang = (ngay is not None and abs(d.top - ngay.top) <= 6 and i > 0 and state in ("cq", "so")
                         and not d.nghieng)
            if cung_hang and d.dam:
                # ô số in đậm, nằm cùng hàng dòng ngày, tách khỏi khối tên cơ quan
                khop = RE_SO.match(d.text) is not None
                out.append(Khoi([d], "so_ky_hieu", "chac" if (khop and tach) else "vua", "dau_trai",
                                {"khop_chu_so": khop, "cung_hang_ngay": True, "khoang_tren_pt": r1(gap)}))
                state = "vv"; i += 1; continue
            if state == "cq" and d.hoa >= 0.85 and not d.nghieng and not tach:
                out.append(Khoi([d], "co_quan", "chac" if (d.dam or i == 0) else "vua", "dau_trai"))
                i += 1; continue
            if state in ("cq", "so") and not d.dam and not d.nghieng and tach:
                # dòng thường đầu tiên tách khỏi khối tên cơ quan (kẻ hoặc khoảng trống): ô số, ký hiệu
                khop = RE_SO.match(d.text) is not None
                out.append(Khoi([d], "so_ky_hieu", "chac" if khop else "vua", "dau_trai",
                                {"khop_chu_so": khop, "ke_tren": bool(ke_tren),
                                 "khoang_tren_pt": r1(gap)}))
                state = "vv"; i += 1; continue
            if state == "vv" and d.dam and d.hoa >= 0.9 and len(d.text) <= 20:
                out.append(Khoi([d], "do_khan", "vua", "dau_trai")); i += 1; continue
            if state == "vv":
                grp = [d]; i += 1
                while (i < len(trai) and not chi_gach(trai[i].text)
                       and trai[i].top - grp[-1].bottom < 0.9 * d.size
                       and abs(trai[i].size - d.size) < 0.6):
                    grp.append(trai[i]); i += 1
                vai = "vv" if self.loai in ("cong_van", "khac") or RE_VV.match(d.text) else "khac"
                tin = "chac" if (vai == "vv" and d.size <= self.do["co_than"] and not d.dam) else "khong_ro"
                if vai == "khac":
                    tin = "khong_ro"
                out.append(Khoi(grp, vai, tin, "dau_trai", {"khop_chu_vv": bool(RE_VV.match(d.text))}))
                continue
            out.append(Khoi([d], "khac", "khong_ro", "dau_trai")); i += 1
        return out

    def gan_vai_dau_ocr(self, trai, phai):
        """Vùng đầu khi lớp chữ là OCR: không có đậm/nghiêng, chữ hoa không tin được.
        Gán theo THỨ TỰ và HÀNG: cột phải = quốc hiệu, tiêu ngữ, địa danh-ngày; ô số = dòng cột trái
        cùng hàng với dòng địa danh-ngày; trên nó là cơ quan; dưới nó là V/v (công văn)."""
        out = []
        ph = [d for d in phai if not chi_gach(d.text) and not la_rac(d.text)]
        vai_phai = {}
        thu_tu = ["quoc_hieu", "tieu_ngu", "dia_danh_ngay"]
        k = 0
        for d in ph:
            if RE_KHAN.match(d.text) and len(d.text) <= 25:
                vai_phai[id(d)] = "do_khan"; continue
            if k < 3:
                vai_phai[id(d)] = thu_tu[k]; k += 1
            elif vai_phai and list(vai_phai.values())[-1] == "dia_danh_ngay":
                vai_phai[id(d)] = "dia_danh_ngay"      # dòng ngày xuống dòng
        hang_ngay = next((d for d in ph if vai_phai.get(id(d)) == "dia_danh_ngay"), None)
        grp_ngay = []
        for d in phai:
            v = vai_phai.get(id(d))
            if v is None:
                out.append(Khoi([d], "khac", "chac" if chi_gach(d.text) else "khong_ro", "dau_phai",
                                {"duong_ke_chu": chi_gach(d.text), "rac_ocr": la_rac(d.text) and not chi_gach(d.text)}))
            elif v == "dia_danh_ngay":
                grp_ngay.append(d)
            else:
                out.append(Khoi([d], v, "vua", "dau_phai", {"thu_tu_cot": True}))
        if grp_ngay:
            out.append(Khoi(grp_ngay, "dia_danh_ngay", "vua", "dau_phai", {"thu_tu_cot": True}))
        # cột trái
        so = None
        if hang_ngay is not None:
            cands = [d for d in trai if abs(d.top - hang_ngay.top) <= 8 and not chi_gach(d.text)]
            so = cands[0] if cands else None
        if so is None:
            # không có hàng ngày: dòng đầu tiên sau khoảng trống lớn nhất trong cột trái
            gaps = [(b.top - a.bottom, b) for a, b in zip(trai, trai[1:]) if not chi_gach(b.text)]
            so = max(gaps, key=lambda g: g[0])[1] if gaps else None
        sau_so = False
        i = 0
        while i < len(trai):
            d = trai[i]
            if chi_gach(d.text) or la_rac(d.text):
                out.append(Khoi([d], "khac", "chac" if chi_gach(d.text) else "khong_ro", "dau_trai",
                                {"duong_ke_chu": chi_gach(d.text), "rac_ocr": not chi_gach(d.text)}))
                i += 1; continue
            if RE_KHAN.match(d.text) and len(d.text) <= 25:
                out.append(Khoi([d], "do_khan", "vua", "dau_trai", {"khop_chu_khan": True})); i += 1; continue
            if d is so:
                out.append(Khoi([d], "so_ky_hieu", "vua", "dau_trai",
                                {"cung_hang_ngay": hang_ngay is not None, "khop_chu_so": bool(RE_SO.match(d.text)),
                                 "lech_hang_pt": r1(abs(d.top - hang_ngay.top)) if hang_ngay is not None else None}))
                sau_so = True; i += 1; continue
            if not sau_so:
                out.append(Khoi([d], "co_quan", "vua", "dau_trai", {"tren_o_so": True})); i += 1; continue
            grp = [d]; i += 1
            while i < len(trai) and not chi_gach(trai[i].text) and trai[i].top - grp[-1].bottom < 0.9 * d.size:
                grp.append(trai[i]); i += 1
            vai = "vv" if self.loai in ("cong_van", "khac") or RE_VV.match(d.text) else "khac"
            out.append(Khoi(grp, vai, "vua" if vai == "vv" else "khong_ro", "dau_trai",
                            {"khop_chu_vv": bool(RE_VV.match(d.text))}))
        return out

    # -- gom dòng thân thành đoạn
    def gom_doan(self, dongs):
        """Gom dòng thân thành đoạn bằng thụt lề, khoảng cách dòng, kiểu chữ, canh lề."""
        L0, R0 = self.do["L0"], self.do["R0"]
        buoc = self.do["buoc"]
        blocks = []
        prev = None
        for d in dongs:
            moi = False
            R0 = self.le(prev)[1] if prev is not None else self.do["R0"]
            if prev is None or d.trang != prev.trang:
                moi = True
            elif chi_gach(d.text) or chi_gach(prev.text):
                moi = True              # dòng kẻ bằng ký tự luôn là khối riêng
            else:
                gap = d.top - prev.top
                if gap > 1.45 * buoc:
                    moi = True
                elif d.can == "giua" or prev.can == "giua":
                    # dòng canh giữa: chỉ nối nếu cùng canh giữa, cùng kiểu
                    moi = not (d.can == "giua" and prev.can == "giua" and d.dam == prev.dam
                               and d.nghieng == prev.nghieng
                               and (self.ocr or abs(d.size - prev.size) < 0.6)
                               and abs(d.hoa - prev.hoa) < 0.5)
                elif abs(d.thut) <= (4 if self.ocr else 3) and prev.x1 >= R0 - (30 if self.ocr else 4) and not prev.dam_dau_dong():
                    moi = False         # dòng trước chạm lề phải, dòng này về lề trái: nối đoạn
                elif d.thut >= 8 and d.thut <= 80:
                    moi = True          # thụt lề dòng đầu
                elif prev.x1 < R0 - 25 and prev.can in ("trai", "thut", "khac"):
                    moi = True          # dòng trước kết thúc sớm
                elif not self.ocr and (d.dam != prev.dam or d.nghieng != prev.nghieng or abs(d.size - prev.size) >= 1):
                    moi = True
                elif d.thut < -4:
                    moi = True
            if moi:
                blocks.append([d])
            else:
                blocks[-1].append(d)
            prev = d
        return blocks

    # -- vùng ký / nơi nhận
    def la_dau_vung_ky(self, d):
        C0, L0 = self.do["C0"], self.do["L0"]
        if d.can == "giua" or RE_SOTRANG.match(d.text):
            return False
        manh = tach_manh(d, 3 * max(d.size, 10))
        if self.ocr:
            # OCR: không có đậm/nghiêng/cỡ tin được => chỉ còn nhãn "Nơi nhận" ở lề trái (dựa vào chữ)
            return bool(RE_NN.match(manh[0].text)) and manh[0].x0 < self.le(d)[0] + 40
        for m in manh:
            # mảnh nằm nửa phải, không canh giữa trang, đậm (chức vụ ký)
            if m.x0 > C0 - 30 and abs(m.cx - C0) > 40 and m.dam and m.hoa >= 0.6:
                return True
        m0 = manh[0]
        # nhãn nơi nhận: cỡ nhỏ hơn thân, đậm+nghiêng, ở lề trái
        if m0.size <= self.do["co_than"] - 1.5 and m0.dam and m0.nghieng and m0.x0 < L0 + 20:
            return True
        return False

    def gan_vai_ky(self, dongs):
        """dongs: các dòng vùng ký (đã sắp xếp). Tách trái/phải theo khoảng trống."""
        out = []
        C0, L0 = self.do["C0"], self.do["L0"]
        trai, phai = [], []
        for d in dongs:
            for m in tach_manh(d, 3 * max(d.size, 10)):
                m.thut = m.x0 - self.le(d)[0]
                if m.cx >= C0 + 5 and m.x0 > C0 - 60:
                    m.can = "cot_phai"; phai.append(m)
                else:
                    m.can = "cot_trai"; trai.append(m)
        # --- nơi nhận (trái)
        if trai:
            co_nn = Counter(round(m.size * 2) / 2 for m in trai[1:]).most_common(1)
            co_nn = co_nn[0][0] if co_nn else trai[0].size
            items = []
            first = trai[0]
            nhan_tieu = first.dam and first.nghieng
            start = 0
            if nhan_tieu or RE_NN.match(first.text):
                tin = "chac" if (nhan_tieu and first.size < self.do["co_than"]) else "vua"
                out.append(Khoi([first], "nn_tieu", tin, "ky_trai",
                                {"khop_chu_nn": bool(RE_NN.match(first.text))}))
                start = 1
            rest = trai[start:]
            if rest:
                x_muc = min(m.x0 for m in rest)
                co_muc = Counter(m.size for m in rest).most_common(1)[0][0]
                gach = sum(1 for m in rest if m.text.lstrip()[:1] in "-–+•") >= 0.5 * len(rest)
                for m in rest:
                    nho = (not self.ocr) and m.size <= co_muc - 1.5
                    if nho:
                        m.o12 = True
                    noi = (items and not nho and not getattr(items[-1][-1], "o12", False)
                           and m.top - items[-1][-1].bottom < 0.8 * m.size
                           and (abs(m.x0 - x_muc) > 2.5 or (gach and m.text.lstrip()[:1] not in "-–+•")))
                    if noi:
                        items[-1].append(m)
                    elif nho and items and getattr(items[-1][-1], "o12", False):
                        items[-1].append(m)
                    else:
                        items.append([m])
                sau_luu = False
                for it in items:
                    t = it[0].text
                    if getattr(it[0], "o12", False):
                        out.append(Khoi(it, "o12", "chac" if sau_luu else "vua", "ky_trai",
                                        {"co_muc_nn_pt": co_muc}))
                        continue
                    if sau_luu and not RE_LUU.match(t) and t.lstrip()[:1] not in "-–+•":
                        out.append(Khoi(it, "o12", "vua", "ky_trai"))
                        continue
                    small = it[0].size <= self.do["co_than"] - 1.5
                    o12_cung_dong = None
                    if RE_LUU.match(t):
                        # ô 12 viết liền cuối dòng "Lưu: …" (vd. "Lưu: VT, KGVX. LT"): tách các từ sau
                        # từ cuối cùng kết thúc bằng "." hoặc ")" — dựa vào chữ nên chỉ ghi "vua"
                        last = it[-1]; tus = last.tus
                        cut = None
                        for j in range(len(tus) - 1):
                            if tus[j].text.endswith((".", ")")):
                                cut = j
                        if cut is not None:
                            du = tus[cut + 1:]
                            chu_cai = sum(1 for t in du for c in t.text if c.isalpha())
                            if du and 1 <= chu_cai <= 12 and len(du) <= 3:
                                o12_cung_dong = Dong(du, last.trang)
                                o12_cung_dong.can = "cot_trai"; o12_cung_dong.thut = o12_cung_dong.x0 - L0
                                con_lai = Dong(tus[:cut + 1], last.trang)
                                con_lai.can = last.can; con_lai.thut = last.thut
                                it = it[:-1] + [con_lai]
                    out.append(Khoi(it, "nn", "chac" if small and nhan_tieu else "vua", "ky_trai",
                                    {"x_muc_pt": r1(x_muc)}))
                    if o12_cung_dong is not None:
                        # cỡ chữ nhỏ hơn mục nơi nhận ≥ 1.5pt: dấu hiệu kiểu chữ xác nhận ô 12
                        nho12 = (not self.ocr) and o12_cung_dong.size <= it[-1].size - 1.5
                        out.append(Khoi([o12_cung_dong], "o12", "chac" if nho12 else "vua", "ky_trai",
                                        {"cung_dong_luu": True,
                                         "cach_tu_truoc_pt": r1(o12_cung_dong.x0 - it[-1].x1)}))
                    if RE_LUU.match(t):
                        sau_luu = True
        # --- chữ ký (phải), OCR: theo vị trí — dòng sau khoảng trống lớn nhất là họ tên
        if phai and self.ocr:
            tot = [m for m in phai if not la_rac(m.text)]
            ten = None
            if len(tot) >= 2:
                gaps = [(b.top - a.bottom, b) for a, b in zip(tot, tot[1:])]
                g, ten = max(gaps, key=lambda x: x[0])
                ten.gap_tren = g
            for m in phai:
                if la_rac(m.text):
                    out.append(Khoi([m], "khac", "khong_ro", "ky_phai", {"rac_ocr": True}))
                elif m is ten:
                    out.append(Khoi([m], "ky_ho_ten", "vua", "ky_phai", {"khoang_tren_pt": r1(m.gap_tren)}))
                elif ten is None or m.top < ten.top:
                    out.append(Khoi([m], "ky_chuc_vu", "vua", "ky_phai"))
                else:
                    out.append(Khoi([m], "khac", "khong_ro", "ky_phai"))
            phai = []
        if phai:
            dam = [m for m in phai if m.dam]
            # họ tên: dòng đậm cuối, không hoa toàn bộ, đứng sau khoảng trống lớn
            ten = None
            if dam:
                last = dam[-1]
                prev_d = [m for m in phai if m.top < last.top - 1]
                gap = last.top - prev_d[-1].bottom if prev_d else 0
                if last.hoa < 0.7:
                    ten = last
                    ten.gap_tren = gap
            for m in phai:
                if m is ten:
                    # dòng đậm cuối cột phải, chữ thường: họ tên. Văn bản ký số có thể không chừa
                    # khoảng trống chữ ký nên khoảng trên chỉ ghi lại, không quyết định độ tin
                    out.append(Khoi([m], "ky_ho_ten", "chac", "ky_phai", {"khoang_tren_pt": r1(m.gap_tren)}))
                elif m.dam and m.hoa >= 0.7 and (ten is None or m.top < ten.top):
                    out.append(Khoi([m], "ky_chuc_vu", "chac", "ky_phai"))
                else:
                    out.append(Khoi([m], "khac", "khong_ro", "ky_phai"))
        return out

    # -- gán vai thân
    def gan_vai_than(self, blocks):
        loai = self.loai
        out = []
        co = self.do["co_than"]
        pha = "mo_dau"   # mo_dau -> trich_yeu -> can_cu -> than
        da_ten_loai = da_chu_the = da_menh_lenh = False
        da_kg = False
        kg_x = None
        skip = set()
        for bi, B in enumerate(blocks):
            if bi in skip:
                continue
            d0 = B[0]
            text = " ".join(d.text for d in B)
            # đoạn nối sang trang: dòng đầu trang về lề trái, dòng cuối khối trước (trang trước) chạm lề phải
            if out and bi > 0 and d0.trang != blocks[bi - 1][-1].trang and abs(d0.thut) <= 3:
                pl = blocks[bi - 1][-1]
                if pl.x1 >= self.le(pl)[1] - 4 and out[-1].vai in ("doan", "dieu", "can_cu", "muc", "kinh_gui_muc"):
                    out.append(Khoi(B, out[-1].vai, out[-1].do_tin, "than",
                                    {"noi_trang": True, "x1_dong_truoc_pt": r1(pl.x1)}))
                    continue
            dam_all = all(d.dam for d in B)
            ngh_all = all(d.nghieng for d in B)
            hoa = ti_le_hoa(text)
            giua = all(d.can == "giua" for d in B)
            # số trang, đầu trang
            if len(B) == 1 and RE_SOTRANG.match(text) and (d0.top < 70 or d0.top > self.trangs[d0.trang - 1]["h"] - 70 or giua):
                out.append(Khoi(B, "khac", "chac", "le_trang", {"so_trang": True})); continue
            if len(B) == 1 and chi_gach(text):
                out.append(Khoi(B, "khac", "chac", "than", {"duong_ke_chu": True})); continue
            Lc, Rc = self.le(d0)
            Cc = (Lc + Rc) / 2
            kieu_dam = dam_all or self.ocr       # OCR không có thông tin đậm: không dùng làm điều kiện
            # ---- độ khẩn đặt riêng trước tên loại (chỉ nhận ra nhờ chữ)
            if pha == "mo_dau" and not da_ten_loai and len(B) == 1 and RE_KHAN.match(text) and len(text) <= 25:
                out.append(Khoi(B, "do_khan", "vua", "than", {"khop_chu_khan": True})); continue
            # ---- mở đầu: tên loại / trích yếu
            if (pha == "mo_dau" and not da_ten_loai and giua and kieu_dam and hoa >= 0.85
                    and (self.ocr or d0.size >= co - 0.6)):
                da_ten_loai = True
                # loại văn bản thực theo tên loại (dấu hiệu phụ bằng chữ): đổi khung suy cho phần thân
                tl = re.sub(r"\s+", " ", text.strip().upper())
                for tien_to, lv in (("QUYẾT ĐỊNH", "quyet_dinh"), ("THÔNG BÁO", "thong_bao"), ("CÔNG ĐIỆN", "cong_dien")):
                    if tl.startswith(tien_to) and lv != loai:
                        self.loai_suy = lv; loai = lv
                out.append(Khoi(B, "ten_loai", "chac", "than")); pha = "trich_yeu"; continue
            if pha == "trich_yeu" and kieu_dam and hoa < 0.85 and all(abs(d.cx - Cc) <= 22 for d in B):
                # trích yếu: các dòng đậm, tâm trùng tâm vùng chữ, liền sau tên loại (gộp nhiều khối)
                grp = list(B)
                while (bi + 1 < len(blocks) and all((d.dam or self.ocr) and abs(d.cx - Cc) <= 22 and not chi_gach(d.text) for d in blocks[bi + 1])
                       and blocks[bi + 1][0].trang == grp[-1].trang
                       and blocks[bi + 1][0].top - grp[-1].top < 1.45 * self.do["buoc"]
                       and ti_le_hoa(" ".join(d.text for d in blocks[bi + 1])) < 0.85):
                    bi += 1; grp += blocks[bi]; skip.add(bi)
                tin = "chac" if all(d.can == "giua" for d in grp) or len(grp) > 1 else "vua"
                out.append(Khoi(grp, "trich_yeu", tin, "than",
                                {"lech_tam_max_pt": r1(max(abs(d.cx - Cc) for d in grp))}))
                pha = "sau_trich_yeu"; continue
            if (loai == "quyet_dinh" and pha in ("trich_yeu", "sau_trich_yeu") and not da_chu_the and not da_menh_lenh
                    and dam_all and hoa >= 0.85 and all(abs(d.cx - Cc) <= 15 for d in B) and not giua
                    and bi + 1 < len(blocks) and all(d.dam and abs(d.cx - Cc) <= 15 for d in blocks[bi + 1])
                    and blocks[bi + 1][0].top - B[-1].top < 1.45 * self.do["buoc"]
                    and blocks[bi + 1][0].trang == B[-1].trang):
                # thẩm quyền ban hành dài nhiều dòng: dòng đầu gần kín bề ngang nên không "canh giữa"
                # theo lề, nhưng mọi dòng đều đậm, in hoa, tâm trùng tâm vùng chữ => gộp với khối sau
                bi += 1; skip.add(bi); B = B + blocks[bi]
                giua = True
                text = " ".join(d.text for d in B)
            if pha in ("trich_yeu", "sau_trich_yeu", "mo_dau") and giua and dam_all and hoa >= 0.85 and loai == "quyet_dinh" and not da_chu_the and not da_menh_lenh:
                # thẩm quyền ban hành: canh giữa, đậm hoa, trước căn cứ (nghiêng)
                nxt = blocks[bi + 1] if bi + 1 < len(blocks) else None
                if nxt is not None and all(d.nghieng for d in nxt):
                    da_chu_the = True
                    out.append(Khoi(B, "chu_the", "chac", "than")); pha = "can_cu"; continue
                if text.rstrip().endswith(":"):
                    da_menh_lenh = True
                    out.append(Khoi(B, "menh_lenh", "vua", "than")); pha = "than"; continue
                da_chu_the = True
                out.append(Khoi(B, "chu_the", "vua", "than")); pha = "can_cu"; continue
            # ---- kính gửi (công văn): khối trước thân, thụt sâu hoặc canh giữa, không đậm
            if loai in ("cong_van", "cong_dien", "khac") and pha in ("mo_dau", "trich_yeu", "sau_trich_yeu") and not da_kg:
                if (d0.thut > 60 or giua) and not dam_all and RE_KG.match(text):
                    da_kg = True
                    # x của nơi nhận = từ đầu tiên sau từ kết thúc bằng ":" (nếu cùng dòng)
                    ends = [t for t in d0.tus if t.text.endswith(":")]
                    kg_x = None
                    if ends:
                        idx = d0.tus.index(ends[0])
                        if idx + 1 < len(d0.tus):
                            kg_x = d0.tus[idx + 1].x0
                    out.append(Khoi([d0], "kinh_gui", "chac" if (d0.thut > 60 or giua) else "vua", "than",
                                    {"khop_chu_kg": True, "cung_dong_noi_nhan": kg_x is not None}))
                    # gom các dòng thụt sâu, không đậm, liền ngay sau (kể cả các khối kế tiếp)
                    lines = list(B[1:])
                    while bi + 1 < len(blocks):
                        nb = blocks[bi + 1]
                        last = lines[-1] if lines else d0
                        if (nb[0].thut > 60 and not all(d.dam for d in nb) and nb[0].trang == last.trang
                                and nb[0].top - last.top < 1.45 * self.do["buoc"]):
                            bi += 1; skip.add(bi); lines += nb
                        else:
                            break
                    if lines:
                        if kg_x is None:
                            kg_x = min(d.x0 for d in lines)
                        gach = sum(1 for d in lines if d.text.lstrip()[:1] in "-–+•") >= 1
                        cur = []
                        for d in lines:
                            dau_muc = abs(d.x0 - kg_x) <= 4 and (not gach or d.text.lstrip()[:1] in "-–+•")
                            if dau_muc and cur:
                                out.append(Khoi(cur, "kinh_gui_muc", "chac", "than", {"x_muc_pt": r1(kg_x)})); cur = [d]
                            else:
                                cur.append(d)
                        out.append(Khoi(cur, "kinh_gui_muc",
                                        "chac" if abs(cur[0].x0 - kg_x) <= 6 else "vua", "than", {"x_muc_pt": r1(kg_x)}))
                    pha = "than"; continue
            # ---- công điện: dòng thẩm quyền "… điện:" (canh giữa, in hoa) rồi danh sách nơi nhận
            if (loai == "cong_dien" and pha in ("trich_yeu", "sau_trich_yeu") and not da_chu_the
                    and len(B) <= 3 and hoa >= 0.6 and kieu_dam and all(abs(d.cx - Cc) <= 25 for d in B)):
                grp = list(B)
                # nhãn "Điện:" xuống dòng riêng ngay dưới
                if (bi + 1 < len(blocks) and len(blocks[bi + 1]) == 1 and RE_DIEN.match(blocks[bi + 1][0].text)
                        and blocks[bi + 1][0].trang == grp[-1].trang):
                    bi += 1; skip.add(bi); grp += blocks[bi]
                da_chu_the = True
                tg = " ".join(d.text for d in grp)
                out.append(Khoi(grp, "dien", "chac" if (giua and dam_all) else "vua", "than",
                                {"lech_tam_max_pt": r1(max(abs(d.cx - Cc) for d in grp)),
                                 "khop_chu_dien": bool(re.search(r"[đd]i[ệe]n\s*:", tg, re.I))}))
                # nơi nhận công điện: các khối liền sau, bước dòng không vượt 1,5 lần bước dòng thân;
                # dừng ở khoảng trống lớn trước đoạn thân đầu tiên
                lines = []
                last = grp[-1]
                while bi + 1 < len(blocks):
                    nb = blocks[bi + 1]
                    if nb[0].trang != last.trang:
                        break
                    if lines and nb[0].top - last.top > 1.5 * self.do["buoc"]:
                        break
                    if not lines and nb[0].top - last.top > 3.5 * self.do["buoc"]:
                        break
                    bi += 1; skip.add(bi); lines += nb; last = nb[-1]
                if lines:
                    # đầu mục = dòng có x0 trùng x0 dòng đầu tiên (thẳng cột); dòng nối tiếp về lề khác.
                    # Gạch đầu dòng chỉ dùng để đối chiếu: hai cách tách khớp nhau => chac
                    x_muc = lines[0].x0
                    dau_hh = [abs(d.x0 - x_muc) <= 3 for d in lines]
                    dau_ch = [d.text.lstrip()[:1] in "-–+•" for d in lines]
                    gach = any(dau_ch)
                    khop = (not gach) or dau_hh == dau_ch
                    if self.ocr or not khop:
                        dau_list = dau_ch if gach else dau_hh
                    else:
                        dau_list = dau_hh
                    tin = "chac" if (khop and not self.ocr) else "vua"
                    cur = []
                    for d, dau in zip(lines, dau_list):
                        if dau and cur:
                            out.append(Khoi(cur, "dien_muc", tin, "than",
                                            {"x_muc_pt": r1(x_muc), "cong_dien": True, "khop_gach_dau_dong": khop}))
                            cur = [d]
                        else:
                            cur.append(d)
                    out.append(Khoi(cur, "dien_muc", tin, "than",
                                    {"x_muc_pt": r1(x_muc), "cong_dien": True, "khop_gach_dau_dong": khop}))
                pha = "than"; continue
            # ---- công điện: khối nào trước thân mà không khớp quy tắc trên => không đoán
            if loai == "cong_dien" and pha in ("mo_dau", "sau_trich_yeu", "trich_yeu") and not da_chu_the:
                thuong = (not dam_all and abs(d0.thut - self.do["thut_dau"]) <= 4 and len(B) >= 2)
                if not thuong:
                    out.append(Khoi(B, "khac", "khong_ro", "than", {"cong_dien_chua_kiem": True}))
                    if pha == "trich_yeu":
                        pha = "sau_trich_yeu"
                    continue
            # ---- căn cứ (quyết định): đoạn nghiêng trước mệnh lệnh
            if loai == "quyet_dinh" and not da_menh_lenh and ngh_all and not dam_all:
                # nghiêng, đứng giữa trích yếu và mệnh lệnh: căn cứ. Chắc khi đã có chủ thể, hoặc khi
                # vị trí + kiểu chữ được chữ đầu đoạn ("Căn cứ", "Xét", "Theo đề nghị") xác nhận
                tin = "chac" if (da_chu_the or (pha in ("sau_trich_yeu", "can_cu") and RE_CC.match(text))) else "vua"
                out.append(Khoi(B, "can_cu", tin, "than", {"khop_chu_cc": bool(RE_CC.match(text))}))
                pha = "can_cu"; continue
            if loai == "quyet_dinh" and not da_menh_lenh and giua and dam_all and hoa >= 0.85 and pha in ("can_cu", "sau_trich_yeu", "trich_yeu"):
                da_menh_lenh = True
                out.append(Khoi(B, "menh_lenh", "chac" if pha == "can_cu" else "vua", "than")); pha = "than"; continue
            if pha in ("mo_dau", "trich_yeu", "sau_trich_yeu", "can_cu"):
                pha = "than"
            # ---- thân
            if giua and dam_all and hoa >= 0.85:
                out.append(Khoi(B, "muc", "chac", "than")); continue
            if dam_all and hoa >= 0.85 and d0.can in ("trai", "thut", "deu"):
                out.append(Khoi(B, "muc", "chac", "than")); continue
            if dam_all and RE_LAMA.match(text):
                out.append(Khoi(B, "muc", "vua", "than", {"khop_chu_la_ma": True})); continue
            if 0.03 < d0.dam_dau < 0.6 and B[0].tus[0].dam:
                # chạy đậm đầu đoạn rồi chữ thường: kiểu "Điều n."
                if loai == "quyet_dinh":
                    tin = "chac" if RE_DIEU.match(text) else "vua"
                    out.append(Khoi(B, "dieu", tin, "than", {"khop_chu_dieu": bool(RE_DIEU.match(text))})); continue
                if RE_DIEU.match(text):
                    out.append(Khoi(B, "dieu", "vua", "than", {"khop_chu_dieu": True})); continue
                # ngoài quyết định không có cấu trúc "Điều": đoạn mở đầu bằng chạy đậm là đoạn thân
                out.append(Khoi(B, "doan", "chac" if loai != "quyet_dinh" else "vua", "than",
                                {"dam_dau_doan": True})); continue
            if dam_all and RE_DIEU.match(text):
                out.append(Khoi(B, "dieu", "vua", "than", {"khop_chu_dieu": True})); continue
            if giua and (dam_all or ngh_all) and len(B) <= 3:
                # khối canh giữa lạ trong thân
                out.append(Khoi(B, "khac", "khong_ro", "than")); continue
            if dam_all:
                # đậm trọn đoạn nhưng không in hoa, không số La Mã: theo bảng vai không phải "muc"
                out.append(Khoi(B, "doan", "chac", "than", {"dam_ca_doan": True})); continue
            if d0.can in ("deu", "trai", "thut") or d0.thut > -4:
                tin = "chac" if ((self.ocr or d0.size == co) and abs(d0.thut) < 80) else "vua"
                out.append(Khoi(B, "doan", tin, "than")); continue
            out.append(Khoi(B, "khac", "khong_ro", "than"))
        return out

    # -- chạy
    def chay(self):
        kiem_cam_mo(self.pdf_path)
        self.doc()
        tat_ca = []
        per_page = []
        for tr in self.trangs:
            ds = gom_dong(tr["tus"], tr["so"]) if tr["tus"] else []
            per_page.append(ds)
            tat_ca.extend(ds)
        if not tat_ca:
            raise SystemExit("PDF không có lớp chữ")
        self.ocr = self.trangs[0]["ocr"]
        self.le_trang = {}
        self.do_van_ban(tat_ca)
        if self.ocr:
            self.gan_le_cuc_bo(tat_ca)
        W = self.trangs[0]["w"]
        trai, phai, con1 = self.tach_dau(per_page[0], W)
        khois = self.gan_vai_dau(trai, phai)
        # thân: dòng còn lại trang 1 + các trang sau; bỏ chữ trong bảng
        than = []
        bang_khoi = []
        # trang khác khổ (vd. phụ lục khổ ngang): lề riêng của trang đó
        for idx, ds in enumerate(per_page):
            tr = self.trangs[idx]
            if ds and abs(tr["w"] - self.trangs[0]["w"]) > 30:
                x0s = sorted(d.x0 for d in ds); x1s = sorted(d.x1 for d in ds)
                self.le_trang[tr["so"]] = (x0s[int(0.05 * (len(x0s) - 1))], x1s[int(0.95 * (len(x1s) - 1))])
        for idx, ds in enumerate([con1] + per_page[1:]):
            tr = self.trangs[0] if idx == 0 else self.trangs[idx]
            for d in ds:
                # số trang: dòng chỉ có số, nằm sát mép trên/dưới trang
                if RE_SOTRANG.match(d.text) and (d.top < 0.09 * tr["h"] or d.bottom > 0.91 * tr["h"]):
                    self.gan_can(d)
                    bang_khoi.append(Khoi([d], "khac", "chac", "le_trang",
                                          {"so_trang": True, "cach_mep_pt": r1(min(d.top, tr["h"] - d.bottom))}))
                    continue
                # chú thích chân trang: cỡ nhỏ hơn thân ≥ 2.5pt, ở 1/4 dưới trang, mở đầu bằng số tham chiếu
                if (not self.ocr and d.size <= self.do["co_than"] - 2.5 and d.top > 0.75 * tr["h"]
                        and d.tus and d.tus[0].text.isdigit() and len(d.tus) > 2):
                    self.gan_can(d)
                    bang_khoi.append(Khoi([d], "khac", "vua", "than",
                                          {"chu_thich_chan_trang": True, "cach_day_pt": r1(tr["h"] - d.bottom)}))
                    continue
                if self.ocr and la_rac(d.text) and not RE_DIEN.match(d.text) and not chi_gach(d.text):
                    # mảnh rác OCR (con dấu, chữ ký, vết bẩn): không cho cắt đoạn
                    self.gan_can(d)
                    bang_khoi.append(Khoi([d], "khac", "khong_ro", "than", {"rac_ocr": True}))
                    continue
                inb = None
                for b in tr["bangs"]:
                    if d.x0 >= b[0] - 2 and d.x1 <= b[2] + 2 and d.top >= b[1] - 2 and d.bottom <= b[3] + 2:
                        inb = b; break
                if inb:
                    d.thut = d.x0 - self.do["L0"]; d.can = "bang"
                    bang_khoi.append(Khoi([d], "khac", "khong_ro", "bang",
                                          {"bang_hang": inb[4], "bang_cot": inb[5]}))
                else:
                    self.gan_can(d)
                    than.append(d)
        # khoảng trên
        for a, b in zip([None] + than, than):
            b.gap_tren = (b.top - a.bottom) if (a is not None and a.trang == b.trang) else None
        # cắt vùng ký: dòng đầu tiên thoả dấu hiệu ký; sau đó cả phần dưới trang đó
        ky_start = None
        for i, d in enumerate(than):
            if i < 3:
                continue
            if self.la_dau_vung_ky(d):
                ky_start = i; break
        if ky_start is not None:
            trang_ky = than[ky_start].trang
            vung_ky = [d for d in than[ky_start:] if d.trang == trang_ky]
            sau_ky = [d for d in than[ky_start:] if d.trang > trang_ky]
            than_chinh = than[:ky_start]
            self.ky_het = (trang_ky, max(d.bottom for d in vung_ky))
        else:
            vung_ky, sau_ky, than_chinh = [], [], than
        blocks = self.gom_doan(than_chinh)
        khois += self.gan_vai_than(blocks)
        if vung_ky:
            khois += self.gan_vai_ky(vung_ky)
        # sau vùng ký: phụ lục / văn bản kèm
        if sau_ky:
            pb = self.gom_doan(sau_ky)
            da_pl = False
            for B in pb:
                text = " ".join(d.text for d in B)
                giua = all(d.can == "giua" for d in B)
                if len(B) == 1 and RE_SOTRANG.match(text):
                    khois.append(Khoi(B, "khac", "chac", "le_trang", {"so_trang": True})); continue
                if giua and all(d.dam for d in B) and (not da_pl or RE_PL.match(text)):
                    da_pl = True
                    khois.append(Khoi(B, "pl_tieu", "khong_ro", "phu_luc")); continue
                khois.append(Khoi(B, "doan" if not giua else "khac", "khong_ro", "phu_luc"))
        khois += bang_khoi
        khois.sort(key=lambda k: (k.dongs[0].trang, k.dongs[0].top, k.dongs[0].x0))
        self.khois = khois
        return khois

    def ket_qua(self):
        docid = os.path.splitext(os.path.basename(self.pdf_path))[0]
        khoi = []
        for k in self.khois:
            j = k.to_json(self.do)
            # phần: "chinh" từ đầu văn bản tới hết vùng ký/nơi nhận; sau đó là "phu_luc"
            if self.ky_het is None:
                j["phan"] = "chinh"
            else:
                tk, yk = self.ky_het
                sau = j["trang"] > tk or (j["trang"] == tk and j["bbox"][1] > yk + 0.5)
                j["phan"] = "phu_luc" if sau else "chinh"
            if self.ocr:
                # lớp chữ OCR: không có kiểu chữ, chữ có lỗi nhận dạng => trần độ tin là "vua"
                j["dau_hieu"]["lop_chu_ocr"] = True
                if j["do_tin"] == "chac":
                    j["do_tin"] = "vua"
            khoi.append(j)
        return {
            "docid": docid,
            "nguon_nhan": NGUON,
            "sha256_pdf": sha256_file(self.pdf_path),
            "sha256_cong_cu": sha256_file(os.path.abspath(__file__)),
            "loai": self.loai,
            "loai_suy_tu_ten_loai": self.loai_suy,
            "lop_chu": "ocr" if self.ocr else "so",
            "co_vung_ky": self.ky_het is not None,
            "so_do_van_ban": {k: (r1(v) if isinstance(v, float) else v) for k, v in self.do.items()},
            "khoi": khoi,
        }


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 3:
        print(__doc__)
        return 2
    pdf, out_dir, loai = args
    s = BoSuy(pdf, loai)
    s.chay()
    res = s.ket_qua()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, res["docid"] + ".nhan.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    if "--in" in argv:
        print("#", res["docid"], res["loai"], res["so_do_van_ban"])
        for k in res["khoi"]:
            dh = k["dau_hieu"]
            chu = k["chu"].replace("\n", " ⏎ ")
            print(f"p{k['trang']} {'P' if k['phan'] == 'phu_luc' else ' '}y{k['bbox'][1]:6.1f} {k['vai']:<14}{k['do_tin']:<9}"
                  f"{dh['co_pt']:>4} {'B' if dh['dam'] else '-'}{'I' if dh['nghieng'] else '-'} "
                  f"{dh['can']:<9}{dh['thut_pt']:>6} | {chu[:110]}")
    c = Counter(k["vai"] for k in res["khoi"])
    t = Counter(k["do_tin"] for k in res["khoi"])
    print(path, len(res["khoi"]), "khối", dict(t), dict(c), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
