/* Bàn soạn thảo · bản thử trên web (QĐ-53): phần thêm chạy sau mã trang.
   1. Nhãn trên thanh đầu trang (bấm mở giải thích) ghi rõ đây là bản thử trên web, cái gì chạy thật, cái gì phát lại, và đường tới bản chạy trong máy.
   2. Thẻ mẫu ở tab "Máy soạn bản nháp" thay bằng "đề có sẵn": đề thật đã có đầu ra công bố của VBHC v1.1 8B để phát lại. */
(function () {
  'use strict';
  // Nhãn nằm trên thanh đầu trang, không nổi đè lên vùng làm việc; bấm nhãn mở phần giải thích.
  const st = document.createElement('style');
  st.textContent = `.web-nhan{all:unset;cursor:pointer;display:flex;align-items:center;gap:7px;font-size:12.5px;color:var(--chu);padding:4px 11px;border-radius:999px;
    border:1px solid var(--vien);background:var(--o-nen);white-space:nowrap;align-self:center}
  .web-nhan:focus-visible{outline:2px solid var(--muc);outline-offset:2px}
  .web-nhan i{width:7px;height:7px;border-radius:50%;background:#c8a24a;flex:none}.web-nhan.xong i{background:#2f9e5f}
  .web-dai{position:fixed;top:60px;right:16px;z-index:60;width:380px;max-width:calc(100vw - 32px);background:var(--o-nen);border:1px solid var(--vien);border-radius:10px;
    box-shadow:0 10px 32px rgb(0 0 0/.12);padding:14px 16px;font:13px/1.55 var(--ui);color:var(--phu)}
  .web-dai[hidden]{display:none}.web-dai b{color:var(--chu);font-weight:600}.web-dai a{color:var(--muc)}
  .web-dai p{margin:0 0 8px}.web-dai .nap{margin:10px 0 0;padding-top:9px;border-top:1px solid var(--vien);color:var(--nhat)}.web-dai .nap.xong{color:#2f7a4f}
  @media (max-width:700px){.web-nhan .chu{display:none}}`;
  document.head.appendChild(st);
  const nhan = document.createElement('button'); nhan.type = 'button'; nhan.className = 'web-nhan'; nhan.id = 'web_nhan';
  nhan.setAttribute('aria-haspopup', 'dialog'); nhan.setAttribute('aria-expanded', 'false');
  nhan.innerHTML = '<i aria-hidden="true"></i><span class="chu">Bản thử trên web</span>';
  const phai = document.querySelector('.thanh .phai'); phai.insertBefore(nhan, phai.firstChild);
  const cd = document.querySelector('#nut_den .chu-den'); if (cd) cd.textContent = 'Chạy trong trình duyệt · không gửi ra ngoài';
  const d = document.createElement('div'); d.className = 'web-dai'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-label', 'Về bản thử trên web'); d.hidden = true;
  d.innerHTML = `<p><b>Bản thử trên web</b></p>
    <p>Sửa từ văn bản cũ, soát thể thức, sửa trên tờ, bảng (dán từ Word, Excel), chèn hình và xuất Word chạy thật trong trình duyệt của bạn. PDF: qua hộp in của trình duyệt. Văn bản không gửi đi đâu.</p>
    <p>Máy soạn bản nháp: phát lại đầu ra thật của VBHC v1.1 8B cho các đề có sẵn, bộ kiểm chạy thật trên đầu ra đó. Lấy thông tin vào sổ: bộ luật, không dùng mô hình.</p>
    <p>Bản đầy đủ chạy mô hình trong máy Mac: <a href="https://github.com/nclamvn/vbhc-benchmark" target="_blank" rel="noopener">kho GitHub</a>.</p>
    <p class="nap" id="web_nap">Đang chuẩn bị…</p>`;
  document.body.appendChild(d);
  const mo = v => { d.hidden = !v; nhan.setAttribute('aria-expanded', String(v)); };
  nhan.onclick = e => { e.stopPropagation(); mo(d.hidden); };
  document.addEventListener('click', e => { if (!d.hidden && !d.contains(e.target)) mo(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !d.hidden) mo(false); });
  new MutationObserver(() => nhan.classList.toggle('xong', document.getElementById('web_nap').classList.contains('xong')))
    .observe(document.getElementById('web_nap'), {attributes: true, attributeFilter: ['class']});

  const vn = iso => iso.split('-').reverse().join('/');
  function dungDe() {
    if (typeof TT === 'undefined' || !TT.web) return false;
    const ds = TT.web.de_co_san;
    MAU.splice(0, MAU.length, ...ds.map(x => ({ten: x.loai + ' · ' + x.so_ky_hieu, loai: x.loai, co_quan: x.co_quan, kh: x.so_ky_hieu.split('/').slice(1).join('/'),
      trich_yeu: x.trich_yeu, y: '', so: x.so_ky_hieu.split('/')[0], ngay: vn(x.ngay)})));
    veMau(); const mh = document.getElementById('r_mo_hinh'); if (mh) mh.textContent = TT.mo_hinh;
    document.querySelectorAll('#vd_luoi .nhan-mau').forEach(n => { n.textContent = 'đề có sẵn'; });
    document.querySelectorAll('#vd_luoi [data-mau]').forEach(b => { const x = ds[+b.dataset.mau], s = b.querySelector(':scope > span'); if (x && s) s.textContent = x.co_quan + ' · bộ đề ' + x.nguon; });
    const dau = document.querySelector('#rong_soan .kd-dau');
    if (dau) dau.innerHTML = '<b>Đề có sẵn</b><span>đề thật · phát lại đầu ra đã công bố của VBHC v1.1 8B, bộ kiểm chạy thật</span>';
    return true;
  }
  // sau khi trang đổ đề vào biểu mẫu: điền đúng số và ngày của đề để phát lại đúng đầu ra
  document.getElementById('vd_luoi').addEventListener('click', e => {
    const b = e.target.closest('[data-mau]'); if (!b) return; const m = MAU[+b.dataset.mau]; if (!m || !m.so) return;
    document.getElementById('so').value = m.so; document.getElementById('ngay').value = m.ngay; goiYSo('so', 'kh', 'so_ghi');
  });
  const doi = setInterval(() => { if (dungDe()) clearInterval(doi); }, 200);
})();
