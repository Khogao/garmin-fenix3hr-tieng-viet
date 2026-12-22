"""Bảng câu dịch và cách đo độ rộng, dùng chung cho các công cụ khác."""
import sys,json,struct,unicodedata;sys.path.insert(0,'../tools')
_L=[l.split('\t') for l in open('../dich/cau-dich.tsv',encoding='utf8').read().split('\n')[1:] if l]
assert all(len(l)==3 for l in _L),'mỗi dòng phải đủ 3 cột: khóa, Anh, Việt'
EN={k:e for k,e,_ in _L};VI={k:unicodedata.normalize('NFC',v) for k,_,v in _L};assert len(EN)==len(_L),'trùng khóa'
_g=json.load(open('../goc/gioi-han.json',encoding='utf8'));GH=_g['khoa'];PT=set(_g['phan_tram'])
# bảng chữ 128 ô của mục Tiếng Việt trong firmware: byte 0x80-0xFF -> chữ
BANG=struct.unpack_from('<128H',open('../out/GUPDATE.RGN','rb').read(),0x3c+0x17ab14)
_d=open('../goc/GUPDATE-goc-5.60.RGN','rb').read()[0x3c:];_F=0x1f2240;_C={}
for _i in range(struct.unpack_from('<I',_d,_F+0x30)[0]):
    a,b,g=struct.unpack_from('<3I',_d,_F+0x34+12*_i)
    for c in range(a,b+1):_C[c]=g+c-a
def _cw(c):
    c=unicodedata.normalize('NFD',c.replace('đ','d').replace('Đ','D'))[0];return _d[_F+0x208+4*_C.get(ord(c),_C[ord('a')])+3]
def rong(t):
    """độ rộng (pixel) ở font cỡ 22; \\n là xuống dòng"""
    return max(sum(_cw(c) for c in l) for l in t.split('\\n'))
def rong_toi_da(k):
    """rộng nhất mà các bản dịch chính hãng của Garmin từng dùng ở chỗ này"""
    return max(rong(EN[k]),GH.get(k,[0])[0])
def doc(p):
    r={}
    for l in open(p,'rb').read().split(b'\n')[1:]:
        if l:k,v=l.split(b'\t',1);r[k.decode()[4:]]=''.join(chr(x) if x<128 else chr(BANG[x-128]) for x in v)
    return r
