"""QĐ-106 · Viết ngược: từ phiếu (đáp án, rút từ văn bản thật) nhờ mô hình 30B GỐC trên máy viết thành lời giao việc của người bận. Chạy trên Mac, không mạng.
  python3 scripts/m26_viet.py <nguồn.jsonl> <mô hình> <ra.jsonl>
Chỉ ghi câu trả lời thô; ghép đề, soát, dựng đáp án làm ở scripts/m26_ghep.py để làm lại được mà không cần mô hình."""
import json, os, random, re, sys, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(G, x) for x in ('scripts', 'tro_ly', 'ban_soan_thao')]
import m26_loi_dan as L, chuan_yeu_cau as CY
HOA = 'A-ZĐÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'
KIEU = {'tin': 'nhắn tin điện thoại: chữ thường, cụt, viết tắt như ko, đc, cv, bc, UBND, BYT', 'so': 'ghi sổ tay: bỏ bớt chữ nối, dùng dấu gạch, mũi tên, viết tắt tên cơ quan', 'thu': 'thư điện tử: đủ câu nhưng bằng lời thường ngày, không dùng câu chữ công văn', 'but': 'bút phê: rất ngắn, bỏ chủ ngữ',
        'noi': 'lời nói được gõ lại: câu nói đời thường, giản dị, như đang kể lại việc cho người khác', 'gach': 'gạch đầu dòng: cụm ý ngắn, viết tắt tên cơ quan', 'o': 'điền phiếu: cụm từ ngắn, không thành câu', 'doan': 'viết liền: câu thường ngày, nối bằng dấu chấm phẩy'}


def loi_y(r, H, ng):
    ten, kieu = ng
    return [{'role': 'system', 'content': f'Bạn đóng vai {ten}, đang giao cho người soạn thảo các ý để làm một {r["loai"].lower()}. Bạn nói đúng ý nhưng bằng lời của mình, không bao giờ viết sẵn câu chữ của văn bản.'},
            {'role': 'user', 'content': f'''Dưới đây là các ý sẽ có trong văn bản "{r['trich_yeu']}". Hãy viết lại từng ý theo kiểu {KIEU[kieu]}.

Quy tắc:
- Mỗi ý đúng một dòng, giữ đúng số thứ tự, không gộp, không bỏ ý nào.
- Giữ đủ mọi con số, ngày tháng, số hiệu văn bản, tên người, tên nơi. Tên cơ quan được viết tắt theo cách cán bộ hay dùng.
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
    VI = [t for l, t in H if l.startswith('viec') and len(t.split()) > 8]; ca = ' '.join(t for _, t in H); CQ = list(dict.fromkeys(m[0] for m in re.finditer(r'(?:Bộ (?:' + '|'.join(sorted(set(CY.BO.values()), key=len, reverse=True)) + r')|Ủy ban nhân dân tỉnh(?: [' + HOA + r']\w+){1,3}|Sở [' + HOA + r']\w+(?: [a-zà-ỹ]+){0,3}|Ngân hàng Nhà nước)', ca))); SO = [m[0] for m in re.finditer(r'(?<![\d/.,-])\d[\d.,]*\s*(?:tỷ đồng|triệu đồng|tỷ|triệu|%|ha|km|hộ|người|dự án|tỉnh)', ca)]; TEN = [m[1] for m in re.finditer(r'(?:Thủ tướng|Chủ tịch|Bộ trưởng|Thứ trưởng|đồng chí)[^,.;]{0,18}?\s((?:[' + HOA + r'][a-zà-ỹđ]+\s?){3})(?=[,.; ])', ca)]
    def gan(x):
        ma, ta, du = x; v = {}
        if '{y}' in ta:
            if not VI: return None
            z = rd.choice(VI); m = re.search(r'(?:^|\s)(?:về|việc|công tác|dự án|tình hình|kế hoạch|đề án|quy hoạch)\s+((?:[a-zà-ỹđ]+\s+){3,7})', z); v['y'] = (m[1] if m else ' '.join(re.sub(r'^\W*(?:Giao|Yêu cầu|Đề nghị)\s+', '', z).split()[:rd.choice((5, 6, 7))])).strip(' ,;:.(')
        for a, X in (('cq', CQ), ('so', SO), ('ten', TEN)):
            if '{' + a + '}' in ta:
                if not X: return None
                v[a] = rd.choice(X).strip()
        f = lambda t: re.sub(r'\{(\w+)\}', lambda m: v[m[1]], t); return ma, f(ta), tuple(f(t) for t in du)
    GAN = [y for y in (gan(x) for x in rd.sample(L.DAN_GAN, rd.choice((0, 1, 2, 3, 4)))) if y]
    n = rd.choice((1, 2, 3, 4, 5, 6)); C = rd.sample(L.MO, rd.choice((1, 1, 2))) + rd.sample(L.DAN, n) + GAN + rd.sample(L.KET, rd.choice((0, 1, 1, 2))); ve = rd.sample(L.VE, rd.choice((0, 1, 1, 2, 3)))
    return ng, H, [(('mo', 'dan', 'ket', 've')[0 if x in L.MO else 1 if x in L.DAN or x in GAN else 2 if x in L.KET else 3], x[0], k(x[1]), [k(y) for y in x[2]]) for x in C + ve]


def main(nguon, mh, ra, hat='m26a'):
    from mlx_lm import load, stream_generate
    import mo_hinh, mlx.core as mx
    from mlx_lm.sample_utils import make_sampler
    model, tok = load(os.path.expanduser(mh)); chan, _ = mo_hinh.cam_chu_la(tok, model(mx.array([[0]])).shape[-1]); co = {json.loads(l)['id'] for l in open(ra, encoding='utf-8')} if os.path.exists(ra) else set(); R = [json.loads(l) for l in open(nguon, encoding='utf-8')]
    def sinh(tin, n, t, h): mx.random.seed(h); return ''.join(x.text for x in stream_generate(model, tok, tok.apply_chat_template(tin, add_generation_prompt=True, tokenize=False), max_tokens=n, sampler=make_sampler(temp=t, top_p=0.92), logits_processors=[chan]))
    with open(ra, 'a', encoding='utf-8') as f:
        for k, r in enumerate(R, 1):
            if r['id'] in co: continue
            t0 = time.time(); ng, H, V = chuan_bi(r, hat)
            y = sinh(loi_y(r, [t for _, t in H], ng), 200 + sum(len(t) for _, t in H) // 2, 0.7, k); d = sinh(loi_dan(r, [v[2] for v in V], ng), 60 * len(V) + 60, 0.9, k + 100000)
            f.write(json.dumps({'id': r['id'], 'hat': hat, 'y': y, 'd': d, 'giay': round(time.time() - t0, 1)}, ensure_ascii=False) + '\n'); f.flush()
            print(f'{k}/{len(R)} {r["id"]} {len(H)} ý, {len(V)} lời dặn {time.time() - t0:.0f} giây', flush=True)


if __name__ == '__main__': main(*sys.argv[1:5])
