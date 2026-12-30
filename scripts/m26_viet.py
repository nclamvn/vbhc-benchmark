"""QĐ-106 · Viết ngược: từ phiếu (đáp án, rút từ văn bản thật) nhờ mô hình 30B GỐC trên máy viết thành lời giao việc của người bận. Chạy trên Mac, không mạng.
  python3 scripts/m26_viet.py <nguồn.jsonl> <mô hình> <ra.jsonl>
Chỉ ghi câu trả lời thô; ghép đề, soát, dựng đáp án làm ở scripts/m26_ghep.py để làm lại được mà không cần mô hình."""
import json, os, random, re, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, x) for x in ('scripts', 'tro_ly', 'ban_soan_thao')]
import m26_loi_dan as L, chuan_yeu_cau as CY
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
KIEU = {'tin': 'nhắn tin điện thoại: chữ thường, câu cụt, chỉ viết tắt mấy chữ quen như ko, đc, cv, tb', 'so': 'ghi sổ tay: bỏ bớt chữ nối, dùng dấu gạch, mũi tên', 'thu': 'thư điện tử: đủ câu nhưng bằng lời thường ngày, không dùng câu chữ công văn', 'but': 'bút phê: rất ngắn, bỏ chủ ngữ',
        'noi': 'lời nói được gõ lại: câu nói đời thường, giản dị, như đang kể lại việc cho người khác', 'gach': 'gạch đầu dòng: cụm ý ngắn', 'o': 'điền phiếu: cụm từ ngắn, không thành câu', 'doan': 'viết liền: câu thường ngày, nối bằng dấu chấm phẩy'}


def loi_y(r, H, ng):
    ten, kieu = ng
    return [{'role': 'system', 'content': f'Bạn đóng vai {ten}, đang giao cho người soạn thảo các ý để làm một {r["loai"].lower()}. Bạn nói đúng ý nhưng bằng lời của mình, không bao giờ viết sẵn câu chữ của văn bản.'},
            {'role': 'user', 'content': f'''Dưới đây là các ý sẽ có trong văn bản "{r['trich_yeu']}". Hãy viết lại từng ý theo kiểu {KIEU[kieu]}.

Quy tắc:
- Mỗi ý đúng một dòng, giữ đúng số thứ tự, không gộp, không bỏ ý nào.
- Giữ đủ mọi con số, ngày tháng, số hiệu văn bản, tên người, tên nơi. Tên cơ quan giữ như trong ý, không tự chế chữ tắt. Viết đủ dấu tiếng Việt.
- Ngắn hơn bản gốc, đổi cách nói, đừng chép lại nguyên câu. Lỗi chữ do máy quét thì viết lại cho đúng.
- Chỉ nói lại nội dung của ý. Không thêm nhận xét, không thêm lời nhắc nhở kiểu "đừng để sai", "coi chừng", "làm cho kỹ", "cho xong", "nhé"; không thêm lời dặn cách viết; không chào hỏi.

Các ý:
''' + '\n'.join(f'{i}. {t}' for i, t in enumerate(H, 1)) + f'\n\nTrả lời đúng {len(H)} dòng, mỗi dòng bắt đầu bằng số thứ tự và dấu chấm.'}]


def loi_dan(r, V, ng):
    ten, kieu = ng
    return [{'role': 'system', 'content': f'Bạn đóng vai {ten}, đang dặn riêng người soạn thảo.'},
            {'role': 'user', 'content': f'''Bạn giao soạn một {r['loai'].lower()} về "{r['trich_yeu']}". Ngoài nội dung, bạn có mấy lời dặn riêng cho người soạn. Viết mỗi lời dặn thành một câu ngắn (3 đến 25 chữ) theo kiểu {KIEU[kieu]}. Đổi cách nói cho tự nhiên, mỗi câu một kiểu.

''' + '\n'.join(f'{i}. {t}' for i, t in enumerate(V, 1)) + f'''

Quy tắc: chỉ dặn người soạn, không giao việc cho cơ quan nào, không thêm số hiệu. Lời dặn nào có tên cơ quan, con số hay cụm chữ trong ngoặc kép thì giữ lại chữ ấy. Nói như người thật, đừng lặp lại y nguyên câu gợi ý.
Trả lời đúng {len(V)} dòng, mỗi dòng bắt đầu bằng số thứ tự và dấu chấm.'''}]


