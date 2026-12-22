"""Bước 2: từ out/tam/buoc-1.RGN, sửa phần đọc chữ của thông báo và thêm hình emoji, ký hiệu vào 5 font. Ra out/GUPDATE.RGN.
Chạy qua dung_firmware.sh."""
import sys,struct,os,hashlib;sys.path.insert(0,'../tools')
import font,emoji
from enc import encode
from vn import V,VN
from pix import F as FG
R=open('../out/tam/buoc-1.RGN','rb').read();fw=bytearray(R[0x3c:]);old=bytes(fw);font.set_table(old)
# --- 1. bộ giải mã UTF-8 (0x6e8d0): ký tự trên U+FFFF không bị đổi thành U+FFFD nữa
import ghep_dau
BANG,CAP=ghep_dau.bang()
# --- 2. bảng mã menu: đổi 8 chữ hoa không câu nào dùng lấy 8 chữ còn thiếu
BM=0x17ab14;bang=list(struct.unpack_from('<128H',old,BM))
for bo_,them in zip('ẲẼẺĨỠŨÕÈ','ỪỮỰỲỸỴỹỵ'):bang[bang.index(ord(bo_))]=ord(them)
struct.pack_into('<128H',fw,BM,*bang)
KT={}
for t,(_,cs) in emoji.TEN.items():
    for c in cs:
        assert ord(c) not in KT,('trùng',c,t,KT[ord(c)]);KT[ord(c)]=t
