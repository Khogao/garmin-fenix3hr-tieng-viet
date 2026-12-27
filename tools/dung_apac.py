"""Dựng bản APAC Anh–Việt: nền là firmware fenix 3 HR Trung Quốc 5.40, chữ và câu Việt lấy từ bản v5.8, giữ ổ tệp của máy quốc tế.
Cần goc/fenix3HR_K26_CHN_regionfileonly__540.rgn (tải từ download.garmin.com/software/) và out/GUPDATE.RGN (v5.8). Ra out/apac/.
Chạy trong tools: python dung_apac.py"""
import struct,subprocess,os,sys,hashlib,re
sys.stdout.reconfigure(encoding='utf-8')
import font,ghep_dau,emoji
from enc import one
from ghep_dau import bl
from vn import VN
T='../out/apac';os.makedirs(T,exist_ok=True)
G=open('../goc/fenix3HR_K26_CHN_regionfileonly__540.rgn','rb').read();assert hashlib.sha256(G).hexdigest().startswith('32f858329e48cce9')
V8=open('../out/GUPDATE.RGN','rb').read()[0x3c:];QT=open('../goc/GUPDATE-goc-5.60.RGN','rb').read()[0x3c:]
fw=bytearray(G[0x78:]);CN=bytes(fw);p=lambda a:a-0x1000
def doi(a,cu,moi):
    cu=bytes.fromhex(cu) if isinstance(cu,str) else cu
    assert CN[p(a):p(a)+len(cu)]==cu,(hex(a),CN[p(a):p(a)+len(cu)].hex());fw[p(a):p(a)+len(moi)]=moi
u32=lambda *x:struct.pack('<%dI'%len(x),*x)
def bw(at,to):b=bytearray(bl(at,to));b[3]&=~0x40;return bytes(b)
def movw(rd,v):return struct.pack('<HH',0xF240|(v>>11&1)<<10|v>>12,(v>>8&7)<<12|rd<<8|v&255)
def la_movw(a,v):
    h,l=struct.unpack_from('<HH',CN,p(a));assert h&0xfbf0==0xf240 and ((h&15)<<12|(h>>10&1)<<11|(l>>12&7)<<8|l&255)==v,(hex(a),hex(v));return l>>8&15
# ---------- 1. font
font.set_table(V8)
A=[0x1EC540,0x1F22A4];B=[0x1F6860,0x1FFE00];C=[0x1DF60C,0x1E72B8]            # font chữ cũ của APAC; chỗ trống; bốn font số có chữ thường
assert not any(CN[p(0x1F6851):p(0x1FFE00)])
SO=[(0x1DF60C,0x1D4030),(0x1E2B7C,0x1D56E4),(0x1E4AC0,0x1D6610),(0x1E6120,0x1D706C)]
GON=[0xA0,0xB0]+[ord(c) for c in '–—‘’“”…•€\u202f\u2009\u2011\u2212']
LAT=[ord(c) for c in 'çñüöäßåøæëïîôûœÇÑÜÖÄÅØ€£¥©®™']
_K={}
def nen_ky(px):
    """thử nhiều cách nén hơn enc.encode, cho hai cỡ nhỏ nhất vừa chỗ"""
    q=str(px)
    if q not in _K:
        h,w=len(px),len(px[0]);st=(w*2+7)//8;v=0
        for y in range(h):
            for x in range(w):v|=px[y][x]<<(8*st*y+2*x)
        _K[q]=min((one(v,st*h*8,a,b) for a in range(2,9) for b in(2,3,4,5,6,8,10,12,16,24)),key=len)
    return _K[q]
