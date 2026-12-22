"""Bước 1: từ out/tam/buoc-0.RGN, vẽ lại hình các chữ Việt ghép. Ra out/tam/buoc-1.RGN. Chạy qua dung_firmware.sh."""
import sys,struct,os,json,hashlib;sys.path.insert(0,'../tools')
import font
from pix import F as FG
from enc import encode
from vn import VN
from vn2 import V2
R=open('../out/tam/buoc-0.RGN','rb').read();fw=bytearray(R[0x3c:]);old=bytes(fw);font.set_table(old)
assert sum(old)&255==0;tong=0
for fg in FG:
    f=font.Font(old,fg.a);v=V2(fg);bl=bytearray();gt=bytearray()
    moi={f.idx(ord(c)):c for c in VN if ord(c)>127 and (fg.idx(ord(c)) is None or c in 'âêôÂÊÔ')};assert None not in moi
    dung=max(x[2]+x[1]-x[0] for x in f.r)+1
    for i in range(dung):
        if i in moi:
            px=v.compose(moi[i]);assert len(px)==f.h;b=encode(px);w=len(px[0])
        else:b,w=f.raw(i),f.g[i][2]
        if i==dung-1 and i not in moi:b=f.data[f.g[i][0]:][:font.unpack(f,i)[1]+4]   # chữ cuối: mục sau nó là mục độn
        gt+=struct.pack('<HBB',len(bl)&0xffff,0x80|(len(bl)>>16),w);bl+=b
    gt+=gt[:4]*(f.ng-dung);assert len(gt)==f.bm-f.gt and f.bm+len(bl)<=f.size,(f.bm+len(bl),f.size)
    fw[f.a+f.gt:f.a+f.bm]=gt;fw[f.a+f.bm:f.a+f.size]=bl.ljust(f.size-f.bm,b'\0');tong+=len(moi)
    print(hex(f.a),'thay',len(moi),'chữ; byte',f.bm+len(bl),'/',f.size)
fw[-1]=(fw[-1]-sum(fw))&255
# kiểm: ngoài vùng hình của 5 font (và byte tổng kiểm cuối) không đổi byte nào; mọi chữ khác giống hệt; chữ mới giải nén đúng
vung=[(fg.a+font.Font(old,fg.a).gt,fg.a+fg.size) for fg in FG]
sai=[i for i in range(len(fw)-1) if fw[i]!=old[i] and not any(a<=i<b for a,b in vung)];assert not sai,sai[:5]
for fg in FG:
    a=font.Font(old,fg.a);b=font.Font(bytes(fw),fg.a);v=V2(fg)
    for s,e,g in b.r:
        for c in range(s,e+1):
            q=font.unpack(b,b.idx(c))[0];ch=chr(c)
            assert q==(v.compose(ch) if ch in VN and c>127 and (fg.idx(c) is None or ch in 'âêôÂÊÔ') else font.unpack(a,a.idx(c))[0]),(hex(fg.a),ch)
assert sum(fw)&255==0 and len(fw)==len(old)
os.makedirs('../out/tam',exist_ok=True);o=R[:0x3c]+bytes(fw);open('../out/tam/buoc-1.RGN','wb').write(o)
print('ĐẠT; thay',tong,'hình; sha',hashlib.sha256(o).hexdigest()[:16])
