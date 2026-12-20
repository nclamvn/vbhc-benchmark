"""Sơ đồ khối bản 2 (sau thẩm định): tinh chỉnh Qwen3-30B-A3B trên MacBook Pro M1 Max 32 GB."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle
from matplotlib.lines import Line2D
BG='#FAF9F5'; INK='#141413'; MU='#73726C'; GRID='#E8E6DC'; CARD='#F0EEE6'; LINE='#B9B6AB'; V11='#55534E'; CLAY='#D97757'; CLAY2='#F1D3C4'; CLAY4='#A8462B'
plt.rcParams.update({'font.family':'Inter','text.color':INK}); SER='Lora'
W,H=1600,1330
fig=plt.figure(figsize=(16,13.3),dpi=160,facecolor=BG); ax=fig.add_axes([0,0,1,1],facecolor=BG); ax.set_xlim(0,W); ax.set_ylim(0,H); ax.axis('off')
def T(x,y,s,size=11,color=INK,serif=False,weight='normal',ha='left',va='center',ls=1.4): ax.text(x,y,s,fontsize=size,color=color,fontfamily=SER if serif else 'Inter',fontweight=weight,ha=ha,va=va,linespacing=ls)
def box(x,y,w,h,fc=BG,ec=LINE,lw=1.1,dash=False,r=12): ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={r}',fc=fc,ec=ec,lw=lw,linestyle=(0,(4,3)) if dash else '-'))
def arrow(x1,y1,x2,y2,color=V11,lw=1.3): ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=13,lw=lw,color=color,shrinkA=0,shrinkB=0))
def line(xs,ys,color=V11,lw=1.3,dash=False): ax.add_line(Line2D(xs,ys,color=color,lw=lw,linestyle=(0,(4,3)) if dash else '-',solid_capstyle='round'))
def tang(y,so,ten,ghi):
    ax.add_patch(Circle((100,y),13,fc=INK,ec='none')); T(100,y-0.5,so,10.5,BG,weight='semibold',ha='center'); T(124,y,ten,17,serif=True); T(1130,y-1,ghi,10.5,MU,ha='right')
def khoi(x,y,w,h,nhan,chinh,phu,nm=MU,cm=INK,cs=16,**kw):
    box(x,y,w,h,**kw); T(x+16,y+h-23,nhan,10,nm,weight='medium'); T(x+16,y+h-56,chinh,cs,cm,serif=True); T(x+16,y+13,phu,9.6,MU,va='bottom')

T(88,1266,'Tinh chỉnh mô hình 30 tỷ tham số trên một MacBook 32 GB',29,serif=True)
T(88,1226,'Sơ đồ khối sau thẩm định · Qwen3-30B-A3B · QLoRA bằng MLX, không dùng GPU Nvidia · MacBook Pro M1 Max',12.5,MU)

# 1 Chọn nền
tang(1168,'1','Chọn nền','tải bản nén làm sẵn, đóng băng khi huấn luyện')
y1,h1=1010,128; xs1=[88,356,624,892]; w1=238
khoi(xs1[0],y1,w1,h1,'TRỌNG SỐ GỐC','61 GB · 16 bit','30,5 tỷ tham số, 96,9% nằm ở\nchuyên gia · không vừa máy',dash=True)
khoi(xs1[1],y1,w1,h1,'NỀN M1','14,0 GB · 3,67 bit','bộ định tuyến 3 bit · không\nchưng cất · nền yếu nhất')
khoi(xs1[2],y1,w1,h1,'NỀN M3 · BẢN 7/2025','17,2 GB · 4,5 bit','bộ định tuyến 8 bit ·\nQwen3-30B-A3B-Instruct-2507')
khoi(xs1[3],y1,w1,h1,'NỀN M2 · DWQ','17,2 GB · 4,5 bit','bộ định tuyến 4 bit ·\nchưng cất từ bản 6 bit')
arrow(xs1[0]+w1,y1+h1/2,xs1[1],y1+h1/2)
T(xs1[1],992,'Số bit đã gồm 0,5 bit cho thang và độ lệch của mỗi nhóm 64 trọng số. mlx-lm 0.32.2 mặc định giữ bộ định tuyến ở 8 bit.',9.3,MU)

# 2 Vòng huấn luyện
tang(942,'2','Vòng huấn luyện','chỉ bộ điều hợp LoRA được học')
y2,h2,w2=778,132,238; xs=[88,356,624,892]
khoi(xs[0],y2,w2,h2,'DỮ LIỆU','Bộ m17','1.154 mẫu · batch 1\nbài dài nhất 2.982 token')
khoi(xs[1],y2,w2,h2,'LƯỢT TIẾN','Qua nền đóng băng','8 trong 128 chuyên gia mỗi token\nkhoảng 3,0 tỷ tham số hoạt động')
khoi(xs[2],y2,w2,h2,'LƯỢT LÙI','Có điểm kiểm','gradient checkpoint theo lớp\nđổi thời gian lấy bộ nhớ')
khoi(xs[3],y2,w2,h2,'CẬP NHẬT','Chỉ LoRA','16 lớp cuối trên 48 lớp\nbộ định tuyến đóng băng',nm=CLAY4,cm=CLAY4,fc='#FBEFE9',ec=CLAY,lw=1.4)
for i in range(3): arrow(xs[i]+w2,y2+h2/2,xs[i+1],y2+h2/2)
cx2=xs[1]+w2/2; cx4=xs[3]+w2/2
line([cx4,cx4,cx2+40],[y2,750,750],color=CLAY,lw=1.4); arrow(cx2+40,750,cx2+40,y2,color=CLAY,lw=1.4); T((cx4+cx2+40)/2,736,'lặp 800 bước',10.5,CLAY4,ha='center')

# Nơi gắn LoRA
T(88,690,'Nơi gắn LoRA quyết định bộ nhớ',15,serif=True); T(1130,689,'tham số học · bộ nhớ cho tham số, gradient và Adam',10.5,MU,ha='right')
cau=[('A','Chỉ attention','hạng 16','4,5 triệu','0,07 GB'),('C','Attention và chuyên gia','hạng 4','70 triệu','1,1 GB'),('B','Attention và chuyên gia','hạng 16','281 triệu','4,5 GB')]
for i,(k,ten,hang,ts,bn) in enumerate(cau):
    x=88+i*352; box(x,612,338,56,fc=CARD,ec='none',r=10)
    T(x+18,640,k,19,CLAY4,serif=True); T(x+48,649,ten,11,INK,weight='medium'); T(x+48,630,hang,9.6,MU); T(x+322,649,ts,11,INK,ha='right'); T(x+322,630,bn,9.6,MU,ha='right')

# Bộ nhớ
T(88,572,'Đỉnh bộ nhớ ước tính trên 32 GB bộ nhớ hợp nhất',15,serif=True); T(1130,571,'chưa có số đo · dải gộp ước tính của bản thẩm định và phản biện',10.5,MU,ha='right')
bx,sc,bh=300,24.0,20
hang=[('Nền 14,0 GB · A',14.0,16.1,18.9),('Nền 14,0 GB · B',14.0,21.1,24.3),('Nền 17,2 GB · A',17.2,19.3,22.1),('Nền 17,2 GB · B',17.2,24.3,27.5)]
for r,(ten,nen,a,b) in enumerate(hang):
    y=514-r*34; T(88,y+bh/2,ten,11)
    ax.add_patch(Rectangle((bx,y),32*sc,bh,fc=GRID,ec='none')); ax.add_patch(Rectangle((bx,y),nen*sc,bh,fc=V11,ec='none'))
    ax.add_patch(Rectangle((bx+nen*sc,y),(a-nen)*sc,bh,fc=CLAY,ec='none')); ax.add_patch(Rectangle((bx+a*sc,y),(b-a)*sc,bh,fc=CLAY2,ec='none'))
    T(bx+32*sc+12,y+bh/2,f'{a:.1f}–{b:.1f} GB'.replace('.',','),10.5,CLAY4)
for g,nh in ((22.9,'giới hạn ghim nếu máy báo 2/3 RAM\n22,9 GB'),(25.8,'nếu máy báo 75% RAM\n25,8 GB')):
    gx=bx+g*sc; line([gx,gx],[404,542],color=INK,lw=1.1,dash=True)
T(bx+22.9*sc-6,388,'22,9 GB · giới hạn ghim nếu máy báo 2/3 RAM',9.6,INK,ha='right',weight='medium'); T(bx+25.8*sc+6,388,'25,8 GB · nếu máy báo 75%',9.6,INK,weight='medium')
for i,(c,s) in enumerate([(V11,'nền nén'),(CLAY,'tới mức ước tính thấp'),(CLAY2,'tới mức ước tính cao')]):
    x=88+[0,92,262][i]; ax.add_patch(Rectangle((x,360),11,11,fc=c,ec='none')); T(x+17,365.5,s,9.5,MU)
T(1130,365,'Cấu hình C nằm giữa A và B. Giới hạn ghim thật sẽ đọc trên máy ở bước A0.',9.6,MU,ha='right')

# 3 Cổng kiểm
tang(312,'3','Cổng kiểm','ngưỡng ghi trước khi đo')
y3,h3,w3=150,128,196; xs3=[88,306,524,742,960]; w3=[204,204,204,204,170]
ks=[('BƯỚC 0','Nền chưa học','sinh 194 đề để biết\nđiểm xuất phát'),('ĐO THỬ A0','30 bài dài nhất','đạt khi đỉnh ≤ 90% trần\nswap tăng ≤ 256 MB'),('HUẤN LUYỆN','800 bước','máy để yên suốt lượt chạy'),('SO VỚI 14B','Theo cặp, 194 đề','chênh dưới 6 điểm phần\ntrăm: chưa phân biệt được'),('GIAO','Bộ điều hợp rời','không trộn vào nền')]
for i,(a,b,c) in enumerate(ks):
    khoi(xs3[i],y3,w3[i],h3,a,b,c,cs=14.5)
    if i<4: arrow(xs3[i]+w3[i],y3+h3/2,xs3[i+1],y3+h3/2)
T(xs3[1]+2,128,'↳  không đạt: hạ chuỗi xuống 2.048 token',9.5,MU,va='top'); T(xs3[3]+2,128,'↳  không hơn 14B: dừng hướng 30 tỷ',9.5,MU,va='top')

# Cột phải
sx,sw=1180,332
box(sx,742,sw,442,fc=CARD,ec='none',r=16); T(sx+22,1150,'Đã kiểm trên mã nguồn',15.5,serif=True); T(sx+22,1124,'mlx-lm 0.32.2 · mlx 0.32.4 · bản đang cài trên máy',9.4,MU)
muc=['Không khai nơi gắn thì mlx-lm gắn LoRA\nvào mọi lớp, gồm 128 chuyên gia và\nbộ định tuyến: 282 triệu tham số',
     'Công thức đếm tham số khớp nhật ký\nthật của bản 14 tỷ: 25,690 triệu',
     'Khi huấn luyện, MLX ghim bộ nhớ tới\nmức Metal khuyến nghị cho máy',
     'Trộn bộ điều hợp vào nền sẽ lượng tử\nlại bằng làm tròn, mất phần đã học',
     'Bản 14,0 GB chỉ có 16,9% trọng số ở\n4 bit, còn lại 3 bit']
y=1086
for a in muc:
    n=a.count('\n')+1; ax.add_patch(Circle((sx+28,y-1),4.2,fc=CLAY,ec='none')); T(sx+44,y+8,a,10.6,INK,va='top',ls=1.42); y-=n*20+22
box(sx,150,sw,562,fc=CARD,ec='none',r=16); T(sx+22,678,'Kết luận sau thẩm định',15.5,serif=True)
kl=[('Dự kiến vừa máy','LoRA ở attention trên cả ba nền;\nnền 17,2 GB có thể sát giới hạn ghim',CLAY4),
    ('Sát trần hoặc vượt','LoRA hạng 16 ở chuyên gia: sát trần\ntrên nền 14,0 GB, vượt trên 17,2 GB',INK),
    ('Không khả thi','huấn luyện toàn bộ trọng số;\ntự chưng cất trên máy',MU),
    ('Chưa biết','có tốt hơn bản 14 tỷ hay không; tốc độ\nmỗi bước; giới hạn ghim của máy',MU)]
y=632
for i,(a,b,mau) in enumerate(kl):
    T(sx+22,y,a,14,mau,serif=True); T(sx+22,y-20,b,10.2,MU,va='top',ls=1.42)
    line([sx+22,sx+sw-22],[y-72,y-72],color='#DEDBCF',lw=0.9)
    y-=94
T(sx+22,208,'Nghiên cứu 10/2026 trên ba mô hình MoE\ncho thấy chỉ gắn ở attention cho kết quả\nthấp nhất, trong điều kiện khác xa dự án.\nVì vậy A là cấu hình đầu, chưa phải cuối.',9.6,MU,va='center',ls=1.45)

T(88,60,'Số đo thật trên máy: bản 8 tỷ đỉnh 8,73 GB, bản 14 tỷ đỉnh 13,04 GB (LoRA hạng 16, 16 lớp, chuỗi tới 3.072 token). Mọi con số cho mô hình 30 tỷ tham số là ước tính, chờ bước A0.\n'
   'Hội đồng phản biện là mô phỏng (AI đóng vai, không phải người thật). Thẩm định ngày 20/12/2026 · docs/tham_dinh_30b_macbook.md · github.com/nclamvn/vbhc-benchmark',9.5,MU,ls=1.5)
fig.savefig('docs/so_do_khoi_30b_ban_2.png',facecolor=BG); print('ok')
