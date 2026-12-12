// doi_chieu.js — đối chiếu cây khối VB.dung (vb.js) với nhãn suy (QĐ-40, docs/bo_nhan/luoc_do.md). Nhãn: AI kiểm.
//
// Dùng:
//   node doi_chieu.js --nhan <thư_mục suy_ban_hanh_v0.2> [--nhan2 <thư_mục doc_lap_v1>] --dau-vao <thư_mục> \
//        --kieu layout|nhap_m12|nhap_khong_trong [--vb <vb.js>] [--anh-xa <anh_xa.json>] [--ra <tệp.json>] [--tap <nhãn tập>]
//        [--sap <tệp.tsv: loai\tdocid\tlý do>]   (văn bản công cụ sập, không thay: tính 0%)
//   Mỗi văn bản: <nhan>/<docid>.nhan.json và <dau-vao>/<docid>.<kieu>.txt.
//
// Cách tính:
// 1. Căn khối theo vị trí chữ: chuỗi đầu vào bỏ khoảng trắng (NFC). Mỗi mảnh dòng của khối nhãn (trường `dong`, hoặc cả
//    khối/từng từ nếu bộ nhãn không có `dong`) được đặt vào vị trí xuất hiện chưa dùng gần con trỏ nhất. Mỗi ký tự đầu vào
//    thuộc tối đa một khối nhãn. Không phụ thuộc cách dựng chuỗi (pdftotext thật hay bản nháp).
// 2. Ánh xạ vai vb.js -> vai bộ nhãn qua anh_xa.json (đảo bảng luoc_do.md). Vai vb.js không có trong bảng -> '(khong_anh_xa)'.
// 3. Mỗi khối nhãn g: khối vb.js b* phủ nhiều ký tự của g nhất. Vai đúng ⇔ ánh_xạ(b*.vai) = g.vai.
//    Ranh giới đúng ⇔ b* thiếu ≤ 2 ký tự của g và chứa ≤ 2 ký tự của các khối nhãn được chấm khác.
// 4. Mẫu số (cổng QĐ-40): khối của bộ 1 có do_tin = chac, vai ≠ khac, phan = chinh, VÀ bộ 2 có khối phủ nhiều nhất cùng vai,
//    cũng chac, cùng ranh giới (≤ 2 ký tự lệch). khong_ro (ở bất kỳ bộ nào) và bất đồng (vai hoặc ranh giới khác) báo riêng.
//    Khối phan = phu_luc: loại khỏi mẫu số, báo riêng số khối.
// 5. Cờ của vb.js = phần tử cay.ghi và cay.saiTenLoai (mức văn bản). "Sai vai không cờ" = khối mẫu số sai vai trong văn bản
//    mà VB.dung không có cờ nào.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const NGUONG = {vai_micro: 0.98, vai_vb: 0.93, vai_loai: 0.96, ranh_micro: 0.95, khong_ro_loai: 0.10, bat_dong_loai: 0.10, dong_thuan: 0.97};
const DUNG_SAI = 2;
const LOAI_VB = {cong_van: 'Công văn', thong_bao: 'Thông báo', quyet_dinh: 'Quyết định', cong_dien: 'Công điện'};
const sha = p => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const NFC = s => (s || '').normalize('NFC');

function napAnhXa(p) {
  const A = JSON.parse(fs.readFileSync(p, 'utf8')).anh_xa; const nguoc = {};
  for (const [vai, ds] of Object.entries(A)) for (const v of ds) nguoc[v] = vai;
  return nguoc;
}

// cây VB.dung -> danh sách {vai, tu, den} rời nhau (tên vai vb.js đã làm phẳng)
function phangCay(cay) {
  const L = []; const d = cay.dau;
  if (d) { d.cq.forEach(x => L.push({vai: 'dau.cq', tu: x.tu, den: x.den})); for (const k of ['qh', 'tn', 'so', 'dd']) if (d[k]) L.push({vai: 'dau.' + k, tu: d[k].tu, den: d[k].den}); }
  if (cay.vv) L.push({vai: 'vv', tu: cay.vv.tu, den: cay.vv.den});
  if (cay.khan) L.push({vai: 'khan', tu: cay.khan.tu, den: cay.khan.den});
  for (const b of cay.khoi) {
    if ((b.vai === 'kinh_gui' || b.vai === 'dien') && b.muc && b.muc.length) {
      L.push({vai: b.vai, tu: b.tu, den: b.muc[0].tu}); b.muc.forEach(x => L.push({vai: b.vai + '.muc', tu: x.tu, den: x.den}));
    } else L.push({vai: b.vai, tu: b.tu, den: b.den});
  }
  if (cay.cuoi) { cay.cuoi.nn.forEach(x => L.push({vai: x.vai, tu: x.tu, den: x.den})); cay.cuoi.ky.forEach(x => L.push({vai: 'ky', tu: x.tu, den: x.den})); if (cay.cuoi.hoTen) L.push({vai: 'hoTen', tu: cay.cuoi.hoTen.tu, den: cay.cuoi.hoTen.den}); }
  cay.phuLuc.forEach(b => L.push({vai: b.vai, tu: b.tu, den: b.den}));
  return L;
}

