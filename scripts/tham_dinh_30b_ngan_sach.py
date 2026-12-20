"""Thẩm định: tính lại ngân sách bộ nhớ QLoRA Qwen3-30B-A3B từ kiến trúc (config.json) và mã mlx-lm v0.32.2."""
V, H, L, HEADS, KV, HD, NE, TOPK, EI = 151936, 2048, 48, 32, 4, 128, 128, 8, 768   # Qwen3-30B-A3B
att = {'q': (H, HEADS*HD), 'k': (H, KV*HD), 'v': (H, KV*HD), 'o': (HEADS*HD, H)}
p_att = sum(a*b for a, b in att.values()); p_router = H*NE; p_exp = NE*3*EI*H
lop = p_att + p_router + p_exp
tong = L*lop + 2*V*H
hd = L*(p_att + p_router + TOPK*3*EI*H) + V*H
print(f'tham số: mỗi lớp {lop/1e6:.1f}M (chuyên gia {p_exp/1e6:.1f}M = {p_exp/lop:.1%}) · tổng {tong/1e9:.2f} tỷ · hoạt động mỗi token ~{hd/1e9:.2f} tỷ')
# bit mỗi trọng số: affine nhóm 64 → +0,5 bit (scale, bias 16 bit mỗi nhóm)
def gb(bpw): return tong*bpw/8/1e9
nua = 24/48  # mixed_3_4: v_proj và down_proj của 24/48 lớp (6 đầu, 6 cuối, mỗi lớp thứ ba ở giữa) + lm_head lên 4 bit
them = (L*nua*(NE*EI*H + H*KV*HD) + V*H)/tong
print(f'mixed_3_4: phần trọng số ở 4 bit = {them:.1%} → {3+them+0.5:.2f} bit/trọng số → {gb(3+them+0.5):.1f} GB (tệp: 14,0) · 3 bit: {gb(3.5):.1f} (tệp 13,4) · 4 bit: {gb(4.5):.1f} (tệp 17,2)')
R, NL = 16, 16
lo = lambda i, o: R*(i+o)
l_att = sum(lo(a, b) for a, b in att.values()); l_router = lo(H, NE); l_exp = NE*(2*lo(H, EI) + lo(EI, H))
cau_hinh = {'A · chỉ attention (q,k,v,o)': l_att, 'B · attention + chuyên gia, không router': l_att + l_exp, 'C · mặc định mlx-lm (mọi lớp tuyến tính, gồm router)': l_att + l_router + l_exp}
# đối chứng công thức với nhật ký thật 14B: 25,690M
h, i, hh, kk = 5120, 17408, 40, 8
c14 = 16*(lo(h, hh*128) + 2*lo(h, kk*128) + lo(hh*128, h) + 2*lo(h, i) + lo(i, h))
print(f'đối chứng 14B: công thức {c14/1e6:.3f}M · nhật ký huấn luyện 25,690M')
# phần thêm khi huấn luyện đo trên máy: 8B 8,73−4,61 ; 14B 13,04−8,31 (trừ LoRA+Adam riêng của chúng)
nen8, nen14 = 8190.735e6*4.5/8/1e9, 14768.307e6*4.5/8/1e9
co_dinh = [8.73 - nen8 - 19.399e6*16/1e9, 13.04 - nen14 - 25.690e6*16/1e9]
print(f'phần thêm không kể LoRA: 8B {co_dinh[0]:.2f} GB · 14B {co_dinh[1]:.2f} GB (16 lớp); 14B với 40 lớp LoRA đỉnh 12,88 so với 13,04')
print(f'logits: 2.988 token × {V} từ vựng × 4 byte = {2988*V*4/1e9:.2f} GB mỗi bản (fp32)')
for ten, n in cau_hinh.items():
    lora = n*NL; bo = lora*16/1e9   # tham số + gradient + 2 trạng thái Adam, fp32
    print(f'{ten}: {lora/1e6:.1f}M tham số học → {bo:.2f} GB (tham số, gradient, Adam)')
    for nen in (14.0, 17.2):
        a, b = nen + bo + 3.7, nen + bo + 4.8
        print(f'    nền {nen:>4} GB → đỉnh ước tính {a:.1f}–{b:.1f} GB')
for ram, tl in ((32, 2/3), (32, 0.75)):
    rec = ram*tl*1.073741824
    print(f'nếu Metal khuyến nghị {tl:.0%} của {ram} GiB: giới hạn ghim {rec:.1f} GB · MLX bắt đầu dọn bộ đệm ở {0.95*rec:.1f} GB · trần cấp phát {min(1.5*rec, 0.95*ram*1.073741824):.1f} GB')