UT=list(emoji.TEN)                            # thứ tự ưu tiên khi thiếu chỗ
KQ=[]
for n,fg in enumerate(FG):
    f=font.Font(old,fg.a);v=V(fg)
    cps=[c for s,e,_ in f.r for c in range(s,e+1)]
    giu=[c for c in cps if not(0x100<=c<0x250 and chr(c) not in VN) and c not in emoji.THAY]
    hinh={};bo=[]
    def dl(i):                                # byte nén của hình cũ, cắt đúng độ dài
        b=f.data[f.g[i][0]:];x,k=font.unpack(f,i);return min(b[:k],encode(x),key=len),f.g[i][2]
    H=[(dl(0))];M={}                          # danh sách hình khác nhau; ký tự -> số hình
    seen={}
    for c in giu:
        i=f.idx(c);k=seen.get(i)
        if k is None:
            b,w=dl(i);k=seen[i]=len(H);H.append((b,w))
        M[c]=k
    can_them=len(BANG)+4 if n==4 else 0        # bảng ghép dấu nằm ở đuôi font cỡ 38
    trong=len(H);z=[[0] for _ in range(f.h)];H.append((encode(z),1))
    for c in emoji.TRONG:M[c]=trong
    for c,x in emoji.CO_SAN.items():
        if ord(c) not in M:M[ord(c)]=M[ord(x)]
    day=v.base+1;top=day-emoji.PX[n]
    px={}
    for t in UT:
        g=emoji.ve(t,n);w=len(g[0])+2;P=[[0]*w for _ in range(f.h)]
        for y,r in enumerate(g):P[max(0,top)+y][1:1+len(r)]=r
        px[t]=P
    enc={t:(encode(px[t]),len(px[t][0])) for t in UT}
    def xep(ts):
        h=list(H);m=dict(M)
        for t in ts:
            h.append(enc[t]);m.update({c:len(h)-1 for c,x in KT.items() if x==t})
        G=[]                                  # nhóm liên tiếp; lấp khe <=2 bằng hình 0
        for c in sorted(m):
            if G and c-G[-1][1]<=3:G[-1][1]=c
            else:G.append([c,c])
        bl=bytearray();off={}
        for i,(b,w) in enumerate(h):off[i]=(len(bl),w);bl+=b
        bl+=b'\0'*8
        gt=[0];rs=[]
        for s,e in G:
            rs.append((s,e,len(gt)));gt+=[m.get(c,0) for c in range(s,e+1)]
        rt=struct.pack('<HHIII',12,0,16+12*len(rs),0,len(rs))+b''.join(struct.pack('<3I',*x) for x in rs)
        g=b''.join(struct.pack('<HBB',off[i][0]&0xffff,0x80|(off[i][0]>>16),off[i][1]) for i in gt)
        return rt,g,bytes(bl),m,len(rs)
    ts=list(UT)
    while True:
        rt,g,bl,m,ng=xep(ts);can=f.rt+len(rt)+len(g)+len(bl)+can_them
        if can<=f.size:break
        t=next(x for x in emoji.BO_TRUOC if x in ts);ts.remove(t);bo.append(t)
    b=bytearray(old[f.a:f.a+f.size]);struct.pack_into('<II',b,0xc,f.rt+len(rt),f.rt+len(rt)+len(g))
    b[f.rt:]=(rt+g+bl).ljust(f.size-f.rt,b'\0');assert len(b)==f.size
    if n==4:
        q=(f.size-len(BANG))&~3;assert not any(b[q:]);b[q:q+len(BANG)]=BANG;DC=0x1000+f.a+q
    fw[f.a:f.a+f.size]=b
    KQ.append((m,ts,px));print('cỡ',f.h,'nhóm',ng,'mục',len(g)//4,'byte',can,'/',f.size,'emoji',len(ts),'bỏ vì hết chỗ:',bo)
ghep_dau.va(fw,DC)
fw[-1]=(fw[-1]-sum(fw))&255
new=bytes(fw)
# --- kiểm: tra chữ đúng như code đồng hồ (0x247ae + 0xca118), rồi so hình
def tra(a,c):
    u=lambda o:struct.unpack_from('<I',new,o)[0];q=a+u(a+8);assert struct.unpack_from('<H',new,q)[0]==12
    r1,r2=0,u(q+0xc)-1
    while r1<r2:
        r0=(r2+r1)>>1
        if u(q+12*r0+0x14)>=c:r2=r0
        else:r1=r0+1
    x=q+12*r1;i=(u(x+0x18)+c-u(x+0x10))&0xffff if u(x+0x10)<=c<=u(x+0x14) else 0
    e=a+u(a+0xc)+4*i;lo,fl,w=struct.unpack_from('<HBB',new,e);assert fl&0x80
    p=a+u(a+0x10)+(lo|(fl&0x7f)<<16);h=struct.unpack_from('<H',new,a+0x16)[0];st=(w*2+7)//8
    r,_=font.dec(new[p:p+st*h*2+64],(st*h+3)//4);return [[(r[y*st+k//4]>>(2*(k%4)))&3 for k in range(w)] for y in range(h)]
for n,fg in enumerate(FG):
    f=font.Font(old,fg.a);m,ts,px=KQ[n];dem=0
    assert struct.unpack_from('<H',new,fg.a+0x16)[0]==f.h
    for c in m:
        if c in KT:want=px[KT[c]]
        elif chr(c) in emoji.CO_SAN and f.idx(c) is None:want=font.unpack(f,f.idx(ord(emoji.CO_SAN[chr(c)])))[0]
        elif c in emoji.TRONG:want=[[0]]*f.h
        else:want=font.unpack(f,f.idx(c))[0]
        assert tra(fg.a,c)==want,(f.h,hex(c));dem+=1
    assert all(ord(c) in m for c in VN);assert tra(fg.a,0x1F9FF)==font.unpack(f,0)[0]
    print('cỡ',f.h,'tra lại đúng',dem,'ký tự')
ok=[(BM,BM+256),(0x6d964,0x6d966),(0x236f6,0x236fa),(0x236fc,0x23702),(0x23720,0x23722),(0x2374e,0x237ae),(len(new)-1,len(new))]+[(fg.a,fg.a+fg.size) for fg in FG]
sai=[i for i in range(len(new)) if new[i]!=old[i] and not any(a<=i<b for a,b in ok)];assert not sai and len(new)==len(old) and sum(new)&255==0
o=R[:0x3c]+new;open('../out/GUPDATE.RGN','wb').write(o);print('ĐẠT sha',hashlib.sha256(o).hexdigest()[:16])