// ---------------------------------------------------------------- căn khối nhãn vào chuỗi đầu vào
function khongTrang(src) {
  const s = []; const pos = [];
  for (let i = 0; i < src.length; i++) if (!/\s/.test(src[i])) { s.push(src[i]); pos.push(i); }
  return {s: s.join(''), pos};
}
function canNhan(src, nhan) {
  const S = khongTrang(src); const n = S.s.length;
  const chu = new Int32Array(n).fill(-1);   // chỉ số khối nhãn sở hữu mỗi ký tự không trắng
  const manh = [];
  nhan.khoi.forEach((k, i) => {
    if (Array.isArray(k.dong) && k.dong.length) k.dong.forEach(d => manh.push({k: i, khoa: [d.hang, d.bbox ? d.bbox[0] : 0], chu: NFC(d.chu)}));
    else manh.push({k: i, khoa: [k.trang || 0, k.bbox ? k.bbox[1] : 0, k.bbox ? k.bbox[0] : 0], chu: NFC(k.chu)});
  });
  if (!nhan.khoi.every(k => Array.isArray(k.dong) && k.dong.length)) manh.sort((a, b) => a.khoa[0] - b.khoa[0] || (a.khoa[1] - b.khoa[1]) || ((a.khoa[2] || 0) - (b.khoa[2] || 0)));
  else manh.sort((a, b) => a.khoa[0] - b.khoa[0] || a.khoa[1] - b.khoa[1]);
  let con = 0;
  const trong = (j, len) => { for (let q = j; q < j + len; q++) if (chu[q] !== -1) return false; return true; };
  function tim(t, xaToiDa) {
    if (!t) return -1;
    let best = -1, kc = Infinity;
    let j = S.s.indexOf(t, Math.max(0, con - 1500));
    while (j >= 0 && j <= con + 4000) {
      if (trong(j, t.length)) { const d = j >= con ? j - con : (con - j) * 1.5; if (d < kc) { kc = d; best = j; } if (j >= con) break; }
      j = S.s.indexOf(t, j + 1);
    }
    if (best >= 0 && kc <= xaToiDa) return best;
    return -1;
  }
  // Hai lượt: mảnh dài (≥ 12 ký tự, ít nhập nhằng) đặt trước; mảnh ngắn đặt sau, con trỏ = cuối mảnh liền trước đã đặt.
  // Tránh mảnh ngắn (vd "[Họ và tên]") chiếm nhầm chỗ nằm trong một mảnh dài khác.
  let khongDat = 0; const het = new Array(manh.length).fill(-1);
  for (const luot of [1, 2]) {
    manh.forEach((m, idx) => {
      const t = m.chu.replace(/\s+/g, '');
      if ((luot === 1) !== (t.length >= 12) || het[idx] >= 0) return;
      if (luot === 2) { let k = idx - 1; while (k >= 0 && het[k] < 0) k--; con = k >= 0 ? het[k] : 0; }
      const j = tim(t, t.length >= 3 ? 4000 : 300);
      if (j >= 0) { for (let q = j; q < j + t.length; q++) chu[q] = m.k; con = j + t.length; het[idx] = con; return; }
      if (luot === 1) return;   // mảnh dài không khớp nguyên: để lượt 2 đặt từng từ
    });
    if (luot === 2) manh.forEach((m, idx) => {
      if (het[idx] >= 0) return;
      let k = idx - 1; while (k >= 0 && het[k] < 0) k--; con = k >= 0 ? het[k] : 0;
      for (const w of m.chu.split(/\s+/).filter(Boolean)) {   // từng từ
        const jw = tim(w, w.length >= 3 ? 600 : 120);
        if (jw >= 0) { for (let q = jw; q < jw + w.length; q++) chu[q] = m.k; con = jw + w.length; het[idx] = con; }
        else khongDat += w.length;
      }
    });
  }
  return {S, chu, khongDat};
}

