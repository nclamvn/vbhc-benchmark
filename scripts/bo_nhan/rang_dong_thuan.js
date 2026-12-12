// Răng 3 (QĐ-40): hai bộ suy (suy_ban_hanh_v0.2 và doc_lap_v1) đồng thuận ≥ 97% trên khối "chac" của tập phát triển.
// Chỉ dùng ĐẦU RA của bộ thứ hai (không đọc mã). Căn cả hai bộ nhãn vào cùng một chuỗi chữ của văn bản (mặc định đầu vào
// nhap_khong_trong: chữ hàng PDF, không thêm ký tự lạ) bằng doi_chieu.canNhan; mỗi khối chac (vai ≠ khac, phan = chinh) của
// một bộ lấy khối bộ kia phủ nhiều ký tự nhất, so vai. Tính HAI chiều; ĐẠT khi cả hai chiều ≥ 97% (chặt hơn một chiều).
// Văn bản thiếu tệp ở một bộ: báo riêng, không tính.
// Dùng: node rang_dong_thuan.js --nhan DIR --nhan2 DIR --dau-vao DIR [--kieu nhap_khong_trong] [--ra out.json]
'use strict';
const fs = require('fs'), path = require('path');
const DC = require('./doi_chieu.js');
const a = process.argv.slice(2); const g = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const N1 = g('--nhan'), N2 = g('--nhan2'), DV = g('--dau-vao'), KIEU = g('--kieu', 'nhap_khong_trong'), RA = g('--ra');
const NGUONG = DC.NGUONG.dong_thuan;
const vb = []; const thieu = []; const T = {mot_sang_hai: {tong: 0, cung: 0}, hai_sang_mot: {tong: 0, cung: 0}}; const theoLoai = {}; const lech = [];
const ds1 = fs.readdirSync(N1).filter(f => f.endsWith('.nhan.json')).sort();
const ds2 = new Set(fs.readdirSync(N2).filter(f => f.endsWith('.nhan.json')));
for (const f of ds1) {
  const n1 = JSON.parse(fs.readFileSync(path.join(N1, f), 'utf8'));
  if (!ds2.has(f)) { thieu.push({docid: n1.docid, thieu_o: 'nhan2'}); continue; }
  const n2 = JSON.parse(fs.readFileSync(path.join(N2, f), 'utf8'));
  const p = path.join(DV, `${n1.docid}.${KIEU}.txt`); if (!fs.existsSync(p)) { thieu.push({docid: n1.docid, thieu_o: 'dau_vao'}); continue; }
  const r = DC.dongThuan(fs.readFileSync(p, 'utf8'), n1, n2);
  const l = theoLoai[n1.loai] = theoLoai[n1.loai] || {mot_sang_hai: {tong: 0, cung: 0}, hai_sang_mot: {tong: 0, cung: 0}};
  for (const k of ['mot_sang_hai', 'hai_sang_mot']) { T[k].tong += r[k].tong; T[k].cung += r[k].cung; l[k].tong += r[k].tong; l[k].cung += r[k].cung; }
  r.mot_sang_hai.lech.forEach(x => lech.push(Object.assign({docid: n1.docid, chieu: '1->2'}, x)));
  r.hai_sang_mot.lech.forEach(x => lech.push(Object.assign({docid: n1.docid, chieu: '2->1'}, x)));
  vb.push({docid: n1.docid, loai: n1.loai, '1->2': `${r.mot_sang_hai.cung}/${r.mot_sang_hai.tong}`, '2->1': `${r.hai_sang_mot.cung}/${r.hai_sang_mot.tong}`});
}
for (const f of ds2) if (!ds1.includes(f)) thieu.push({docid: f.replace('.nhan.json', ''), thieu_o: 'nhan1 (không thuộc tập phát triển của bộ 1)'});
const ty = x => x.tong ? +(x.cung / x.tong).toFixed(4) : null;
const t12 = ty(T.mot_sang_hai), t21 = ty(T.hai_sang_mot);
const dat = t12 !== null && t21 !== null && t12 >= NGUONG && t21 >= NGUONG;
const ra = {rang: 'rang_dong_thuan', nguong: NGUONG, kieu_chuoi_can: KIEU, ty_le_1_sang_2: t12, ty_le_2_sang_1: t21, tong: T,
  theo_loai: Object.fromEntries(Object.entries(theoLoai).map(([k, v]) => [k, {'1->2': ty(v.mot_sang_hai), '2->1': ty(v.hai_sang_mot), n12: v.mot_sang_hai.tong, n21: v.hai_sang_mot.tong}])),
  ket_qua: dat ? 'ĐẠT' : 'HỎNG', van_ban: vb, thieu, lech,
  phien_ban: {doi_chieu_js: DC.sha(path.join(__dirname, 'doi_chieu.js')), rang: DC.sha(__filename)}};
if (RA) fs.writeFileSync(RA, JSON.stringify(ra, null, 1));
console.log(`rang_dong_thuan: 1->2 ${T.mot_sang_hai.cung}/${T.mot_sang_hai.tong} = ${t12}; 2->1 ${T.hai_sang_mot.cung}/${T.hai_sang_mot.tong} = ${t21} (ngưỡng ${NGUONG}) -> ${ra.ket_qua}`);
for (const v of vb) console.log('  ', v.docid, v.loai, '1->2', v['1->2'], '2->1', v['2->1']);
for (const x of thieu) console.log('  THIẾU', x.docid, x.thieu_o);
process.exit(dat ? 0 : 1);