def nhe(n,ts):
    """font đủ chữ Anh, Việt, dấu câu và các emoji trong ts, nhặt hình từ font thứ n của v5.8"""
    a=font.FONTS[n];f=font.Font(V8,a);co={c for s,e,_ in f.r for c in range(s,e+1)}
    emo={c for t in emoji.TEN for c in map(ord,emoji.TEN[t][1])};giu=[]
    for c in sorted(co):
        i=f.idx(c)
        if i==0 or f.g[i]==f.g[0]:continue                                     # hình 0: không có chữ
        t=chr(c)
        if 32<=c<127 or t in VN or c in GON or n in(2,3) and (0x300<=c<0x370 or c in emoji.TRONG or c in(0xB7,0xD7,0xBD,0xAB,0xBB,0xB1) or 0x2000<=c<0x20C0 and c not in emo or t in emoji.CO_SAN or c in LAT):giu.append(c)
        elif c in emo and any(t in map(str,emoji.TEN[x][1]) for x in ts):giu.append(c)
    H={};bl_=bytearray();off=[]
    def hinh(i):
        o,_,w=f.g[i];b=f.data[o:]
        if (o,w) not in H:
            px,k=font.unpack(f,i);H[o,w]=(len(bl_),w);bl_.extend(min(b[:k],nen_ky(px),key=len) if n<2 else b[:k])
        return H[o,w]
    z=hinh(0);m={c:hinh(f.idx(c)) for c in giu};R=[]
    for c in giu:
        if R and c-R[-1][1]<=3:R[-1][1]=c
        else:R.append([c,c])
    bl_+=b'\0'*8;gt=[z];rs=[]
    for s,e in R:rs.append((s,e,len(gt)));gt+=[m.get(c,z) for c in range(s,e+1)]
    rt=struct.pack('<HHIII',12,0,16+12*len(rs),0,len(rs))+b''.join(struct.pack('<3I',*x) for x in rs)
    g=b''.join(struct.pack('<HBB',o&0xffff,0x80|o>>16,w) for o,w in gt)
    b=bytearray(V8[a:a+f.rt]);struct.pack_into('<4I',b,4,f.rt+len(rt)+len(g)+len(bl_),f.rt,f.rt+len(rt),f.rt+len(rt)+len(g))
    return bytes(b+rt+g+bl_),len(giu)
def dat(v,b,ten,k=4):
    v[0]=(v[0]+k-1)//k*k;a=v[0];assert a+len(b)<=v[1],(ten,'hết chỗ',a+len(b)-v[1]);fw[p(a):p(a)+len(b)]=b;v[0]+=len(b);return a
def tro(cu,moi):
    n=0
    for i in range(0,len(CN)-3,4):
        if CN[i:i+4]==u32(cu):fw[i:i+4]=u32(moi);n+=1
    assert n,hex(cu);return n
for v in(A,C):fw[p(v[0]):p(v[1])]=bytes(v[1]-v[0])
for cu,qt in SO:
    f=font.Font(QT,qt);tro(cu,dat(C,QT[qt:qt+f.size],'font số'))
CU=[0x1F1774,0x1F0A7C,0x1EF938,0x1EE4AC,0x1EC540];VUNG={2:C,3:A,4:B,1:B,0:B};KQ={}
UT=list(emoji.TEN)
def lay(n,v,chua):
    ts=[t for t in UT];bo=list(emoji.BO_TRUOC)
    while True:
        b,k=nhe(n,ts)
        if (v[0]+3)//4*4+len(b)+chua<=v[1] or not ts:break
        ts.remove(next((t for t in bo if t in ts),ts[-1]))
    return b,k,ts
nho={n:len(nhe(n,[])[0]) for n in range(5)}
for n,chua in((2,0),(3,1800),(4,nho[1]+nho[0]+16),(1,nho[0]+8),(0,0)):
    b,k,ts=lay(n,VUNG[n],chua);a=dat(VUNG[n],b,f'font {n}');tro(CU[n],a);KQ[n]=a;f=font.Font(bytes(fw),p(a));print('cỡ',f.h,'ký tự',k,'emoji',len(ts),'/',len(UT),'byte',len(b),'ở',hex(a))
# ---------- 2. mã thêm
open(T+'/bang_dau.bin','wb').write(ghep_dau.bang()[0])
DC=(A[0]+7)&~7
subprocess.run(['rustc','--target','thumbv7em-none-eabi','-C','opt-level=z','-C','lto=fat','-C','codegen-units=1','-C','panic=abort','-C','relocation-model=static','-C','link-arg=-Tapac.ld','-C',f'link-arg=--defsym=DIA_CHI={DC:#x}','-C','link-arg=--no-gc-sections','-C','link-arg=--entry=doc','-o','../../out/apac/apac.elf','apac.rs'],cwd='apac',check=True)
def elf(q):
    e=open(q,'rb').read();u=lambda f,o:struct.unpack_from('<'+f,e,o);so,=u('I',32);n,sx=u('HH',48);S=[u('10I',so+40*i) for i in range(n)]
    X=[s for s in S if s[2]&2 and s[5]];assert len(X)==1 and X[0][3]==DC;sy=next(s for s in S if s[1]==2);st=S[sy[6]][4];D={}
    for o in range(sy[4],sy[4]+sy[5],16):
        a=u('IIIBBH',o);k=st+a[0];D[e[k:e.index(b'\0',k)].decode()]=a[1]&~1
    return e[X[0][4]:X[0][4]+X[0][5]],D