// ---------------------------------------------------------------- chấm một văn bản
// L: danh sách khối vb.js đã làm phẳng; nguoc: ánh xạ vai vb.js -> vai bộ nhãn
function chamMot(src, nhan, L, nguoc, can, nhan2, can2) {
  can = can || canNhan(src, nhan);
  const {S, chu} = can; const n = S.s.length;
  const K = nhan.khoi;
  const duocCham = i => K[i].vai !== 'khac' && (K[i].phan || 'chinh') !== 'phu_luc';
  const soKyTu = new Int32Array(K.length); for (let q = 0; q < n; q++) if (chu[q] >= 0) soKyTu[chu[q]]++;
  // ký tự (theo chỉ số không trắng) nằm trong từng khối vb
  const p2i = new Map(); S.pos.forEach((p, i) => p2i.set(p, i));
  const phu = L.map(b => { const m = new Map(); for (let p = b.tu; p < b.den; p++) { const i = p2i.get(p); if (i !== undefined && chu[i] >= 0) m.set(chu[i], (m.get(chu[i]) || 0) + 1); } return m; });
  // bộ 2: khối phủ nhiều nhất
  let doi2 = null;
  if (nhan2) {
    can2 = can2 || canNhan(src, nhan2);
    const c2 = can2.chu; const giao = K.map(() => new Map()); const so2 = new Int32Array(nhan2.khoi.length);
    for (let q = 0; q < n; q++) { if (c2[q] >= 0) so2[c2[q]]++; if (chu[q] >= 0 && c2[q] >= 0) giao[chu[q]].set(c2[q], (giao[chu[q]].get(c2[q]) || 0) + 1); }
    doi2 = K.map((g, i) => {
      let h = -1, o = 0; for (const [k2, v] of giao[i]) if (v > o) { o = v; h = k2; }
      if (h < 0) return {vai: '(khong_co)', do_tin: nhan2.thieu ? 'thieu_tep' : 'khong_ro', cung_ranh: false};
      return {vai: nhan2.khoi[h].vai, do_tin: nhan2.khoi[h].do_tin, cung_ranh: soKyTu[i] - o <= DUNG_SAI && so2[h] - o <= DUNG_SAI};
    });
  }
  const kq = [];
  K.forEach((g, i) => {
    const r = {i, vai: g.vai, do_tin: g.do_tin, phan: g.phan || 'chinh', n: soKyTu[i], chu: (g.chu || '').slice(0, 80)};
    if (!duocCham(i)) { r.cham = false; kq.push(r); return; }
    r.cham = true;
    let best = -1, o = 0; phu.forEach((m, j) => { const v = m.get(i) || 0; if (v > o) { o = v; best = j; } });
    r.vai_vb = best >= 0 ? (nguoc[L[best].vai] || '(khong_anh_xa:' + L[best].vai + ')') : '(khong_khoi)';
    r.vai_vb_goc = best >= 0 ? L[best].vai : null;
    r.dung_vai = r.n > 0 && r.vai_vb === g.vai;
    let thua = 0; if (best >= 0) for (const [k, v] of phu[best]) if (k !== i && duocCham(k)) thua += v;
    r.thieu = r.n - o; r.thua = thua;
    r.dung_ranh = r.n > 0 && best >= 0 && r.thieu <= DUNG_SAI && thua <= DUNG_SAI;
    r.khong_can = r.n === 0;
    if (doi2) { r.nhan2 = doi2[i]; }
    r.thieu_nhan2 = !!(doi2 && doi2[i].do_tin === 'thieu_tep');   // bộ 2 không có tệp cho văn bản này: báo riêng, không vào mẫu số
    const kr = !r.thieu_nhan2 && (g.do_tin === 'khong_ro' || (doi2 && doi2[i].do_tin === 'khong_ro'));
    const bd = !kr && !r.thieu_nhan2 && doi2 && (doi2[i].vai !== g.vai || !doi2[i].cung_ranh);
    r.khong_ro = !!kr; r.bat_dong = !!bd;
    r.mau_so = !r.thieu_nhan2 && g.do_tin === 'chac' && !kr && !bd && (!doi2 || doi2[i].do_tin === 'chac');
    kq.push(r);
  });
  return {kq, khong_dat: can.khongDat};
}

