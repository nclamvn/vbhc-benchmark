"""Dựng phim từ khung đã quay: mỗi cảnh một tệp mp4 cùng cỡ, cùng 30 khung/giây, rồi nối không mã hoá lại.
Đoạn thường phát nhanh <tốc độ> lần; mỗi đoạn chờ mô hình (từ mốc cho_x tới co_x) được tua để còn <giây chờ> giây, trừ đoạn chờ vốn đã ngắn hơn thế.
Dùng: python3 ban_soan_thao/quay_phim/dung.py <thư mục khung> <tệp.mp4> [tốc độ=1.5] [giây chờ=3.5]"""
import bisect, json, os, subprocess, sys
Q, RA = sys.argv[1], os.path.abspath(sys.argv[2]); TOC = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5; CHO = float(sys.argv[4]) if len(sys.argv) > 4 else 3.5
d = json.load(open(Q + '/khung.json')); K = d['khung']; T = [k[0] for k in K]; M = d['moc']; CANH = []; t = M[0][1]
for ten, gio in M[1:]:
    if ten.startswith('cho_'): a = gio + 0.4; CANH.append((t, a, TOC)); t = a
    elif ten.startswith('co_'): b = gio - 0.2; CANH.append((t, b, max(TOC, (b - t) / CHO))); t = b
    elif ten == 'het': CANH.append((t, gio, TOC))
tep = []; tong = 0
for so, (t0, t1, toc) in enumerate(CANH):
    n = int((t1 - t0) / toc * 30); tam = f'{Q}/c{so:02d}.tmp.mp4'; dich = f'{Q}/c{so:02d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=1920:1080:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', tam], stdin=subprocess.PIPE)
    truoc, du = None, None
    for i in range(n):
        f = K[max(0, bisect.bisect_right(T, t0 + i * toc / 30) - 1)][1]
        if f != truoc: du = open(f, 'rb').read(); truoc = f
        p.stdin.write(du)
    p.stdin.close(); assert p.wait() == 0; os.replace(tam, dich); tep.append(dich); tong += n / 30; print(f'cảnh {so:02d}: {n / 30:5.1f} giây, tốc độ {toc:.1f}')
open(Q + '/noi.txt', 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in tep))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', Q + '/noi.txt', '-c', 'copy', '-movflags', '+faststart', RA + '.tmp.mp4'], check=True); os.replace(RA + '.tmp.mp4', RA)
print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size:stream=width,height,r_frame_rate,codec_name', '-of', 'default=nw=1', RA], capture_output=True, text=True).stdout)
