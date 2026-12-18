/* Bộ dựng thể thức văn bản (một nguồn sự thật cho màn hình, bản in và .docx) — Bàn soạn thảo VBHC, bản 2.
   Đầu vào: chuỗi văn bản (bản nháp của mô hình hoặc bản người đã sửa). Đầu ra: cây khối có vai trò, mỗi khối giữ khoảng ký tự gốc [tu, den).
   Nguyên tắc: chỉ tách và gắn vai trò, KHÔNG sửa chữ. Khối nào không nhận ra thì là đoạn thân, kèm ghi chú trong `chua_nhan`.
   Luật theo Phụ lục I NĐ 30/2020 và báo cáo hội đồng A3 §4 (22 luật), chạy thử trên bản nháp mô hình và văn bản thật bóc OCR.
   Dùng được trong trình duyệt (window.VB) và trong Node (module.exports) để chạy phép thử. */
(function (goc) {
  'use strict';
  const NFC = s => (s || '').normalize('NFC');
  const RE_QH = /CỘNG\s+H(?:OÀ|ÒA)\s+XÃ\s+HỘI\s+CHỦ\s+NGHĨA\s+VIỆT\s+NAM/i;
  const RE_TN = /Độc\s+lập\s*[-–—]\s*Tự\s+do\s*[-–—]\s*Hạnh\s+phúc/i;
  const RE_SO = /Số\s*:\s*(?:\d+[a-z]?|…|\.{2,}|_+)?\s*\/\s*[^\s,;]+/;   // văn bản ký số thật thường để trống số ("Số:   /QĐ-TTg"): hệ thống cấp số khi ký
  const RE_DDN = /\S[^\n]*?,\s*ngày\s*(?:\d{1,2}|…|\.{2,})?\s*tháng\s*(?:\d{1,2}|…|\.{2,})?\s*năm(?:\s+(?:\d{4}|…|\.{2,}))?(?=\s*$|\s{2,}|\s*\n)/m;   // ngày, tháng để trống khi chờ ký số
  const TEN_LOAI = ['QUYẾT ĐỊNH', 'THÔNG BÁO', 'CÔNG ĐIỆN', 'CHỈ THỊ', 'KẾ HOẠCH', 'BÁO CÁO', 'TỜ TRÌNH', 'NGHỊ QUYẾT', 'QUY CHẾ', 'QUY ĐỊNH', 'HƯỚNG DẪN', 'CHƯƠNG TRÌNH', 'BIÊN BẢN', 'GIẤY MỜI', 'THÔNG BÁO KẾT LUẬN'];
  const lech1 = (a, b) => {   // khoảng cách sửa ≤ 1 (thay, thêm, bớt một ký tự)
    if (a === b) return true; if (Math.abs(a.length - b.length) > 1) return false;
    let i = 0; while (i < a.length && a[i] === b[i]) i++;
    return a.slice(i + 1) === b.slice(i + 1) || a.slice(i) === b.slice(i + 1) || a.slice(i + 1) === b.slice(i);
  };
  const LOAI_TEN = s => { const t = (s || '').replace(/\s*\(.*\)\s*$/, '').trim().toUpperCase(); return TEN_LOAI.includes(t) ? t : ''; };
  const KHAN = /^\s*(HỎA TỐC|HOẢ TỐC|THƯỢNG KHẨN|KHẨN)\s*$/;
  const CHU = s => s.replace(/[^A-Za-zÀ-ỹĐđ]/g, '');
  const HOA_HET = s => { const c = CHU(s); return c.length >= 3 && c === c.toUpperCase() && c !== c.toLowerCase(); };
  const GON = s => s.replace(/\s+/g, ' ').trim();
  // Mở đầu một đơn vị mới (không nối với dòng trước)
  const RE_MO = /^\s*([-–+•]\s|\d{1,2}[.)]\s|[a-zđ][.)]\s|Điều\s+\d+|Chương\s+[IVXLC\d]+|Mục\s+\d+|Phần\s+[IVXLC\d]+|Căn\s+cứ|Xét\b|Theo\s+đề\s+nghị|Theo\s+báo\s+cáo|Kính\s+gửi|[IVXLC]+\.\s|N[ơo]i\s+nh[ậa]n|PH[ỤU]\s+L[ỤU]C|Phụ\s+lục\s)/;

  // ---------- 1. Phần đầu (cùng luật với loi.tach_phan_dau ở máy chủ; thêm khoảng ký tự cho từng ô)
  function tachDau(src) {
    const D = src.split('\n'); let i0 = D.findIndex(d => d.trim()); if (i0 < 0) return null;
    // bỏ vài dòng rác bản quét trước Quốc hiệu (dòng dưới 4 chữ cái)
    let k = i0; while (k < Math.min(i0 + 3, D.length) && !RE_QH.test(D[k]) && CHU(D[k]).length < 4) k++;
    if (!RE_QH.test(D[k] || '')) { const kq = D.findIndex((d, j) => j > i0 && j <= i0 + 8 && RE_QH.test(d)); if (kq > 0 && D.slice(i0, kq).every(d => d.trim().length < 60)) k = kq; }   // vài dòng chữ của dấu ký số (tên, thư điện tử, giờ) đứng trước Quốc hiệu: bỏ qua, giữ lại thành khối rác
    if (k < D.length && RE_QH.test(D[k])) i0 = k;
    if (!RE_QH.test(D[i0])) return null;
    let it = -1; for (let i = i0; i < Math.min(i0 + 3, D.length); i++) if (RE_TN.test(D[i])) { it = i; break; }
    if (it < 0) return null;
    let iso = -1; for (let i = it; i < Math.min(it + 7, D.length); i++) if (RE_SO.test(D[i])) { iso = i; break; }
    if (iso < 0) return null;
    let ing = -1; for (let i = it; i < Math.min(iso + 3, D.length); i++) if (RE_DDN.test(D[i].replace(RE_TN, ''))) { ing = i; break; }
    const ic = Math.max(iso, ing >= 0 ? ing : iso);
    const bd = []; let p = 0; for (const d of D) { bd.push(p); p += d.length + 1; }   // vị trí đầu mỗi dòng
    const r = {}; const cq = [];
    for (let i = i0; i <= ic; i++) {
      let d = D[i]; const lay = [];   // các khoảng [a,b) trong dòng đã thuộc ô bên phải hoặc ô số
      for (const [khoa, mau] of [['qh', RE_QH], ['tn', RE_TN], ['so', RE_SO]]) {
        if (r[khoa]) continue; const m = mau.exec(d);
        if (m) { r[khoa] = {chu: GON(m[0]), tu: bd[i] + m.index, den: bd[i] + m.index + m[0].length}; lay.push([m.index, m.index + m[0].length]); }
      }
      if (!r.dd) {
        let du = d.split(''); for (const [a, b] of lay) for (let j = a; j < b; j++) du[j] = '\u0000';
        const s = du.join(''); const m = RE_DDN.exec(s.replace(/\u0000/g, ' '));
        if (m) { let a = m.index; while (a < s.length && /\s/.test(s[a])) a++; r.dd = {chu: GON(m[0]), tu: bd[i] + a, den: bd[i] + m.index + m[0].length}; lay.push([a, m.index + m[0].length]); }
      }
      lay.sort((x, y) => x[0] - y[0]); let a = 0;
      for (const [x, y] of lay.concat([[d.length, d.length]])) {
        const manh = d.slice(a, x); const mm = /\S(?:.*\S)?/.exec(manh.replace(/[—–_\-]{3,}/g, m => ' '.repeat(m.length)));
        if (mm) { const t = mm[0].replace(/^[ \t:`']+|[ \t:`']+$/g, ''); if (t.length >= 2) cq.push({chu: GON(t), tu: bd[i] + a + mm.index + mm[0].indexOf(t), den: bd[i] + a + mm.index + mm[0].indexOf(t) + t.length}); }
        a = Math.max(a, y);
      }
    }
    if (!cq.length || cq.length > 5 || !r.so || cq.some(x => x.chu.length > 90)) return null;
    // in đậm: "ỦY BAN NHÂN DÂN" + "TỈNH/XÃ…" là MỘT tên cơ quan ban hành (đậm cả hai). Ngược lại dòng đầu là cơ quan chủ quản (không đậm).
    const RE_UB = /^(ỦY|UỶ)\s+BAN\s+NHÂN\s+DÂN$|^HỘI\s+ĐỒNG\s+NHÂN\s+DÂN$/i, RE_DV = /^(TỈNH|THÀNH\s+PHỐ|HUYỆN|QUẬN|THỊ\s+XÃ|XÃ|PHƯỜNG|ĐẶC\s+KHU)(?=\s|$)/   /* không dùng \b: chữ có dấu không phải 'chữ' với \b */;
    cq.forEach((x, i) => x.dam = i === cq.length - 1);
    for (let i = 0; i + 1 < cq.length; i++) if (RE_UB.test(cq[i].chu) && RE_DV.test(cq[i + 1].chu)) { cq[i].dam = true; cq[i + 1].dam = true; }
    const den = bd[ic] + D[ic].length;
    return {cq, so: r.so, qh: r.qh || null, tn: r.tn || null, dd: r.dd || null, tu: bd[i0], den, dong_cuoi: ic};
  }

  // ---------- 1b. Bảng kẻ (QĐ-56): mỗi hàng là một dòng `| ô | ô |`; dòng `| --- | --- |` ngăn đầu bảng với thân bảng; ô chỉ có `<` là gộp vào ô bên
  // trái, ô chỉ có `^` là gộp vào ô bên trên. Chữ trong ô giữ nguyên, mỗi ô giữ khoảng ký tự riêng để sửa tại chỗ từng ô.
  const RE_HANG = /^[ \t]*\|.*\|[ \t]*$/, RE_NGAN = /^:?-{3,}:?$/;
  function tachHang(raw, a) {
    const o = []; let i = raw.indexOf('|');
    for (;;) {
      const j = raw.indexOf('|', i + 1); if (j < 0) break;
      const s = raw.slice(i + 1, j), t = s.trim(); const k = t ? i + 1 + s.indexOf(t) : i + 1 + Math.min(1, s.length);
      o.push({chu: t, tu: a + k, den: a + k + t.length}); i = j;
    }
    return o;
  }
  const soCot = b => Math.max(0, ...b.hang.map(h => h.length));
  // Hình (QĐ-56): một dòng `![chú thích](hinh:mã)`; ảnh nằm trong phiên làm việc của trang (o.anh), chữ văn bản chỉ giữ chú thích và mã.
  const RE_HINH = /^([ \t]*)!\[([^\]\n]*)\]\((hinh:[a-z0-9]{4,32})\)[ \t]*$/;

  // ---------- 2. Gộp dòng ngắt cứng thành đơn vị (luật 22)
  function donVi(src, tu, den) {
    const out = []; let cur = null; let p = tu;
    const dongs = src.slice(tu, den).split('\n');
    // Chữ bóc từ PDF đã ban hành (pdftotext -layout) giữ thụt đầu dòng: dòng đầu đoạn thụt 2–14 dấu cách, dòng tràn sát lề.
    // Khi văn bản có kiểu đó thì dùng thụt lề để chia đoạn (đúng cả khi dòng tràn rơi vào sau dấu ':' ';' '.'); bản nháp không thụt thì theo dấu câu như cũ.
    const thut = r => r.length - r.trimStart().length;
    const coChu = dongs.filter(r => r.trim()); const nThut = coChu.filter(r => thut(r) >= 2 && thut(r) <= 14).length, nSat = coChu.filter(r => thut(r) === 0).length;
    const theoThut = coChu.length >= 8 && nThut >= 0.15 * coChu.length && nSat >= 0.3 * coChu.length;
    for (const raw of dongs) {
      const a = p, b = p + raw.length; p = b + 1;
      const mh = RE_HINH.exec(raw);
      if (mh) {   // dòng hình: một khối riêng, chú thích sửa tại chỗ được
        if (cur) { out.push(cur); cur = null; }
        const t0 = a + mh[1].length; out.push({hinh: {mo_ta: mh[2], ma: mh[3], tu_mt: t0 + 2, den_mt: t0 + 2 + mh[2].length}, tu: t0, den: a + raw.trimEnd().length});
        continue;
      }
      if (RE_HANG.test(raw)) {   // dòng bảng: không gộp với đoạn chữ; các dòng bảng liền nhau là một bảng
        if (cur) { out.push(cur); cur = null; }
        const o = tachHang(raw, a), tr = out[out.length - 1], ngan = o.length > 0 && o.every(x => RE_NGAN.test(x.chu)), het = a + raw.trimEnd().length;
        if (tr && tr.bang && tr.het + 1 === a) { if (ngan && !tr.so_dau && tr.hang.length) tr.so_dau = tr.hang.length; else tr.hang.push(o); tr.den = het; tr.het = b; }
        else out.push({bang: true, hang: ngan ? [] : [o], so_dau: 0, tu: a + raw.indexOf('|'), den: het, het: b});
        continue;
      }
      const g = raw.trim();
      if (!g) { if (cur) { out.push(cur); cur = null; } continue; }
      const s = a + raw.indexOf(g), e = s + g.length;
      const moi = RE_MO.test(g) || (HOA_HET(g) && g.length > 3) || (/^(.+?)\s+điện\s*:\s*$/.test(g) && HOA_HET(g.replace(/\s+điện\s*:\s*$/, ''))) || /^QUYẾT\s+(ĐỊNH|NGHỊ)\s*:\s*$/.test(g);
      const cuoi = cur ? cur.dong[cur.dong.length - 1] : '';
      const hoaNoi = cur && HOA_HET(g) && HOA_HET(cuoi) && cuoi.length >= 45 && !/[.;:!?]$/.test(cuoi) && !RE_MO.test(g);   // đề mục in hoa dài tự xuống dòng: một khối
      const giuaNoi = theoThut && cur && thut(raw) > 8 && cur.thut > 8 && !HOA_HET(g) && !HOA_HET(cuoi) && !/[.;:!?]$/.test(cuoi);   // khối canh giữa nhiều dòng (trích yếu): một khối
      const truocXong = cur && (theoThut ? ((thut(raw) >= 2 && !giuaNoi) || (HOA_HET(cuoi) && !hoaNoi)) : (/[.;:!?]$|\.\/\.$/.test(cuoi) || HOA_HET(cuoi)));
      if (!cur || (moi && !hoaNoi) || truocXong) { if (cur) out.push(cur); cur = {dong: [g], tu: s, den: e, thut: thut(raw)}; }
      else { cur.dong.push(g); cur.den = e; }
    }
    if (cur) out.push(cur);
    return out.map(u => u.hinh ? {chu: u.hinh.mo_ta, tu: u.tu, den: u.den, so_dong: 1, hinh: u.hinh} : u.bang ? {chu: u.hang.flat().map(x => x.chu).join(' '), tu: u.tu, den: u.den, so_dong: u.hang.length, bang: {hang: u.hang, so_dau: u.so_dau}}
                               : ({chu: u.dong.join(' ').replace(/\s+/g, ' '), tu: u.tu, den: u.den, so_dong: u.dong.length}));
  }

  // ---------- 3. Phần cuối: nơi nhận (trái) và quyền hạn, chức vụ, họ tên (phải). Cùng luật với xuat_docx._tach_cuoi, có khoảng ký tự.
  const laChucVu = x => { x = x.trim(); return /^(KT|TM|TL|TUQ|Q)\.\s/.test(x) || (HOA_HET(x) && x === x.toUpperCase() && !/^Lưu/i.test(x) && x.length >= 4); };
  const KW_CV = /(TRƯỞNG|TƯỚNG|CHỦ\s+TỊCH|CHỦ\s+NHIỆM|GIÁM\s+ĐỐC|PHÓ|CHÁNH|BÍ\s+THƯ|THƯ\s+KÝ|ỦY\s+VIÊN|UỶ\s+VIÊN|CHỈ\s+HUY|TỔNG\s+CỤC|^(KT|TM|TL|TUQ|Q)\.)/;
  const laChucDanh = x => { x = x.trim(); return laChucVu(x) && !/[,;]$/.test(x) && KW_CV.test(x); };   // chức vụ người ký: có từ chức vụ, không phải dãy viết tắt nơi nhận ("TNMT, TP, XD,")
  const benPhai = x => { x = x.trim(); const c = CHU(x); return !!c && ((c === c.toUpperCase() && !/[,;]$/.test(x) && (KW_CV.test(x) || !/,/.test(x))) || /^\[[^\]]+\]$/.test(x) || /^(?:[A-ZĐÀ-Ỹ][a-zà-ỹđ]+\s?){2,5}$/.test(x)); };
  function tachCuoi(src, tu, den) {
    const trai = [], phai = []; let p = tu;
    for (const raw of src.slice(tu, den).split('\n')) {
      const a0 = p; p += raw.length + 1; if (!raw.trim()) continue;
      const phan = []; const re = /\S(?:.*?\S)?(?=\s{3,}|\t|$)/g; let m;
      while ((m = re.exec(raw))) { if (m[0].trim()) phan.push({chu: m[0], tu: a0 + m.index, den: a0 + m.index + m[0].length}); if (re.lastIndex === m.index) re.lastIndex++; }
      if (!phan.length) continue;
      const dau = phan[0];
      const mn = /^(N[ơo]i\s+nh[ậa]n\s*:)\s*(.*)$/.exec(dau.chu);
      if (mn) {
        trai.push({vai: 'nn_tieu', chu: mn[1], tu: dau.tu, den: dau.tu + mn[1].length});
        if (mn[2]) { const o = {chu: mn[2], tu: dau.den - mn[2].length, den: dau.den}; if (laChucDanh(mn[2])) phai.push(o); else trai.push(Object.assign({vai: 'nn'}, o)); }
      } else if (/^[-–+]/.test(dau.chu)) {
        let tach = null;   // "- Như trên; PHÓ THỦ TƯỚNG": chức vụ dính cuối dòng nơi nhận. Không tách dòng "Lưu".
        if (!/^[-–+]\s*Lưu\s*:/.test(dau.chu)) { const re2 = /[;.)]\s+/g; let mm; while ((mm = re2.exec(dau.chu))) { const sau = dau.chu.slice(mm.index + mm[0].length); if (laChucDanh(sau)) { tach = [dau.chu.slice(0, mm.index + 1), sau]; break; } } }
        if (tach) { trai.push({vai: 'nn', chu: tach[0], tu: dau.tu, den: dau.tu + tach[0].length}); phai.push({chu: tach[1], tu: dau.den - tach[1].length, den: dau.den}); }
        else trai.push(Object.assign({vai: 'nn'}, dau));
      } else if (trai.length && /^[-–+]?\s*Lưu\s*:/.test(trai[trai.length - 1].chu) && !laChucDanh(dau.chu) && !/^\[[^\]]+\]$/.test(dau.chu.trim())
                 && (!benPhai(dau.chu) || (raw.length - raw.trimStart().length < 20 && !phan.slice(1).length) || phai.some(x => /^\[[^\]]+\]$/.test(x.chu.trim())))) trai.push(Object.assign({vai: 'nn_o12'}, dau));   // ô 12 sát dưới "Lưu": tên người soạn ("Tùng Giang") không phải họ tên người ký   // ô 12: ký hiệu người soạn, số bản
      else if (trai.length && trai[trai.length - 1].vai === 'nn' && /,$/.test(trai[trai.length - 1].chu.trim()) && !laChucDanh(dau.chu) && !/^\[[^\]]+\]$/.test(dau.chu.trim())) { const t = trai[trai.length - 1]; t.chu += ' ' + dau.chu.trim(); t.den = dau.den; }   // nơi nhận ngắt cứng giữa dãy viết tắt
      else if (benPhai(dau.chu)) phai.push(dau);
      else if (trai.length && trai[trai.length - 1].vai === 'nn') { const t = trai[trai.length - 1]; t.chu += ' ' + dau.chu.trim(); t.den = dau.den; }   // dòng nơi nhận bị ngắt cứng: nối vào mục trước (luật 18)
      else trai.push(Object.assign({vai: 'nn'}, dau));
      for (const x of phan.slice(1)) phai.push(x);
    }
    const ky = phai.map(x => Object.assign({}, x, {chu: GON(x.chu)}));
    let hoTen = null;
    { const t = trai[trai.length - 1]; const ten = t && t.vai === 'nn_o12' && /^(?:[A-ZĐ][a-zà-ỹđ]+\s){1,4}[A-ZĐ][a-zà-ỹđ]+$/.test(t.chu.trim());
      if (ten && !ky.length) { trai.pop(); ky.push(Object.assign({}, t, {chu: GON(t.chu)})); }   // bản quét mất dòng chức vụ: họ tên ở dòng cuối sau "Lưu" là người ký (QĐ-51)
      else if (ten && ky.length && !ky.some(x => /^\[[^\]]+\]$/.test(x.chu) || (!HOA_HET(x.chu) && /^(?:[A-ZĐ][a-zà-ỹđ]+\s?){2,5}$/.test(x.chu)))) { trai.pop(); ky.push(Object.assign({}, t, {chu: GON(t.chu)})); } }   // bản không thụt lề: dòng tên cuối cùng là người ký, không phải ô 12
    if (ky.length) { const c = ky[ky.length - 1]; if (/^\[[^\]]+\]$/.test(c.chu) || (!HOA_HET(c.chu) && /^(?:[A-ZĐÀ-Ỹ][a-zà-ỹđ]+\s?){2,5}$/.test(c.chu))) hoTen = ky.pop(); }
    return {nn: trai.map(x => Object.assign({}, x, {chu: GON(x.chu)})), ky, hoTen};
  }

  // ---------- 4. Toàn văn
  function dung(src, loai) {
    src = src || ''; const ghi = [];
    const dau = tachDau(src); let tuThan = dau ? dau.den : 0;
    // Nơi nhận
    const mN = /^[ \t]*N[ơo]i\s+nh[ậa]n\s*:/m.exec(src.slice(tuThan));
    const iN = mN ? tuThan + mN.index : src.length;
    // Phụ lục sau phần cuối
    let iPL = src.length; if (mN) { const mp = /^[ \t]*(PH[ỤU]\s+L[ỤU]C|Phụ\s+lục)(\s+[IVX\d]+)?\s*$/m.exec(src.slice(iN)); if (mp) iPL = iN + mp.index;
      const dong = src.slice(iN, iPL).split('\n'); let q = iN, thayTen = false;
      for (let k = 0; k < dong.length; k++) {
        const x = dong[k].replace(/\f/g, '').trim();
        if (thayTen && x && (/\f/.test(src.slice(iN, q)) || (HOA_HET(x) && x === x.toUpperCase() && x.length >= 15 && !KW_CV.test(x)))) { iPL = q; ghi.push('phu_luc_khong_tieu_de'); break; }
        if (/^\[[^\]]+\]$/.test(x) || /^(?:[A-ZĐ][a-zà-ỹđ]+\s){1,4}[A-ZĐ][a-zà-ỹđ]+$/.test(x)) thayTen = true;
        q += dong[k].length + 1;
      } }
    const DV = donVi(src, tuThan, iN);
    const tenMong = LOAI_TEN(loai); let saiTenLoai = null;
    const khoi = []; let trangThai = 0, soTy = 0; let dien = null, kg = null, vv = null, khan = null; let daCoThan = false, coTenLoai = false;
    for (let i = 0; i < DV.length; i++) {
      const u = DV[i]; let g = u.chu;
      if (u.hinh) { if (trangThai === 1) trangThai = 2; if (kg) kg.mo = false; if (dien) dien.mo = false; khoi.push(Object.assign({vai: 'hinh', chu: u.chu, tu: u.tu, den: u.den}, u.hinh)); daCoThan = true; continue; }
      if (u.bang) { if (trangThai === 1) trangThai = 2; if (kg) kg.mo = false; if (dien) dien.mo = false; khoi.push({vai: 'bang', chu: u.chu, tu: u.tu, den: u.den, hang: u.bang.hang, so_dau: u.bang.so_dau}); daCoThan = true; continue; }
      if (!coTenLoai && !daCoThan) { const g2 = g.replace(/^[—–_\-]{3,}\s*/, ''); if (g2 !== g && TEN_LOAI.some(t => g2 === t || g2 === t + ':')) g = g2; }   // "————— QUYẾT ĐỊNH": vạch kẻ của cột trái dính vào dòng tên loại
      if (!daCoThan && !coTenLoai && !vv && /^V\/v\b/.test(g)) {   // trích yếu công văn: cột trái dưới số (ô 5b)
        vv = Object.assign({vai: 'vv'}, u); let j = i + 1;
        // dòng tiếp của trích yếu có thể thụt bằng dấu cách (chữ dán từ PDF): giữa hai dòng chỉ có khoảng trắng và tối đa một lần xuống dòng (QĐ-51)
        while (j < DV.length && !RE_MO.test(DV[j].chu) && !/^Kính\s+gửi/.test(DV[j].chu) && DV[j].chu.length < 120 && !/[.:]$/.test(vv.chu) && /^[ \t]*\n?[ \t]*$/.test(src.slice(vv.den, DV[j].tu))) { vv.chu += ' ' + DV[j].chu; vv.den = DV[j].den; j++; }
        i = j - 1; continue;
      }
      if (/^\d{1,3}$/.test(g)) { khoi.push(Object.assign({vai: 'doan', so_trang: true}, u)); continue; }   // số trang lọt vào chữ (bóc từ PDF): giữ chữ, không mở phần thân, gắn cờ
      if (!daCoThan && KHAN.test(g)) { khan = Object.assign({vai: 'khan'}, u); continue; }
      if (!coTenLoai && !daCoThan && g.length >= 6 && g === g.toUpperCase() && !TEN_LOAI.some(t => g === t || g === t + ':')) {   // tên loại viết sai một chữ ("QUYÉT ĐỊNH"): vẫn nhận vai, gắn cờ để sửa
        const gn = g.normalize('NFC').replace(/:$/, ''); const dung = (tenMong && lech1(gn, tenMong)) ? tenMong : TEN_LOAI.find(t => lech1(gn, t));
        if (dung) { saiTenLoai = {chu: u.chu, dung}; khoi.push(Object.assign({vai: 'ten_loai'}, u)); coTenLoai = true; trangThai = 1; continue; }
      }
      // bản quét hay để rác dấu câu ở hai đầu dòng tên loại (": CÔNG ĐIỆN `"): bỏ tối đa 3 ký tự rác mỗi đầu khi so, chữ vẫn giữ nguyên (QĐ-51)
      const gs = g.replace(/^[\s:;.,`'"“”‘’~_*•–—-]{1,3}/, '').replace(/[\s;.,`'"“”‘’~_*•–—-]{1,3}$/, '').trim();
      if (!coTenLoai && !daCoThan && TEN_LOAI.some(t => g === t || g === t + ':' || gs === t || gs === t + ':')) { khoi.push(Object.assign({vai: 'ten_loai'}, u)); coTenLoai = true; trangThai = 1; continue; }
      if (trangThai === 1) {
        const laTy = !/^(Căn\s+cứ|Kính\s+gửi|Xét|Theo|Thực\s+hiện|Ngày\s+\d)/.test(g) && !/^[-–+]\s/.test(g) && !(HOA_HET(g) && g === g.toUpperCase()) && !/[:.]$/.test(g) && g.length <= 320 && (soTy === 0 || (soTy <= 3 && g.length <= 110 && !/\n[ \t]*\n/.test(src.slice(khoi[khoi.length - 1].den, u.tu))));   // dòng trống thì trích yếu đã hết (QĐ-51)
        if (laTy) { const tr = khoi[khoi.length - 1]; if (tr && tr.vai === 'trich_yeu') { tr.chu += ' ' + g; tr.den = u.den; } else khoi.push(Object.assign({vai: 'trich_yeu'}, u)); soTy++; continue; }   // trích yếu nhiều dòng: một khối
        trangThai = 2;
      }
      const mD = /^(.+?)\s+điện\s*:\s*$/.exec(g);
      if (mD && HOA_HET(mD[1]) && mD[1] === mD[1].toUpperCase()) { dien = {vai: 'dien', chu: g, tu: u.tu, den: u.den, muc: []}; khoi.push(dien); continue; }
      if (dien && dien.mo !== false && /^[-–]\s/.test(g)) { dien.muc.push(Object.assign({}, u)); dien.den = u.den; if (/\.$/.test(g)) dien.mo = false; continue; }
      if (dien) dien.mo = false;
      const mK = /^Kính\s+gửi\s*:?\s*(.*)$/.exec(g);
      if (mK) {
        kg = {vai: 'kinh_gui', chu: g, tu: u.tu, den: u.den, mot: mK[1] || '', muc: []}; khoi.push(kg);
        if (/^[-–]\s/.test(kg.mot) && u.so_dong === 1) {   // "Kính gửi: - A;" rồi "- B;": NĐ 30 PL I.II.9.d gửi nhiều nơi thì xuống dòng; mục đầu được đưa xuống, chữ giữ nguyên
          const t = u.den - kg.mot.length; kg.muc.push({chu: kg.mot, tu: t, den: u.den}); kg.chu = g.slice(0, g.length - kg.mot.length).trimEnd(); kg.den = t; kg.mot = ''; kg.dua_xuong = true;
        }
        continue;
      }
      if (kg && kg.mo !== false && /^[-–]\s/.test(g) && !kg.mot) { kg.muc.push(Object.assign({}, u)); kg.den = u.den; if (/\.$/.test(g)) kg.mo = false; continue; }
      if (kg) kg.mo = false;
      if (/^QUYẾT\s+(ĐỊNH|NGHỊ)\s*:\s*$/.test(g)) { khoi.push(Object.assign({vai: 'menh_lenh'}, u)); daCoThan = true; continue; }
      if (coTenLoai && !daCoThan && /^(QUYẾT ĐỊNH|NGHỊ QUYẾT|CHỈ THỊ|QUY ĐỊNH|QUY CHẾ)$/.test(saiTenLoai ? saiTenLoai.dung : ((khoi.find(b => b.vai === 'ten_loai') || {}).chu || tenMong).replace(/^[—–_\-]{3,}\s*/, '')) && /^(Căn\s+cứ|Xét|Theo\s+đề\s+nghị|Theo\s+báo\s+cáo)(?=\s|$)/.test(g)) { khoi.push(Object.assign({vai: 'can_cu'}, u)); continue; }
      if (HOA_HET(g) && g.length > 3 && g === g.toUpperCase())   /* không dùng [a-zà-ỹ]: dải à-ỹ chứa cả chữ hoa có dấu */ { khoi.push(Object.assign({vai: !daCoThan && coTenLoai ? 'chu_the' : 'muc'}, u)); continue; }
      const mDi = /^(Điều\s+\d+\.)(.*)$/.exec(g);
      if (mDi) { const tieuDe = mDi[2].trim().length > 0 && mDi[2].trim().length < 120 && !/[.;:]$/.test(mDi[2].trim()); khoi.push(Object.assign({vai: 'dieu', nhan: tieuDe ? g : mDi[1]}, u)); daCoThan = true; continue; }   // Điều có tiêu đề: đậm cả dòng
      if (/^[IVXLC]+\.\s+\S/.test(g) && g.length < 160 && !/[.;]$/.test(g)) { khoi.push(Object.assign({vai: 'muc_la_ma'}, u)); daCoThan = true; continue; }   // mục La Mã: đậm, canh trái, lùi đầu dòng
      khoi.push(Object.assign({vai: 'doan'}, u)); daCoThan = true;
    }
    if (dau && dau.tu > 0 && src.slice(0, dau.tu).trim()) khoi.unshift(...donVi(src, 0, dau.tu).map(u => Object.assign({vai: 'doan', rac_dau: true}, u)));   // chữ đứng trước Quốc hiệu (dấu ký số, rác quét): giữ chữ, gắn cờ để xoá
    for (const b of khoi) { delete b.mo; delete b.so_dong; }
    const cuoi = mN ? tachCuoi(src, iN, iPL) : null;
    const phuLuc = iPL < src.length ? donVi(src, iPL, src.length).map(u => u.hinh ? Object.assign({vai: 'hinh', chu: u.chu, tu: u.tu, den: u.den}, u.hinh) : u.bang ? {vai: 'bang', chu: u.chu, tu: u.tu, den: u.den, hang: u.bang.hang, so_dau: u.bang.so_dau}
                                                                               : Object.assign({vai: HOA_HET(u.chu) || /^Phụ\s+lục/.test(u.chu) ? 'pl_tieu' : 'doan'}, u)) : [];
    if (!dau) ghi.push('khong_nhan_ra_phan_dau');
    if (!mN) ghi.push('khong_co_noi_nhan');
    if (cuoi && !cuoi.ky.length) ghi.push('thieu_chuc_vu_nguoi_ky');
    if (dau && dau.dd && /\[[^\]]+\]/.test(dau.dd.chu)) ghi.push('dia_danh_la_cho_trong');
    if (cuoi && cuoi.ky.length > 4) ghi.push('khoi_ky_dai');
    return {dau, vv, khan, khoi, cuoi, phuLuc, ghi, saiTenLoai, dai: src.length};
  }

  // ---------- 5. Vẽ thành HTML (tờ A4). `dd` = danh sách dấu: {chuoi, lop, so?, tieu_de?}. Chữ luôn được thoát ký tự.
  const ESC = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  function danhDau(chu, dd) {
    chu = NFC(chu); if (!dd || !dd.length) return ESC(chu);
    // QĐ-59: dấu chỗ trống (o-trong) là lớp riêng, lồng được bên trong dấu cờ, để chỗ trống nằm trong câu có cờ vẫn gạch chân
    const trong = dd.filter(d => d.lop === 'o-trong'), khac = dd.filter(d => d.lop !== 'o-trong');
    const lop = (chu, ds, trongMark) => {
      const vung = [];   // [a, b, dấu]
      for (const d of ds) {
        if (!d.chuoi) continue; const c = NFC(d.chuoi); let i = chu.indexOf(c);
        while (i >= 0) { if (!vung.some(v => i < v[1] && i + c.length > v[0])) vung.push([i, i + c.length, d]); i = chu.indexOf(c, i + c.length); }
      }
      vung.sort((x, y) => x[0] - y[0]); let o = '', p = 0;
      for (const [a, b, d] of vung) { o += trongMark(chu.slice(p, a)) + `<mark class="${d.lop}"${d.so ? ` data-co="${d.so}"` : ''}${d.tieu_de ? ` title="${ESC(d.tieu_de)}"` : ''}>${trongMark(chu.slice(a, b))}</mark>`; p = b; }
      return o + trongMark(chu.slice(p));
    };
    const moTrong = s => trong.length ? lop(s, trong, ESC) : ESC(s);
    return lop(chu, khac, moTrong);
  }
  // bảng: đầu bảng là <thead> (in ra thì tự lặp lại ở đầu mỗi trang), ô gộp thành colspan/rowspan; mỗi ô sửa tại chỗ được
  function veBang(b, dd, sua) {
    const H = b.hang, n = soCot(b), dau = Math.min(b.so_dau || 0, H.length); let s = '<table class="bang">';
    for (let i = 0; i < H.length; i++) {
      if (i === 0) s += dau ? '<thead>' : '<tbody>'; else if (i === dau) s += '</thead><tbody>';
      s += '<tr>';
      for (let j = 0; j < n; j++) {
        const o = H[i][j], th = i < dau, the = th ? 'th' : 'td';
        if (!o) { s += `<${the}></${the}>`; continue; }
        if (o.chu === '<' || o.chu === '^') continue;
        let cs = 1; while (H[i][j + cs] && H[i][j + cs].chu === '<') cs++;
        let rs = 1; while (H[i + rs] && H[i + rs][j] && H[i + rs][j].chu === '^') rs++;
        const so = !th && /\d/.test(o.chu) && /^[\d.,%\s()+\-–/]+$/.test(o.chu);
        s += `<${the} data-tu="${o.tu}" data-den="${o.den}" aria-label="Bảng, hàng ${i + 1}, cột ${j + 1}"${cs > 1 ? ` colspan="${cs}"` : ''}${rs > 1 ? ` rowspan="${rs}"` : ''}${!th && j === 0 && o.chu.length <= 5 ? ' class="giua"' : so ? ' class="so"' : ''}${sua}>${danhDau(o.chu, dd)}</${the}>`;
      }
      s += '</tr>';
    }
    return s + (H.length ? '</tbody>' : '') + '</table>';
  }
  function veHinh(b, dd, sua, anh) {
    const a = anh && (anh.get ? anh.get(b.ma) : anh[b.ma]); const url = a && (a.url || a);
    const hinh = url && /^data:image\/(png|jpeg);base64,/.test(url) ? `<img src="${ESC(url)}" alt="${ESC(b.mo_ta)}">` : `<div class="thieu">Chưa có tệp ảnh trong phiên này · chèn lại hình "${ESC(b.mo_ta) || 'không chú thích'}"</div>`;
    return `<figure class="hinh">${hinh}<figcaption data-tu="${b.tu_mt}" data-den="${b.den_mt}" aria-label="Chú thích hình"${sua}>${danhDau(b.mo_ta, dd)}</figcaption></figure>`;
  }
  const plNgang = cay => cay.phuLuc.some(b => b.vai === 'bang' && soCot(b) >= 7);   // phụ lục có bảng từ 7 cột: trình bày khổ ngang (NĐ 30, Phụ lục I)

  function ve(cay, dd, o) {
    o = o || {}; const sua = o.sua ? ' contenteditable="plaintext-only" spellcheck="false"' : '';
    const O = (x, lop, nhan, them) => x ? `<div class="${lop}" data-tu="${x.tu}" data-den="${x.den}" aria-label="${nhan}"${sua}${them || ''}>${danhDau(x.chu, dd)}</div>` : '';
    let h = '';
    const d = cay.dau;
    if (d) {
      const o1 = (x, i) => `<div class="cq${x.dam ? ' dam' : ''}" data-tu="${x.tu}" data-den="${x.den}" aria-label="Tên cơ quan, dòng ${i + 1}"${sua}>${danhDau(x.chu, dd)}</div>`;
      const k0 = d.cq.findIndex(x => x.dam);   // đường kẻ dưới tên cơ quan BAN HÀNH (dòng đậm), không theo dòng chủ quản
      const cq = d.cq.slice(0, Math.max(k0, 0)).map(o1).join('') + `<div class="cq-bh">${d.cq.slice(Math.max(k0, 0)).map((x, i) => o1(x, i + Math.max(k0, 0))).join('')}</div>`;
      h += `<div class="vb-dau"><div class="o-cq"><div class="khoi-cq">${cq}</div></div><div class="o-qh">${O(d.qh, 'qh', 'Quốc hiệu')}<div class="khoi-tn">${O(d.tn, 'tn', 'Tiêu ngữ')}</div></div>`
        + `<div class="o-so">${O(d.so, 'so', 'Số, ký hiệu')}${cay.vv ? O(cay.vv, 'vv', 'Trích yếu công văn') : ''}${cay.khan ? O(cay.khan, 'khan', 'Độ khẩn') : ''}</div><div class="o-dd">${O(d.dd, 'dd' + (/\[[^\]]+\]/.test(d.dd ? d.dd.chu : '') ? ' trong' : ''), 'Địa danh, ngày tháng')}</div></div>`;
    } else if (cay.vv) h += O(cay.vv, 'vv le', 'Trích yếu công văn');
    let tyMo = false;
    for (let i = 0; i < cay.khoi.length; i++) {
      const b = cay.khoi[i];
      if (b.vai === 'trich_yeu' && !tyMo) { h += '<div class="khoi-ty">'; tyMo = true; }
      if (tyMo && b.vai !== 'trich_yeu') { h += '</div>'; tyMo = false; }
      if (b.vai === 'ten_loai') h += O(b, 'ten-loai', 'Tên loại văn bản');
      else if (b.vai === 'trich_yeu') h += O(b, 'ty', 'Trích yếu');
      else if (b.vai === 'chu_the') h += O(b, 'chu-the', 'Chủ thể ban hành');
      else if (b.vai === 'menh_lenh') h += O(b, 'menh-lenh', 'Mệnh lệnh ban hành');
      else if (b.vai === 'can_cu') h += O(b, 'p can-cu', 'Căn cứ');
      else if (b.vai === 'muc') h += O(b, 'muc', 'Tiêu đề mục');
      else if (b.vai === 'muc_la_ma') h += O(b, 'p muc-lm', 'Mục');
      else if (b.vai === 'dieu') {
        const k = b.chu.indexOf(b.nhan); h += `<div class="p dieu" data-tu="${b.tu}" data-den="${b.den}" aria-label="Điều"${sua}><b>${danhDau(b.chu.slice(0, k + b.nhan.length), dd)}</b>${danhDau(b.chu.slice(k + b.nhan.length), dd)}</div>`;
      } else if (b.vai === 'kinh_gui') {
        if (b.mot || !b.muc.length) h += `<div class="kg mot">${O(b, 'kg-dong', 'Kính gửi')}</div>`;
        else h += `<div class="kg"><div class="kg-khoi"><div class="kg-nhan">Kính gửi:</div><div class="kg-ds">${b.muc.map((x, j) => O(x, 'kg-muc', 'Nơi gửi ' + (j + 1))).join('')}</div></div></div>`;   // NĐ 30: nhãn một dòng; các gạch thẳng hàng ngay sau dấu hai chấm; cả khối canh giữa vùng chữ
      } else if (b.vai === 'bang') h += veBang(b, dd, sua);
      else if (b.vai === 'hinh') h += veHinh(b, dd, sua, o.anh);
      else if (b.vai === 'dien') h += `<div class="dien">${O({chu: b.chu, tu: b.tu, den: b.muc.length ? b.muc[0].tu - 1 : b.den}, 'dien-dong', 'Dòng điện')}${b.muc.length ? `<div class="kg-ds dien-ds">${b.muc.map((x, j) => O(x, 'kg-muc', 'Nơi nhận điện ' + (j + 1))).join('')}</div>` : ''}</div>`;
      else h += O(b, 'p', 'Đoạn');
    }
    if (tyMo) h += '</div>';
    if (cay.cuoi) {
      const c = cay.cuoi;
      h += `<div class="vb-cuoi"><div class="o-nn">${c.nn.map((x, j) => O(x, x.vai === 'nn_tieu' ? 'nn-tieu' : x.vai === 'nn_o12' ? 'nn o12' : 'nn', x.vai === 'nn_tieu' ? 'Nơi nhận' : 'Nơi nhận ' + j)).join('')}</div>`
        + `<div class="o-ky">${c.ky.map((x, j) => O(x, 'ky', 'Quyền hạn, chức vụ người ký ' + (j + 1))).join('')}<div class="khoang-ky" aria-hidden="true"></div>${c.hoTen ? O(c.hoTen, 'ho-ten' + (/^\[/.test(c.hoTen.chu) ? ' trong' : ''), 'Họ tên người ký') : (o && o.nguyen_van ? '' : '<div class="ho-ten trong" aria-label="Họ tên người ký (trống)">[Họ và tên]</div>')}</div></div>`;   // nguyen_van: tờ xem trước văn bản dán, không chèn chữ không có trong nguồn (QĐ-51)
    }
    if (cay.phuLuc.length) {
      const pl = cay.phuLuc.map(b => b.vai === 'hinh' ? veHinh(b, dd, sua, o.anh) : b.vai === 'bang' ? veBang(b, dd, sua) : O(b, b.vai === 'pl_tieu' ? 'pl-tieu' : 'p', 'Phụ lục')).join('');
      h += plNgang(cay) ? `<div class="phu-luc ngang">${pl}</div>` : `<div class="ngat-pl"></div>` + pl;   // khổ ngang: trang in tự sang trang mới theo tên trang
    }
    return h;
  }

  // ---------- 6. Khối gửi máy chủ dựng .docx (cùng vai trò với màn hình)
  const oHinh = b => ({vai: 'hinh', ma: b.ma, mo_ta: NFC(b.mo_ta), chu: NFC(`![${b.mo_ta}](${b.ma})`)});   // chu: đúng dòng nguồn, để đối chiếu không mất chữ
  const oBang = (b, ngang) => ({vai: 'bang', so_dau: b.so_dau || 0, ngang: !!ngang, hang: b.hang.map(h => h.map(o => NFC(o.chu)))});
  function khoiDocx(cay) {
    const X = []; const d = cay.dau;
    if (d) X.push({vai: 'dau', cq: d.cq.map(x => ({chu: NFC(x.chu), dam: x.dam})), so: NFC(d.so.chu), qh: d.qh ? NFC(d.qh.chu) : '', tn: d.tn ? NFC(d.tn.chu) : '', dd: d.dd ? NFC(d.dd.chu) : '', vv: cay.vv ? NFC(cay.vv.chu) : '', khan: cay.khan ? NFC(cay.khan.chu) : ''});
    else if (cay.vv) X.push({vai: 'doan_trai', chu: NFC(cay.vv.chu)});
    for (const b of cay.khoi) {
      if (b.vai === 'kinh_gui') X.push({vai: 'kinh_gui', chu: NFC(b.chu), mot: NFC(b.mot), muc: b.muc.map(x => NFC(x.chu))});
      else if (b.vai === 'dien') X.push({vai: 'dien', chu: NFC(b.chu), muc: b.muc.map(x => NFC(x.chu))});
      else if (b.vai === 'dieu') X.push({vai: 'dieu', nhan: NFC(b.nhan), chu: NFC(b.chu)});
      else if (b.vai === 'bang') X.push(oBang(b, false));
      else if (b.vai === 'hinh') X.push(oHinh(b));
      else X.push({vai: b.vai, chu: NFC(b.chu)});
    }
    if (cay.cuoi) X.push({vai: 'cuoi', nn: cay.cuoi.nn.map(x => ({vai: x.vai, chu: NFC(x.chu)})), ky: cay.cuoi.ky.map(x => NFC(x.chu)), ho_ten: cay.cuoi.hoTen ? NFC(cay.cuoi.hoTen.chu) : ''});
    const ngang = plNgang(cay);
    for (const b of cay.phuLuc) X.push(b.vai === 'hinh' ? oHinh(b) : b.vai === 'bang' ? oBang(b, ngang) : {vai: b.vai, chu: NFC(b.chu)});
    return X;
  }

  // ---------- 7. Chữ trong cây (để kiểm không mất chữ)
  function chuTrongCay(cay) {
    const t = [];
    if (cay.dau) { const d = cay.dau; d.cq.forEach(x => t.push(x.chu)); for (const k of ['qh', 'tn', 'so', 'dd']) if (d[k]) t.push(d[k].chu); }
    if (cay.vv) t.push(cay.vv.chu); if (cay.khan) t.push(cay.khan.chu);
    for (const b of cay.khoi) { if (b.vai === 'kinh_gui' && b.muc.length && !b.mot) { t.push(b.chu); b.muc.forEach(x => t.push(x.chu)); } else if (b.vai === 'dien') { t.push(b.chu); b.muc.forEach(x => t.push(x.chu)); } else t.push(b.chu); }   // bảng: chu là chữ các ô
    if (cay.cuoi) { cay.cuoi.nn.forEach(x => t.push(x.chu)); cay.cuoi.ky.forEach(x => t.push(x.chu)); if (cay.cuoi.hoTen) t.push(cay.cuoi.hoTen.chu); }
    cay.phuLuc.forEach(b => t.push(b.chu));
    return t.join(' ');
  }

  // ---------- 8. Chữ dán từ Word, Excel, trang web (QĐ-56). Bảng số liệu → bảng kẻ (giữ ô gộp, đầu bảng là các hàng đầu toàn chữ đậm);
  // bảng ẩn viền dùng để dàn phần đầu, phần cuối (có Quốc hiệu, "Nơi nhận", "KT./TM.") → các dòng chữ hai cột cách nhau bằng dấu cách như chữ bóc từ PDF.
  // Trả null khi không có bảng số liệu nào: trang để trình duyệt dán chữ thường như cũ.
  const KHOI_HTML = 'P,DIV,TABLE,H1,H2,H3,H4,H5,H6,LI,UL,OL,SECTION,ARTICLE,BLOCKQUOTE,PRE,TR';
  const gonH = s => (s || '').replace(/[\s\u00a0]+/g, ' ').trim();
  function chuNut(el) {   // chữ của một khối, <br> là xuống dòng
    let t = ''; const di = n => { for (const c of n.childNodes) { if (c.nodeType === 3) t += c.nodeValue; else if (c.nodeType === 1) { if (c.tagName === 'BR') t += '\n'; else di(c); } } }; di(el);
    return t.split('\n').map(gonH);
  }
  function chuTuHtml(html) {
    if (typeof DOMParser === 'undefined' || !/<table/i.test(html || '')) return null;
    const doc = new DOMParser().parseFromString(html, 'text/html'); const L = []; let coBang = false;
    const dam = el => {   // mọi chữ trong ô đều đậm
      if (el.tagName === 'TH' || el.closest('thead')) return true;
      const tw = doc.createTreeWalker(el, 4); let n;
      while ((n = tw.nextNode())) {
        if (!n.nodeValue.trim()) continue; let p = n.parentElement, d = false;
        while (p && p !== el.parentElement) { if (/^(B|STRONG|TH)$/.test(p.tagName) || /font-weight\s*:\s*(bold|[6-9]00)/i.test(p.getAttribute('style') || '')) { d = true; break; } p = p.parentElement; }
        if (!d) return false;
      }
      return true;
    };
    const doanO = c => { const k = c.querySelectorAll('p,div,h1,h2,h3,h4,h5,h6,li'); const x = k.length ? [...k].filter(e => !e.querySelector('p,div,li')).flatMap(chuNut) : chuNut(c); return x; };
    const bang = tb => {
      const R = [...tb.rows].filter(r => r.closest('table') === tb), txt = gonH(tb.textContent);
      if (RE_QH.test(txt) || RE_TN.test(txt) || /N[ơo]i\s+nh[ậa]n\s*:/.test(txt) || (/(^|\s)(KT|TM|TL|TUQ)\.\s/.test(txt) && R.length <= 3)) {   // bảng dàn trang: chữ hai cột
        for (const r of R) {
          const C = [...r.cells].map(doanO); const m = Math.max(0, ...C.map(x => x.length));
          for (let k = 0; k < m; k++) { let d = ''; C.forEach((x, j) => { const v = x[k] || ''; if (!v) return; d = j === 0 ? v : d + ' '.repeat(d ? 6 : 40) + v; }); L.push(d); }
        }
        return;
      }
      coBang = true; const Gr = [];
      R.forEach((r, i) => { Gr[i] = Gr[i] || []; let j = 0;
        for (const c of r.cells) {
          while (Gr[i][j] !== undefined) j++;
          const cs = Math.max(1, Math.min(c.colSpan || 1, 50)), rs = Math.max(1, Math.min(c.rowSpan || 1, 500));
          for (let a = 0; a < rs; a++) for (let b = 0; b < cs; b++) { Gr[i + a] = Gr[i + a] || []; Gr[i + a][j + b] = a === 0 && b === 0 ? {chu: gonH(c.textContent).replace(/\|/g, '/'), dam: dam(c)} : {chu: b > 0 ? '<' : '^'}; }
          j += cs;
        } });
      const n = Gr.length, m = Math.max(0, ...Gr.map(h => h.length)); if (!n || !m) return;
      for (const h of Gr) for (let j = 0; j < m; j++) if (!h[j]) h[j] = {chu: ''};
      const laDau = i => Gr[i].some(o => o.dam !== undefined && o.chu) && Gr[i].every(o => o.dam === undefined || !o.chu || o.dam);
      let sd = 0; while (sd < n - 1 && laDau(sd)) sd++;
      L.push(''); Gr.forEach((h, i) => { if (sd && i === sd) L.push('| ' + h.map(() => '---').join(' | ') + ' |'); L.push('| ' + h.map(o => o.chu || ' ').join(' | ') + ' |'); }); L.push('');
    };
    const di = node => {
      for (const c of node.childNodes) {
        if (c.nodeType === 3) { const t = gonH(c.nodeValue); if (t) L.push(t); continue; }
        if (c.nodeType !== 1 || /^(SCRIPT|STYLE|HEAD|META|TITLE|LINK)$/.test(c.tagName)) continue;
        if (c.tagName === 'TABLE') { bang(c); continue; }
        if (c.tagName === 'BR') { L.push(''); continue; }
        if (!c.querySelector(KHOI_HTML)) { const x = chuNut(c); if (x.some(Boolean) || /^(P|DIV|LI|H\d)$/.test(c.tagName)) L.push(...x); continue; }
        di(c);
      }
    };
    di(doc.body);
    return coBang ? L.join('\n').replace(/\n{3,}/g, '\n\n').replace(/^\n+|\n+$/g, '') + '\n' : null;
  }
  function chuTuTab(text) {   // vùng ô chép từ bảng tính (chữ cách bằng Tab): bảng kẻ không có đầu bảng
    const D = (text || '').replace(/\r\n?/g, '\n').replace(/\n+$/, '').split('\n'); if (D.length < 2) return null;
    const C = D.map(d => d.split('\t')); const n = C[0].length;
    if (n < 2 || !C.every(c => c.length === n)) return null;
    return C.map(c => '| ' + c.map(x => gonH(x).replace(/\|/g, '/') || ' ').join(' | ') + ' |').join('\n') + '\n';
  }

  const VB = {dung, ve, khoiDocx, chuTrongCay, danhDau, NFC, ESC, tachDau, chuTuHtml, chuTuTab, RE_HINH};
  if (typeof module !== 'undefined' && module.exports) module.exports = VB; else goc.VB = VB;
})(typeof window !== 'undefined' ? window : globalThis);