// đồng thuận hai bộ (răng 3): theo hai chiều, trên khối chac được chấm (vai ≠ khac, phan = chinh)
function dongThuan(src, n1, n2) {
  const a = canNhan(src, n1), b = canNhan(src, n2); const n = a.S.s.length;
  function chieu(X, cx, Y, cy) {
    const giao = X.khoi.map(() => new Map());
    for (let q = 0; q < n; q++) if (cx.chu[q] >= 0 && cy.chu[q] >= 0) giao[cx.chu[q]].set(cy.chu[q], (giao[cx.chu[q]].get(cy.chu[q]) || 0) + 1);
    let tong = 0, cung = 0; const lech = [];
    X.khoi.forEach((g, i) => {
      if (g.do_tin !== 'chac' || g.vai === 'khac' || (g.phan || 'chinh') === 'phu_luc') return;
      tong++; let h = -1, o = 0; for (const [k, v] of giao[i]) if (v > o) { o = v; h = k; }
      const v2 = h >= 0 ? Y.khoi[h].vai : '(khong_co)';
      if (v2 === g.vai) cung++; else lech.push({vai: g.vai, vai_kia: v2, chu: (g.chu || '').slice(0, 70)});
    });
    return {tong, cung, lech};
  }
  return {mot_sang_hai: chieu(n1, a, n2, b), hai_sang_mot: chieu(n2, b, n1, a)};
}

const tyLe = (a, b) => b ? +(a / b).toFixed(4) : null;

