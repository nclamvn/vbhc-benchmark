/* Bàn soạn thảo · bản thử trên web (QĐ-53): nạp Pyodide và gói lõi Python, chuyển mọi yêu cầu /api/... của trang sang may_web.goi.
   Không gửi gì ra ngoài: Pyodide và gói lõi nằm cùng trang, chạy trong trình duyệt của người thử. */
(function () {
  'use strict';
  const fetchGoc = window.fetch.bind(window);
  let sanSang = null;
  function bao(chu, xong) {
    let o = document.getElementById('web_nap');
    if (!o) return;
    o.textContent = chu; o.classList.toggle('xong', !!xong);
  }
  async function nap() {
    bao('Đang nạp bộ kiểm chạy trong trình duyệt (lần đầu khoảng 10 MB)…');
    const py = await loadPyodide({indexURL: './pyodide/'});
    const goi = await (await fetchGoc('./goi_py.zip')).arrayBuffer();
    py.unpackArchive(goi, 'zip', {extractDir: '/vbhc'});
    await py.runPythonAsync('import sys; sys.path.insert(0, "/vbhc/ban_soan_thao/web"); import may_web');
    const ham = py.globals.get('__import__')('may_web').goi;
    bao('Bộ kiểm đã sẵn sàng · chạy trong trình duyệt, văn bản không gửi đi đâu', true);
    return ham;
  }
  window.VBHC_WEB = {sanSang: () => (sanSang = sanSang || nap())};
  window.fetch = async function (dau, tuy) {
    const url = typeof dau === 'string' ? dau : dau.url;
    const p = new URL(url, location.href);
    if (!p.pathname.includes('/api/')) return fetchGoc(dau, tuy);
    const duong = '/api/' + p.pathname.split('/api/')[1] + p.search;
    let ham;
    try { ham = await window.VBHC_WEB.sanSang(); }
    catch (e) { bao('Chưa nạp được bộ kiểm: ' + e.message); return new Response(JSON.stringify({loi: 'Chưa nạp được bộ kiểm trong trình duyệt.'}), {status: 503, headers: {'Content-Type': 'application/json'}}); }
    const r = JSON.parse(ham((tuy && tuy.method) || 'GET', duong, (tuy && tuy.body) || ''));
    if (r.kieu === 'docx') {
      const b = Uint8Array.from(atob(r.than), c => c.charCodeAt(0));
      return new Response(b, {status: 200, headers: {'Content-Type': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'Content-Disposition': `attachment; filename="${r.ten}"`}});
    }
    return new Response(r.than, {status: r.ma, headers: {'Content-Type': 'application/json; charset=utf-8'}});
  };
  document.addEventListener('DOMContentLoaded', () => window.VBHC_WEB.sanSang().catch(() => {}));
})();
