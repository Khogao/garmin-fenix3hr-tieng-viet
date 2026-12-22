"""Đoạn mã ghép dấu tách rời (NFD) và đọc ký tự an toàn, đặt vào nhánh Shift-JIS không dùng của hàm 0x246ac."""
import struct,unicodedata
from vn import VN
CHO=0x24750;HET=0x247ae          # vùng nhánh Shift-JIS
MARK='\u0300\u0301\u0302\u0303\u0306\u0309\u031b\u0323'
def bang():
    """(ký tự, dấu) -> ký tự ghép; nhận mọi thứ tự dấu"""
    T={};tap={unicodedata.normalize('NFC',c) for c in VN}
    khoa=lambda c:(lambda d:(d[0],frozenset(d[1:])))(unicodedata.normalize('NFD',c))
    K={khoa(c):c for c in tap};K.update({(b,frozenset()):b for b in 'aeiouyAEIOUY'})
    for (b,ms),c in K.items():
        for m in MARK:
            r=K.get((b,ms|{m}))
            if m not in ms and r:T[ord(c),ord(m)]=ord(r)
    return b''.join(struct.pack('<3H',a,m&0x3f,r) for (a,m),r in sorted(T.items()))+b'\0\0\0\0',T
def bl(at,to):
    o=to-at-4;s=o<0;o&=0x1ffffff;j1=(o>>23&1)^1^s;j2=(o>>22&1)^1^s
    return struct.pack('<HH',0xF000|s<<10|(o>>12&0x3ff),0xD000|j1<<13|j2<<11|(o>>1&0x7ff))
def ma(dc_bang):
    A=[];nh={}
    def e(*h):A.extend(h)
    lab=lambda n:nh.__setitem__(n,len(A))
    e(0xB5F0,0x4604,0x460D);e(('bl',0x6e8d0),None);e(0x4606)              # push; r4=p; r5=&out; giải mã; r6=số byte
    lab('lap');e(0x19A3,0x781A,0x2ACC,('b',1,'xong'),0x785A,0x6829,('lit',7)) # byte kế = 0xCC? r2=byte sau, r1=ký tự
    lab('tim');e(0x883B,0x2B00,('b',0,'xong'),0x428B,('b',1,'qua'),0x887B,0x3380,0x4293,('b',0,'thay'))
    lab('qua');e(0x3706,('b',14,'tim'))
    lab('thay');e(0x88BB,0x602B,0x3602,('b',14,'lap'))
    lab('xong');e(0x4630,0xBDF0)
    if (CHO+2*len(A))%4:e(0xBF00)
    L=len(A);out=b''
    for i,h in enumerate(A):
        at=CHO+2*i
        if h is None:continue
        if isinstance(h,int):out+=struct.pack('<H',h)
        elif h[0]=='bl':out+=bl(at,h[1])
        elif h[0]=='lit':out+=struct.pack('<H',0x4800|h[1]<<8|((CHO+2*L-((at+4)&~3))//4))
        else:
            o=(nh[h[2]]-i-2)
            out+=struct.pack('<H',0xE000|(o&0x7ff) if h[1]==14 else 0xD000|h[1]<<8|(o&0xff))
    out+=struct.pack('<I',dc_bang);assert CHO+len(out)<=HET,len(out);return out
def va(fw,dc_bang):
    """fw: bytearray tính từ địa chỉ 0x1000"""
    p=lambda a:a-0x1000
    def doi(a,cu,moi):assert fw[p(a):p(a)+len(cu)]==cu,(hex(a),fw[p(a):p(a)+len(cu)].hex());fw[p(a):p(a)+len(moi)]=moi
    doi(0x24720,bytes.fromhex('15d0'),struct.pack('<H',0xD000|((0x247fe-0x24724)//2)))        # font Shift-JIS: dừng, không vẽ
    m=ma(dc_bang);fw[p(0x2474e):p(HET)]=(b'\x00\xbf'+m).ljust(HET-0x2474e,b'\0')
    doi(0x246f6,bl(0x246f6,0x6e8d0),bl(0x246f6,CHO))
    doi(0x246fc,struct.pack('<H',0x4630)+bl(0x246fe,0x6ebe4),b'\x00\xbf'*3)                     # tiến đúng số byte đã đọc
    doi(0x6e964,bytes.fromhex('0ab1'),struct.pack('<H',0xE001))                                 # cho emoji đi qua
if __name__=='__main__':
    b,T=bang();print('cặp',len(T),'byte bảng',len(b));m=ma(0x1e6000)
    from capstone import *
    for i in Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(m,CHO):print(hex(i.address),i.mnemonic,i.op_str)
    print(len(m),'/',HET-CHO)