function chay(o) {
  const VB = require(path.resolve(o.vb));
  const nguoc = napAnhXa(o.anhXa);
  const tep = fs.readdirSync(o.nhan).filter(f => f.endsWith('.nhan.json')).sort();
  const T = {tap: o.tap || null, kieu: o.kieu, nguon_nhan: null, nhan_kiem: 'AI kiểm',
    phien_ban: {vb_js: sha(o.vb), doi_chieu_js: sha(__filename), anh_xa: sha(o.anhXa), suy_nhan: new Set(), pdfplumber: new Set(), nhan2: new Set(), node: process.version},
    nguong: NGUONG, van_ban: [], theo_loai: {}, lech: []};
  for (const f of tep) {
    const nhan = JSON.parse(fs.readFileSync(path.join(o.nhan, f), 'utf8'));
    const docid = nhan.docid; const fsrc = path.join(o.dauVao, `${docid}.${o.kieu}.txt`);
    if (!fs.existsSync(fsrc)) continue;
    let nhan2 = null;
    if (o.nhan2) { const f2 = path.join(o.nhan2, f); if (fs.existsSync(f2)) nhan2 = JSON.parse(fs.readFileSync(f2, 'utf8')); else nhan2 = {khoi: [], thieu: true}; }
    T.nguon_nhan = nhan.nguon_nhan; T.phien_ban.suy_nhan.add(nhan.sha256_cong_cu); T.phien_ban.pdfplumber.add(nhan.pdfplumber);
    if (nhan2 && nhan2.sha256_cong_cu) T.phien_ban.nhan2.add(nhan2.sha256_cong_cu);
    const src = fs.readFileSync(fsrc, 'utf8');
    const cay = VB.dung(src, LOAI_VB[nhan.loai] || '');
    const co = (cay.ghi || []).slice(); if (cay.saiTenLoai) co.push('saiTenLoai:' + cay.saiTenLoai.chu);
    const {kq, khong_dat} = chamMot(src, nhan, phangCay(cay), nguoc, null, nhan2);
    const ch = kq.filter(r => r.cham), ms = ch.filter(r => r.mau_so);
    const v = {docid, loai: nhan.loai, khoi_cham: ch.length, khoi_phu_luc: kq.filter(r => r.phan === 'phu_luc').length,
      khong_ro: ch.filter(r => r.khong_ro).length, bat_dong: ch.filter(r => r.bat_dong).length, thieu_nhan2: ch.filter(r => r.thieu_nhan2).length,
      bat_dong_vai: ch.filter(r => r.bat_dong && r.nhan2 && r.nhan2.vai !== r.vai).length, vua: ch.filter(r => !r.khong_ro && !r.bat_dong && !r.mau_so && !r.thieu_nhan2).length,
      mau_so: ms.length, dung_vai: ms.filter(r => r.dung_vai).length, dung_ranh: ms.filter(r => r.dung_ranh).length,
      sai_vai_khong_co: co.length ? 0 : ms.filter(r => !r.dung_vai).length, khong_can: ch.filter(r => r.khong_can).length,
      ky_tu_khong_dat: khong_dat, co_vbjs: co, sha256_src: crypto.createHash('sha256').update(src).digest('hex')};
    v.ty_le_vai = tyLe(v.dung_vai, v.mau_so); v.ty_le_ranh = tyLe(v.dung_ranh, v.mau_so);
    T.van_ban.push(v);
    for (const r of ms) if (!r.dung_vai || !r.dung_ranh) T.lech.push({docid, vai: r.vai, vai_vb: r.vai_vb, dung_vai: r.dung_vai, dung_ranh: r.dung_ranh, thieu: r.thieu, thua: r.thua, chu: r.chu});
    const l = T.theo_loai[nhan.loai] = T.theo_loai[nhan.loai] || {van_ban: 0, khoi_cham: 0, khong_ro: 0, bat_dong: 0, bat_dong_vai: 0, thieu_nhan2: 0, mau_so: 0, dung_vai: 0, dung_ranh: 0, khoi_phu_luc: 0};
    l.van_ban++; for (const k of ['khoi_cham', 'khong_ro', 'bat_dong', 'bat_dong_vai', 'thieu_nhan2', 'mau_so', 'dung_vai', 'dung_ranh', 'khoi_phu_luc']) l[k] += v[k];
  }
  // văn bản công cụ sập (không có dự phòng thay, vd công điện vòng 2): ghi 0% vai, 0% ranh giới, cổng không thể ĐẠT
  if (o.sap && fs.existsSync(o.sap)) for (const dong of fs.readFileSync(o.sap, 'utf8').split('\n').filter(Boolean)) {
    const [loai, docid, ly_do] = dong.split('\t');
    T.van_ban.push({docid, loai, sap: true, ly_do_sap: ly_do || 'công cụ lỗi', khoi_cham: 0, khoi_phu_luc: 0, khong_ro: 0, bat_dong: 0, thieu_nhan2: 0, bat_dong_vai: 0, vua: 0,
      mau_so: 0, dung_vai: 0, dung_ranh: 0, sai_vai_khong_co: 0, khong_can: 0, ky_tu_khong_dat: 0, co_vbjs: [], ty_le_vai: 0, ty_le_ranh: 0});
    const l = T.theo_loai[loai] = T.theo_loai[loai] || {van_ban: 0, khoi_cham: 0, khong_ro: 0, bat_dong: 0, bat_dong_vai: 0, thieu_nhan2: 0, mau_so: 0, dung_vai: 0, dung_ranh: 0, khoi_phu_luc: 0};
    l.van_ban++; l.van_ban_sap = (l.van_ban_sap || 0) + 1;
  }
  for (const k of ['suy_nhan', 'pdfplumber', 'nhan2']) T.phien_ban[k] = [...T.phien_ban[k]];
  const S = k => T.van_ban.reduce((a, v) => a + v[k], 0);
  T.tong = {van_ban: T.van_ban.length, khoi_cham: S('khoi_cham'), khoi_phu_luc: S('khoi_phu_luc'), khong_ro: S('khong_ro'), bat_dong: S('bat_dong'), mau_so: S('mau_so'),
    dung_vai: S('dung_vai'), dung_ranh: S('dung_ranh'), sai_vai_khong_co: S('sai_vai_khong_co'), khong_can: S('khong_can'), thieu_nhan2: S('thieu_nhan2'), bat_dong_vai: S('bat_dong_vai')};
  T.tong.ty_le_vai = tyLe(T.tong.dung_vai, T.tong.mau_so); T.tong.ty_le_ranh = tyLe(T.tong.dung_ranh, T.tong.mau_so);
  for (const l of Object.values(T.theo_loai)) { const n = l.khoi_cham - l.thieu_nhan2; l.ty_le_vai = tyLe(l.dung_vai, l.mau_so); l.ty_le_ranh = tyLe(l.dung_ranh, l.mau_so); l.ty_le_khong_ro = tyLe(l.khong_ro, n); l.ty_le_bat_dong = tyLe(l.bat_dong, n); }
  // cổng QĐ-40
  const kkl = Object.entries(T.theo_loai).filter(([, l]) => (l.ty_le_khong_ro || 0) > NGUONG.khong_ro_loai || (l.ty_le_bat_dong || 0) > NGUONG.bat_dong_loai).map(([k]) => k);
  const c = {khong_ket_luan_loai: kkl};
  if (o.kieu.startsWith('nhap')) {
    c.vai_micro = T.tong.ty_le_vai; c.vb_thap_nhat = Math.min(...T.van_ban.filter(v => v.mau_so || v.sap).map(v => v.ty_le_vai));
    c.loai_thap_nhat = Math.min(...Object.values(T.theo_loai).filter(l => l.mau_so).map(l => l.ty_le_vai)); c.ranh_micro = T.tong.ty_le_ranh;
    c.dat_so = c.vai_micro >= NGUONG.vai_micro && c.vb_thap_nhat >= NGUONG.vai_vb && c.loai_thap_nhat >= NGUONG.vai_loai && c.ranh_micro >= NGUONG.ranh_micro;
  } else { c.sai_vai_khong_co = T.tong.sai_vai_khong_co; c.dat_so = c.sai_vai_khong_co === 0; }
  c.van_ban_sap = T.van_ban.filter(v => v.sap).map(v => v.docid); if (c.van_ban_sap.length) c.dat_so = false;
  c.ket_luan = !o.nhan2 ? 'CHUA_DU_DIEU_KIEN (thiếu bộ suy thứ hai doc_lap_v1)' : kkl.length ? 'KHONG_KET_LUAN' : (c.dat_so ? 'DAT' : 'KHONG_DAT');
  if (o.tap) c.ghi_chu = `tập ${o.tap}: chỉ để chẩn đoán, không tính điểm`;
  T.cong = c;
  return T;
}

