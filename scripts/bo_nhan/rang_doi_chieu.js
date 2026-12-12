// Răng 1 (QĐ-40): doi_chieu.js phải bắt 100% trong 200 lỗi giả cài vào kết quả vb.js trên văn bản phát triển.
// Lỗi: đổi vai (≈1/3), dời ranh giới một dòng sang khối kề (≈1/3), xoá khối (≈1/3). Mỗi lỗi cài riêng lẻ vào bản sao
// danh sách khối vb.js đã làm phẳng; "bắt" = khối nhãn bị nhắm chuyển từ ĐÚNG (vai và ranh giới) sang SAI.
// Dùng: node rang_doi_chieu.js --nhan DIR --dau-vao DIR [--so 200] [--hat 20261210] [--ra out.json]
'use strict';
const fs = require('fs'), path = require('path');
const DC = require('./doi_chieu.js');
const a = process.argv.slice(2); const g = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const NHAN = g('--nhan'), DV = g('--dau-vao'), SO = +g('--so', 200), RA = g('--ra');
const VBP = g('--vb', path.join(__dirname, '../../ban_soan_thao/vb.js')), AX = g('--anh-xa', path.join(__dirname, 'anh_xa.json'));
const VB = require(path.resolve(VBP)); const nguoc = DC.napAnhXa(AX);
let s = (+g('--hat', 20261210)) >>> 0; const rnd = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
const chon = xs => xs[Math.floor(rnd() * xs.length)];
const VAI_VB = Object.keys(nguoc);

