"""Dựng bộ chữ Hán cho vùng nhớ 0x89 (256 KB): out/hanzi.bin. Chạy trên Windows, trong tools: python han_font.py
Nét lấy từ font Windows, vẽ 1 bit/điểm trong ô 17x17. Chữ phồn thể không có hình riêng thì dùng hình giản thể."""
import sys,struct,ctypes,zlib
from PIL import Image,ImageDraw,ImageFont
CO=17;VUNG=0x40000;DAU=16;KHOI=329;MOT=(CO*CO+7)//8   # 328 khối 64 chữ từ U+4E00, khối 329 là U+3000..U+303F
FONTS=('C:/Windows/Fonts/msyh.ttc',18),('C:/Windows/Fonts/simsun.ttc',16)
def k(c):return c-0x4E00 if 0x4E00<=c<0xA000 else c-0x3000+0x5200 if 0x3000<=c<0x3040 else None
def gb(a,b):
    o=[]
    for x in range(a,b):
        for y in range(0xA1,0xFF):
            try:o.append(ord(bytes((x,y)).decode('gb2312')))
            except UnicodeDecodeError:pass
    return o
def gian(c):
    f=ctypes.windll.kernel32.LCMapStringEx;b=ctypes.create_unicode_buffer(4)
    f.argtypes=[ctypes.c_wchar_p,ctypes.c_uint,ctypes.c_wchar_p,ctypes.c_int,ctypes.c_wchar_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p]
    n=f('zh-CN',0x02000000,chr(c),1,b,4,None,None,None);return ord(b.value) if n==1 else c
_F={}
def net(c,kieu=0):
    p,s=FONTS[kieu]
    if (p,s) not in _F:_F[p,s]=ImageFont.truetype(p,s)
    q=Image.new('1',(40,48),0);ImageDraw.Draw(q).text((8,8),chr(c),font=_F[p,s],fill=1)
    x0,y0={0:(8,11),1:(8,7)}[kieu]
    b=q.getbbox()
    if b and kieu==0:                                   # canh cho trọn ô
        if b[2]>x0+CO:x0=b[2]-CO
        if b[3]>y0+CO:y0=b[3]-CO
        if b[0]<x0:x0=b[0]
        if b[1]<y0:y0=b[1]
    return [[1 if q.getpixel((x0+x,y0+y)) else 0 for x in range(CO)] for y in range(CO)],b
def nen(px):
    v=0
    for i in range(CO*CO):v|=px[i//CO][i%CO]<<i
    return v.to_bytes(MOT,'little')
def chon():
    b1=gb(0xB0,0xD8);b2=gb(0xD8,0xF8);dau=[c for c in range(0x3001,0x3018) if c not in(0x3004,0x3005,0x3006,0x3007)]+[0x3007,0x3005]
    phon=[]
    for a in range(0xA4,0xF9):
        for b in list(range(0x40,0x7F))+list(range(0xA1,0xFF)):
            try:c=ord(bytes((a,b)).decode('big5'))
            except UnicodeDecodeError:continue
            if k(c) is not None and c not in phon:phon.append(c)
    return b1,b2,dau,phon
def dung():
    b1,b2,dau,phon=chon();co=set(b1)|set(b2)
    thuong={c for c in phon[:5401]}                      # 5.401 chữ thường dùng của Big5
    gp={gian(c) for c in thuong}
    uu=dau+b1+sorted(b2,key=lambda c:(c not in thuong and c not in gp))
    can=lambda n,al:DAU+10*KHOI+2*(n+al)+MOT*n
    ds=list(dict.fromkeys(uu));
    def lien(ds):
        s=set(ds);return {c:gian(c) for c in phon if c not in s and gian(c) in s and gian(c)!=c}
    while True:
        al=lien(ds)
        if can(len(ds),len(al))<=VUNG:break
        ds.pop()
    # còn chỗ thì thêm chữ phồn thể thường dùng chưa có cách hiện
    s=set(ds)|set(al)
    for c in phon[:5401]:
        if c in s:continue
        if can(len(ds)+1,len(al))>VUNG:break
        ds.append(c);s.add(c)
    ID={c:i for i,c in enumerate(ds)};M={**ID,**{c:ID[t] for c,t in al.items()}}
    vt=sorted(M,key=k);ix=bytearray();bang=bytearray();j=0
    for kh in range(KHOI):
        bits=0;r=j
        while j<len(vt) and k(vt[j])>>6==kh:bits|=1<<(k(vt[j])&63);bang+=struct.pack('<H',M[vt[j]]);j+=1
        ix+=struct.pack('<HQ',r,bits)
    assert j==len(vt)
    T=DAU+len(ix);G=T+len(bang)
    than=bytes(ix+bang)+b''.join(nen(net(c)[0]) for c in ds)
    out=struct.pack('<4sIII',b'HAN1',zlib.crc32(than),T,G)+than   # đồng hồ nạp lại khi 16 byte này đổi, nên mã kiểm phải theo nội dung;assert len(out)<=VUNG
    return out,ds,al,dict(b1=len(b1),mat_b2=[chr(c) for c in b2 if c not in M],phon=len(phon),phon_co=sum(c in M for c in phon),phon_thuong=sum(c in M for c in phon[:5401]))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    o,ds,al,tk=dung();open('../out/hanzi.bin','wb').write(o)
    print(len(o),'/',VUNG,'hình',len(ds),'phồn thể mượn hình',len(al));print({a:(b if not isinstance(b,list) else (len(b),''.join(b[:60]))) for a,b in tk.items()})
    tran=[chr(c) for c in ds if (lambda b:b and (b[2]-b[0]>CO or b[3]-b[1]>CO))(net(c)[1])];print('chữ to hơn ô',len(tran),''.join(tran[:40]))