function doc_tham_so(argv) {
  const o = {vb: path.join(__dirname, '../../ban_soan_thao/vb.js'), anhXa: path.join(__dirname, 'anh_xa.json'), kieu: 'nhap_m12'};
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i], v = argv[i + 1];
    if (k === '--nhan') { o.nhan = v; i++; } else if (k === '--nhan2') { o.nhan2 = v; i++; } else if (k === '--dau-vao') { o.dauVao = v; i++; }
    else if (k === '--kieu') { o.kieu = v; i++; } else if (k === '--vb') { o.vb = v; i++; } else if (k === '--anh-xa') { o.anhXa = v; i++; }
    else if (k === '--ra') { o.ra = v; i++; } else if (k === '--tap') { o.tap = v; i++; } else if (k === '--sap') { o.sap = v; i++; }
  }
  return o;
}

module.exports = {phangCay, canNhan, chamMot, dongThuan, napAnhXa, LOAI_VB, NGUONG, chay, sha};

if (require.main === module) {
  const o = doc_tham_so(process.argv.slice(2));
  if (!o.nhan || !o.dauVao) { console.error('Dùng: node doi_chieu.js --nhan DIR [--nhan2 DIR] --dau-vao DIR --kieu layout|nhap_m12|nhap_khong_trong [--ra out.json]'); process.exit(2); }
  const T = chay(o);
  if (o.ra) fs.writeFileSync(o.ra, JSON.stringify(T, null, 1));
  console.log(`kiểu=${o.kieu} văn bản=${T.tong.van_ban} khối chấm=${T.tong.khoi_cham} mẫu số=${T.tong.mau_so} vai=${T.tong.ty_le_vai} ranh=${T.tong.ty_le_ranh} khong_ro=${T.tong.khong_ro} bất đồng=${T.tong.bat_dong} (vai ${T.tong.bat_dong_vai}) thiếu-bộ-2=${T.tong.thieu_nhan2} sai-vai-không-cờ=${T.tong.sai_vai_khong_co} không căn=${T.tong.khong_can} | cổng: ${T.cong.ket_luan}`);
  for (const v of T.van_ban) console.log(`  ${v.docid} [${v.loai}] ${v.dung_vai}/${v.mau_so} vai, ${v.dung_ranh}/${v.mau_so} ranh, khong_ro ${v.khong_ro}, bất đồng ${v.bat_dong}, ký tự không đặt ${v.ky_tu_khong_dat}, cờ: ${v.co_vbjs.join(',') || '-'}`);
}