// nạp mọi (văn bản, kiểu đầu vào)
const ca = [];
for (const f of fs.readdirSync(NHAN).filter(f => f.endsWith('.nhan.json')).sort()) {
  const nhan = JSON.parse(fs.readFileSync(path.join(NHAN, f), 'utf8'));
  for (const kieu of ['layout', 'nhap_m12', 'nhap_khong_trong']) {
    const p = path.join(DV, `${nhan.docid}.${kieu}.txt`); if (!fs.existsSync(p)) continue;
    const src = fs.readFileSync(p, 'utf8'); const cay = VB.dung(src, DC.LOAI_VB[nhan.loai] || '');
    const L = DC.phangCay(cay); const can = DC.canNhan(src, nhan);
    const {kq} = DC.chamMot(src, nhan, L, nguoc, can);
    const dung = kq.filter(r => r.cham && r.mau_so && r.dung_vai && r.dung_ranh);
    if (dung.length) ca.push({docid: nhan.docid, kieu, src, nhan, L, can, dung});
  }
}
// khối vb tốt nhất của một khối nhãn
function khoiVb(c, gi) {
  const {S, chu} = c.can; const p2i = new Map(); S.pos.forEach((p, i) => p2i.set(p, i));
  let best = -1, o = 0;
  c.L.forEach((b, j) => { let v = 0; for (let p = b.tu; p < b.den; p++) { const i = p2i.get(p); if (i !== undefined && chu[i] === gi) v++; } if (v > o) { o = v; best = j; } });
  return {best, p2i};
}
const kq = []; const loai = ['doi_vai', 'doi_ranh_gioi', 'xoa_khoi'];
let thu = 0;
while (kq.length < SO && thu < SO * 50) {
  thu++;
  const c = chon(ca); const r = chon(c.dung); const kieuLoi = loai[kq.length % 3];
  const {best, p2i} = khoiVb(c, r.i); if (best < 0) continue;
  const L = c.L.map(b => Object.assign({}, b)); const b = L[best]; let mo_ta;
  if (kieuLoi === 'doi_vai') {
    const khac = VAI_VB.filter(v => nguoc[v] !== nguoc[b.vai] && nguoc[v] !== 'khac'); const v = chon(khac);
    mo_ta = `${b.vai} -> ${v}`; b.vai = v;
  } else if (kieuLoi === 'xoa_khoi') {
    L.splice(best, 1); mo_ta = `xoá ${b.vai}`;
  } else {
    // các mảnh dòng của b có ≥ 3 ký tự thuộc khối nhãn bị nhắm
    const manh = []; let st = b.tu;
    for (let p = b.tu; p <= b.den; p++) if (p === b.den || c.src[p] === '\n') { if (p > st) manh.push([st, p]); st = p + 1; }
    const cua = m => { let v = 0; for (let p = m[0]; p < m[1]; p++) { const i = p2i.get(p); if (i !== undefined && c.can.chu[i] === r.i) v++; } return v; };
    const tot = manh.filter(m => cua(m) >= 3); if (!tot.length) continue;
    const cuoi = rnd() < 0.5; const m = cuoi ? tot[tot.length - 1] : tot[0];
    const sap = L.map((x, j) => j).filter(j => j !== best).sort((x, y) => L[x].tu - L[y].tu);
    if (cuoi) {   // dòng cuối của b sang khối kế sau
      const sau = sap.find(j => L[j].tu >= b.den); b.den = m[0];
      if (sau !== undefined) L[sau].tu = m[0];
      mo_ta = `dòng cuối ${b.vai} sang ${sau !== undefined ? L[sau].vai : '(không khối)'}`;
    } else {      // dòng đầu của b sang khối kế trước
      const truoc = [...sap].reverse().find(j => L[j].den <= b.tu); b.tu = m[1];
      if (truoc !== undefined) L[truoc].den = m[1];
      mo_ta = `dòng đầu ${b.vai} sang ${truoc !== undefined ? L[truoc].vai : '(không khối)'}`;
    }
    if (b.tu >= b.den) b.den = b.tu;
  }
  const sau = DC.chamMot(c.src, c.nhan, L, nguoc, c.can).kq[r.i];
  const bat = !(sau.dung_vai && sau.dung_ranh);
  kq.push({docid: c.docid, kieu: c.kieu, loi: kieuLoi, mo_ta, khoi: r.vai, chu: r.chu.slice(0, 50), bat});
}
// đối chứng (chống báo nhầm): 50 thay đổi vô hại — nới khối vb qua khoảng trắng kế bên, hoặc đổi sang vai vb cùng ánh xạ
// (muc <-> muc_la_ma). doi_chieu KHÔNG được báo sai ở các ca này.
const doiChung = []; let t2 = 0;
while (doiChung.length < 50 && t2 < 5000) {
  t2++; const c = chon(ca); const r = chon(c.dung); const {best} = khoiVb(c, r.i); if (best < 0) continue;
  const L = c.L.map(b => Object.assign({}, b)); const b = L[best]; let mo_ta;
  if ((b.vai === 'muc' || b.vai === 'muc_la_ma') && rnd() < 0.5) { b.vai = b.vai === 'muc' ? 'muc_la_ma' : 'muc'; mo_ta = 'đổi vai cùng ánh xạ'; }
  else { let e = b.den; while (e < c.src.length && /\s/.test(c.src[e]) && !L.some(x => x !== b && x.tu === e)) e++; if (e === b.den) continue; b.den = e; mo_ta = `nới ${e - c.L[best].den} khoảng trắng`; }
  const sau = DC.chamMot(c.src, c.nhan, L, nguoc, c.can).kq[r.i];
  doiChung.push({docid: c.docid, kieu: c.kieu, mo_ta, bao_nham: !(sau.dung_vai && sau.dung_ranh)});
}
const baoNham = doiChung.filter(x => x.bao_nham).length;
const bat = kq.filter(x => x.bat).length;
const theo = {}; for (const x of kq) { theo[x.loi] = theo[x.loi] || {cai: 0, bat: 0}; theo[x.loi].cai++; if (x.bat) theo[x.loi].bat++; }
const dat = kq.length === SO && bat === SO && baoNham === 0;
const ra = {rang: 'rang_doi_chieu', nguong: '100%', so_loi: kq.length, bat, theo_loai: theo, doi_chung: {so: doiChung.length, bao_nham: baoNham}, ket_qua: dat ? 'ĐẠT' : 'HỎNG',
  phien_ban: {doi_chieu_js: DC.sha(path.join(__dirname, 'doi_chieu.js')), vb_js: DC.sha(VBP), rang: DC.sha(__filename)}, so_ca: ca.length, lot: kq.filter(x => !x.bat)};
if (RA) fs.writeFileSync(RA, JSON.stringify(Object.assign(ra, {chi_tiet: kq}), null, 1));
console.log(`rang_doi_chieu: ${bat}/${kq.length} lỗi bị bắt`, JSON.stringify(theo), `| đối chứng vô hại: ${baoNham}/${doiChung.length} báo nhầm`, '->', ra.ket_qua);
for (const x of ra.lot) console.log('  LỌT', x.docid, x.kieu, x.loi, x.mo_ta, '|', x.chu);
process.exit(dat ? 0 : 1);