def chuan_bi(r, hat):
    """Tất định theo hạt: chọn người giao việc, các loại lời dặn. → (người, dòng ý, lời dặn đã chọn)"""
    rd = random.Random(f'{hat}-{r["id"]}'); p = r['phieu']; ng = rd.choice(L.NGUOI)
    H = [('hop', p['hop'])] * bool(p['hop']) + [('du', p['du'])] * bool(p['du']) + [('nen', x) for x in p['boi_canh']] + [('viec' + str(v['c']), v['t']) for v in p['viec']]
    loai = r['loai'].lower(); k = lambda t: t.replace('{loai_tat}', {'công văn': 'cv', 'thông báo': 'tb', 'công điện': 'công điện'}[loai]).replace('{loai}', loai)
    VI = [y for l, t in H if l != 'du' for m in re.finditer(r'(?:^|\s)(?:về(?:\s+việc)?|công\s+tác|dự\s+án|tình\s+hình|kế\s+hoạch|đề\s+án|quy\s+hoạch|thực\s+hiện|chính\s+sách|xử\s+lý)\s+([^,.;:()"“”/\d]{12,70})(?=[,.;])', t) for y in [m[1].strip()] if 3 <= len(y.split()) <= 9 and not re.search(r'\s(?:và|của|các|với|theo|tại|cho|về|trong|để|do|là)$', y)]; ca = ' '.join(t for _, t in H); CQ = list(dict.fromkeys(m[0] for m in re.finditer(r'(?:Bộ (?:' + '|'.join(sorted(set(CY.BO.values()), key=len, reverse=True)) + r')|Ủy ban nhân dân tỉnh(?: [' + HOA + r']\w+){1,3}|Sở [' + HOA + r']\w+(?: [a-zà-ỹ]+){0,3}|Ngân hàng Nhà nước)', ca))); SO = [m[0] for m in re.finditer(r'(?<![\d/.,-])\d[\d.,]*\s*(?:tỷ đồng|triệu đồng|tỷ|triệu|%|ha|km|hộ|người|dự án|tỉnh)', ca)]; TEN = [m[1] for m in re.finditer(r'(?:Thủ tướng|Chủ tịch|Bộ trưởng|Thứ trưởng|đồng chí)[^,.;]{0,18}?\s((?:[' + HOA + r'][a-zà-ỹđ]+\s?){3})(?=[,.; ])', ca)]
    NGOAI = [x for x in ('Bộ ' + b for b in sorted(set(CY.BO.values()))) if x.lower() not in (ca + p['gui'] + ' '.join(p['nhan'])).lower()]
    def gan(x):
        ma, ta, du = x; v = {}
        if '{y}' in ta:
            if not VI: return None
            v['y'] = rd.choice(VI)
        for a, X in (('cq', CQ), ('so', SO), ('ten', TEN), ('ngoai', NGOAI)):
            if '{' + a + '}' in ta:
                if not X: return None
                v[a] = rd.choice(X).strip()
        f = lambda t: re.sub(r'\{(\w+)\}', lambda m: v.get(m[1], m[0]), t); return ma, f(ta), tuple(f(t) for t in du)
    # số lời dặn tính theo số ý, để lời dặn chiếm chừng một phần tư đến một phần ba số mẩu như đề thật, không át nội dung
    T = min(12, max(1, round(len(H) * rd.uniform(.05, .5)) + rd.choice((0, 1, 1, 2)))); da = set()
    def lay(X, n):
        ra = []
        for x in rd.sample(X, len(X)):
            if len(ra) >= n: break
            nhom = next((g for g in L.CHOI if x[0] in g), None)
            if nhom and nhom in da: continue
            y = gan(x)
            if y: ra.append(y); da.add(nhom) if nhom else None
        return ra
    nm = rd.choice((0, 1, 1, 1, 2)); nk = rd.choice((0, 0, 1, 1, 2)); ng_ = round((T - nm - nk) * rd.uniform(.1, .6)); MO, GAN, KET = lay(L.MO, nm), lay(L.DAN_GAN, max(0, ng_)), lay(L.KET, nk); DAN = lay(L.DAN, max(0, T - nm - nk - len(GAN)))
    C = MO + DAN + GAN + KET; ve = rd.sample(L.VE, min(len(H), rd.choice((0, 1, 1, 2, 3))))
    return ng, H, [(('mo', 'dan', 'ket', 've')[0 if x in MO else 1 if x in DAN or x in GAN else 2 if x in KET else 3], x[0], k(x[1]), [k(y) for y in x[2]]) for x in C + ve]


def main(nguon, mh, ra, hat='m26a', bo='', toi_da='0', han='0'):
    """bo: các tệp thô đã có, cách nhau dấu phẩy, đề nào đã viết ở đó thì bỏ qua. toi_da: đủ chừng ấy đề (tính cả đề đã có) thì dừng. han: quá giờ này (giây, kiểu time.time) thì dừng."""
    from mlx_lm import load, stream_generate
    import mo_hinh, mlx.core as mx
    from mlx_lm.sample_utils import make_sampler
    model, tok = load(os.path.expanduser(mh)); chan, _ = mo_hinh.cam_chu_la(tok, model(mx.array([[0]])).shape[-1]); co = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); co |= {json.loads(l)['id'] for f in bo.split(',') if f and os.path.exists(os.path.expanduser(f)) for l in open(os.path.expanduser(f), encoding='utf-8') if l.endswith('\n')}; R = [json.loads(l) for l in open(nguon, encoding='utf-8')]
    def sinh(tin, n, t, h): mx.random.seed(h); return ''.join(x.text for x in stream_generate(model, tok, tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False), max_tokens=n, sampler=make_sampler(temp=t, top_p=0.92), logits_processors=[chan]))
    with open(ra, 'a', encoding='utf-8') as f:
        for k, r in enumerate(R, 1):
            if r['id'] in co: continue
            if int(toi_da) and len(co) >= int(toi_da): print(f'đủ {len(co)} đề, dừng', flush=True); break
            if float(han) and time.time() > float(han): print(f'hết giờ dành cho việc viết, có {len(co)} đề', flush=True); break
            if os.path.exists(ra + '.dung'): print('dừng sớm theo tệp .dung', flush=True); break            # dừng êm giữa chừng: tạo tệp <ra>.dung
            t0 = time.time(); ng, H, V = chuan_bi(r, hat)
            y = sinh(loi_y(r, [t for _, t in H], ng), 200 + sum(len(t) for _, t in H) // 2, 0.7, k); d = sinh(loi_dan(r, [v[2] for v in V], ng), 60 * len(V) + 60, 0.9, k + 100000)
            f.write(json.dumps({'id': r['id'], 'hat': hat, 'y': y, 'd': d, 'giay': round(time.time() - t0, 1)}, ensure_ascii=False) + '\n'); f.flush(); co.add(r['id'])
            print(f'{k}/{len(R)} {r["id"]} {len(H)} ý, {len(V)} lời dặn {time.time() - t0:.0f} giây', flush=True)


if __name__ == '__main__': main(*sys.argv[1:8])