ma,D=elf(T+'/apac.elf');A[0]=DC;dat(A,ma,'mã');print('mã',len(ma),'byte; còn trống A,B,C',[v[1]-v[0] for v in(A,B,C)])
# ---------- 3. đọc chữ
doi(0x13A22C,bl(0x13A22C,0xF148),bl(0x13A22C,D['doc']));doi(0x13A232,b'\x28\x46'+bl(0x13A234,0xF3E8),b'\x00\xbf'*3)      # tiến đúng số byte đã đọc
doi(0xF1DC,'0ab1',struct.pack('<H',0xE001))                       # cho emoji đi qua
# ---------- 4. ngôn ngữ
doi(0x18E864,QT[0x17AB14:0x17AB14+8],V8[0x17AB14:0x17AB14+256])                 # bảng chữ Việt, thay bảng 1253
assert struct.unpack_from('<10H',CN,p(0x1DC9A6))[2:4]==(0x4e4,0x4e5)
doi(0x33E60,CN[p(0x33E60):p(0x33E60)+4],bw(0x33E60,D['bang_ma']))
doi(0x197C77,'0000010203030404050607 07'.replace(' ',''),bytes([6,6])*6)      # vùng bán nào cũng chỉ có thứ tiếng số 6
doi(0x1A46E8,b'Bahasa\0',b'Bahasa\0');TEN=dat(B if B[1]-B[0]>40 else A,'Tiếng Việt\0'.encode(),'tên');doi(0x1A3904+48,u32(0x1A46E8),u32(TEN))
doi(0x1DBCB0,b'0:\\Garmin\\Text\\bahasa.ln2\0',b'0:\\Garmin\\Text\\vietnam.ln2\0');doi(0x1DA74C+28,u32(0x1DBCCA),u32(0x194BCC))
for a in(0x1DBE30,0x1DBE3C):doi(a+10,'6a03',struct.pack('<H',0x4e4))           # bàn phím nhập chữ
# ---------- 5. bộ nhớ ngoài: ổ tệp như máy quốc tế; hai ngăn ngôn ngữ 128 KB dùng 0x450000..0x490000 (vùng ERR_RAM cũ).
# Không được chạm 0x490000..0x4a0000: đó là chỗ bản quốc tế cất câu chữ, đọc lúc khởi động; có rác ở đó thì nó tính ra địa chỉ sai và treo.
R=0x1C6AD8
def vung(i,cu,moi):doi(R+12*i,u32(*cu),u32(*moi))
vung(7,(0x56,0x490000,0xC0000),(0x56,0x450000,0x40000));vung(9,(0x89,0x450000,0x40000),(0x89,0x450000,0));vung(11,(0x53,0x1100000,0xF00000),(0x53,0x4C7000,0x1B39000))
vung(13,(0xA3,0x5D0000,0x1000),(0xA3,0x447000,0x1000));vung(14,(0xA1,0x600000,0xB00000),(0xA1,0x447000,0));vung(15,(0xA2,0x5D1000,0x2F000),(0xA2,0x447000,0))
for a,t in((0x3B4A4,1),(0x3B4F6,1),(0xA2732,10),(0xCE706,3),(0xE73D0,2)):doi(a,struct.pack('<HH',0xF44F,0x3040|t<<8),struct.pack('<HH',0xF44F,0x3000|t<<8))   # cỡ ngăn 0x30000 thành 0x20000
assert os.path.getsize('../out/vietnam.ln2')+8<0x20000
RET=b'\x70\x47'
doi(0x97D14,CN[p(0x97D14):p(0x97D14)+10],bytes.fromhex('0ab1 0120 1070 0020 7047'.replace(' ','')))      # font rời: luôn "có đủ", không cần cài
doi(0x20CE8,CN[p(0x20CE8):p(0x20CE8)+2],RET);doi(0x16DD38,CN[p(0x16DD38):p(0x16DD38)+2],RET)              # không ghi, không chép ERR_RAM.bin
doi(0x38860,'224a',RET)                                                        # không bao giờ xóa ổ tệp vì số phiên bản cũ
S=0x1B39;L=0xBE3B
doi(0x3A400,'b4f5706f',bw(0x3A400,D['so1']));doi(0x117AF8,'b0f5706f',bw(0x117AF8,D['so2']));doi(0x145492,'baf5706f',bw(0x145492,D['so3']));doi(0x145858,'b6f5706f',bw(0x145858,D['so4']));doi(0x117B1E,'a3f57063',bw(0x117B1E,D['tru']))
fw[p(0x117B24):p(0x117B28)]=movw(la_movw(0x117B24,0xF0FE),0x10000-S-2)
for a in(0x3A408,0x117B16,0x145046,0x1458C8,0x145D48):fw[p(a):p(a)+4]=movw(la_movw(a,0x68AB),L-1)
for a in(0x100842,0x1453AE,0x1454E2):fw[p(a):p(a)+4]=movw(la_movw(a,0x68AC),L)
doi(0x1457DA,'b5f5f07f',QT[p(0xE510A):p(0xE510A)+4])
for a,q in((0x14D7BE,0xEA794),(0x14DC5C,0xEADD8)):doi(a,CN[p(a):p(a)+4],QT[p(q):p(q)+4])
doi(0x14D796,CN[p(0x14D796):p(0x14D796)+4],bw(0x14D796,D['dau_o']))              # format: các số còn lại
doi(0x14D81A,'6ff05302',bytes.fromhex('4ff03b02'));doi(0x14D824,'6822',b'\xbe\x22');fw[p(0x14D834):p(0x14D838)]=movw(la_movw(0x14D834,0x68A4),0xBE33)
doi(0x14D83E,CN[p(0x14D83E):p(0x14D83E)+6],QT[p(0xEA814):p(0xEA814)+6])
doi(0x3A53E,'782c',b'\xda\x2c');doi(0x3A546,'792b',b'\xdb\x2b')                 # số từ 32 bit của bảng sector: 120 thành 218
# bảng sector cần 872 byte thay vì 480: chỉ dời riêng bảng sang cuối vùng RAM cấp phát (vùng đó bớt 0x3a0 byte).
# Không dời cả khối biến: nhiều hàm khác dùng chung địa chỉ gốc 0x20013ab0 để tới biến của chúng.
BIT=0x2002F300
for a in(0x3A560,0xE72D0,0x1458BC):doi(a,u32(0x20013AB0+0x114),u32(BIT))
for a,cu,x in((0x145430,'d3f81411','b1'),(0x145436,'c3f81411','b2'),(0x1454C0,'d0f81401','b3'),(0x145608,'d2f81421','b4'),(0x14D7BA,'04f58a70','b5'),(0x14DC60,'04f58a70','b6')):doi(a,cu,bw(a,D[x]))
la_movw(0x4D104,0x8E98);doi(0x4D104,movw(3,0x8E98),movw(3,0x8E98-0x3A0))
# ---------- 6. mã máy 2413 như cũ, để đồng hồ chịu nhận và sau này cài lại được bản quốc tế
for a in(0x3530c,0x35c82,0x35ec0,0x35f92,0x3b79a,0x3bac2,0x3bc6a,0x7a426,0x7a442,0x86050,0x87a68,0xa7674,0x10913a,0x15daac,0x15f256,0x16decc):fw[p(a):p(a)+4]=movw(la_movw(a,2473),2413)
n=0
for m in re.finditer(b'006-B2473-00',CN):fw[m.start():m.start()+12]=b'006-B2413-00';n+=1
print('chuỗi mã máy',n)
struct.pack_into('<HH',fw,len(fw)-6,2413,560)
fw[-1]=(fw[-1]-sum(fw))&255
o=open('../out/GUPDATE.RGN','rb').read()[:0x3c]+bytes(fw);open(T+'/GUPDATE.RGN','wb').write(o)
# ---------- 7. câu menu
l=open('../out/vietnam.ln2','rb').read().split(b'\n');open(T+'/vietnam.ln2','wb').write(b'\n'.join([b'006-D5595-06|v'+l[0].split(b'|v')[1]]+l[1:]))
import json;json.dump({'font':KQ,**{k:D[k] for k in('doc','bang_ma')}},open(T+'/dia-chi.json','w'))
print('XONG sha',hashlib.sha256(o).hexdigest()[:16],'| khác bản APAC gốc',sum(a!=b for a,b in zip(CN,fw)),'byte')
