"""Bước 0: từ firmware gốc, đưa chữ Việt vào 5 font và mở mục ngôn ngữ Tiếng Việt. Ra out/tam/buoc-0.RGN. Chạy qua dung_firmware.sh."""
import struct,os
from pix import d as ORG,F
from enc import encode
from vn import V,VN
fw=bytearray(ORG)
# --- mục ngôn ngữ số 15: bảng chữ, tên trong menu, bộ chữ, đường dẫn tệp
BANG='ÀÁÂÃÊÌÍÒÔÙÚÝàáâãèéêìíòóôõùúýĂăĐđ' \
     '\u00a0ĩƠơƯưẠạẢảẤấẦầẨẩ°ẫẬậẮắẰằẳẴẵẶặẹẽẾ' \
     'ếỀềỂểỆệỈỉỊịỌọỏỐốỒồỔổỗỘộỚớỜờởỡỢợỤ' \
     'ụủỨứừỬửữựỳỶỷẲẪÉÈẼẻẺẸễỄĨÓÕỎỖỠỞũŨỦ'
assert len(BANG)==128
u=lambda o:struct.unpack_from('<I',ORG,o)[0]
struct.pack_into('<128H',fw,0x17ab14,*map(ord,BANG))
fw[0x18ed3c:0x18ed4d]='Tiếng Việt'.encode().ljust(17,b'\0')
fw[0x1d033c:0x1d0346]=ORG[0x1d0288:0x1d0292]                 # bộ chữ nhập liệu như tiếng Anh
# tên tệp vietnam.ln2 ghi vào chuỗi dài đúng bằng nó của mục 18; hai mục đổi con trỏ cho nhau
P15,P18=0x191630,0x19163c;assert u(P18)==0x193c0e and u(P15)==0x193bbd
fw[0x192c0e:0x192c29]=b'0:\\Garmin\\Text\\vietnam.ln2\0';struct.pack_into('<II',fw,P15,u(P18),struct.unpack_from('<I',ORG,P15+4)[0]);struct.pack_into('<I',fw,P18,u(P15))
# --- font: bỏ hình chữ ngoài hệ Latin (U+0370 đến U+052F) lấy chỗ cho chữ Việt, giữ nguyên kích thước font
BO=lambda c:0x370<=c<0x530
for f in F:
    v=V(f);giu={c:g+c-s for s,e,g in f.r for c in range(s,e+1) if not BO(c)}
    G=[(f.raw(0),f.g[0][2])];cm={}
    for c in sorted(list(giu)+[ord(c) for c in VN if ord(c) not in giu]):
        cm[c]=len(G)
        if c in giu:G.append((f.raw(giu[c]),f.g[giu[c]][2]))
        else:
            px=v.glyph(chr(c));G.append((encode(px),len(px[0])))
    cm[0x20AB]=cm[0x111]                              # ₫ dùng hình chữ đ
    R=[]
    for c in sorted(cm):
        if R and R[-1][1]==c-1 and R[-1][2]+c-R[-1][0]==cm[c]:R[-1][1]=c
        else:R.append([c,c,cm[c]])
    assert len(R)<=39 and len(G)<=f.ng,(len(R),len(G))
    bl=bytearray();gt=bytearray()
    for b,w in G:gt+=struct.pack('<HBB',len(bl)&0xffff,0x80|(len(bl)>>16),w);bl+=b
    gt+=gt[:4]*(f.ng-len(G));assert f.bm+len(bl)<=f.size
    b=bytearray(ORG[f.a:f.a+f.size]);m=struct.pack('<HHIII',12,0,16+12*len(R),0,len(R))+b''.join(struct.pack('<3I',*x) for x in R)
    b[f.rt:f.gt]=m.ljust(f.gt-f.rt,b'\0');b[f.gt:f.bm]=gt;b[f.bm:]=bl.ljust(f.size-f.bm,b'\0');fw[f.a:f.a+f.size]=b
    print('cỡ',f.h,'hình',len(G),'byte',f.bm+len(bl),'/',f.size)
fw[-1]=(fw[-1]-sum(fw))&255                                  # tổng byte chia hết cho 256
os.makedirs('../out/tam',exist_ok=True);open('../out/tam/buoc-0.RGN','wb').write(open('../goc/GUPDATE-goc-5.60.RGN','rb').read(0x3c)+bytes(fw));print('ĐẠT bước 0')
