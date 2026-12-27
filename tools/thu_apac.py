"""Phép thử chữ và menu của bản APAC Anh–Việt: chạy mã máy thật trong Unicorn, so với bản v5.8. Dùng: python thu_apac.py [ra.png]"""
import sys,struct,json,random,time,unicodedata
from PIL import Image
import font;from vn import VN
from thu_o_tep import *
D=json.load(open('../out/apac/dia-chi.json'));KQ={int(k):v for k,v in D['font'].items()}
AP.update(doc_chu=0x13A1E0,ve=0x13CC3E,ve_menu=0x13CC60,cp=0x20000D74,lang=0x2001A76B,cpidx=0x33E60,chuoi=0xDDE38,nap=0xCE624,quet=0xA26C4,ngat=0xF3F84,het=0x1FFF3000)
QT.update(doc_chu=0x246AC,ve=0x151806)
class Ch(Dh):
    def __init__(s,k,f=None):super().__init__(k,f if f is not None else bytearray(FF*0x800000))
    def chu(s,f,b,cp=0xfde9):
        u=s.u;S=0x20001000 if 0 else 0x1fff8000;P=0x1fff7f00;u.mem_write(S,b+b'\0'+b'\xa5'*16);u.mem_write(P,struct.pack('<I',S));o=[]
        while True:
            r=s.goi(s.k['doc_chu'],f,P,P+4,P+8,cp)
            if not r:break
            a,w=struct.unpack('<II',u.mem_read(P+4,8));h=struct.unpack('<H',u.mem_read(f+0x16,2))[0];st=(w*2+7)//8;assert r==2
            x,_=font.dec(bytes(u.mem_read(a,min(st*h*2+64,0x200000-a))),(st*h+3)//4);o.append((w,x[:st*h]));assert len(o)<400
        return o,struct.unpack('<I',u.mem_read(P,4))[0]-S
    def ve(s,f,b,cp=None,x=2,W=218,H=40):
        u=s.u;s.hp=0x1fff9000;K=0x20028000;GC=0x1fff7000;BM=0x1fff7100;st=(W+7)//8*4;u.mem_write(K,FF*(st*H));u.mem_write(0x1fff8000,b+b'\0'*8)
        u.mem_write(BM,struct.pack('<IHHBBHHHII',K,W,H,4,0,0,st,0,0,0));g=bytearray(0x80);p=lambda o,v,k='<H':struct.pack_into(k,g,o,v)
        p(0x30,x);p(0x2e,struct.unpack('<H',u.mem_read(f+0x18,2))[0]);p(0x1e,H);p(0x20,W);p(0x26,15);p(0x28,0);p(0x38,BM,'<I')
        for o in(0x50,0x52,0x54,0x56):p(o,0x1000)
        u.mem_write(GC,bytes(g))
        if cp:u.mem_write(s.k['cp'],struct.pack('<H',cp))
        s.goi(s.k['ve_menu'] if cp else s.k['ve'],GC,f,0x1fff8000,0,2);d=bytes(u.mem_read(K,st*H));im=Image.new('L',(W,H))
        im.putdata([(d[y*st+x//2]>>(4*(x&1))&15)*17 for y in range(H) for x in range(W)]);return im
if __name__=='__main__':
    t0=time.time();loi=0
    def kt(t,d):
        global loi;loi+=not d;print('ĐẠT ' if d else 'LỖI ',t,flush=True)
    a,q=Ch(AP),Ch(QT);font.set_table(q.fw);random.seed(5);N=lambda s:unicodedata.normalize('NFD',s)
    v='Chị Nguyễn hỏi: tối nay ăn phở được không? ĐƯỜNG ƯỚT, Ổ KHÓA ỄNH “ok” – 5°…'
    for n in range(5):
        fa,fq=KQ[n],font.FONTS[n]+0x1000;h=struct.unpack('<H',a.u.mem_read(fa+0x16,2))[0]
        A=''.join(map(chr,range(32,127)))+''.join(VN);x,y=a.chu(fa,A.encode())[0],q.chu(fq,A.encode())[0]
        kt(f'cỡ {h}: 95 ký tự Anh và {len(VN)} chữ Việt giống hệt v5.8',x==y and len(x)==len(A))
        kt(f'cỡ {h}: câu thường và câu gửi kiểu dấu tách rời',a.chu(fa,v.encode())[0]==q.chu(fq,v.encode())[0]==a.chu(fa,N(v).encode())[0])
        s=N(v).encode()+' 😊 中 한'.encode();ok=all(a.chu(fa,s[:k])[1]==k+1 for k in range(len(s)+1))
        for _ in range(80):
            b=bytes(random.choice((random.randrange(1,256),0xCC,0xE1,0xF0,0x65)) for _ in range(random.randrange(1,24)));ok&=a.chu(fa,b)[1]==len(b)+1
        kt(f'cỡ {h}: tin cắt cụt, tin rác không làm đọc lố',ok)
    # --- ngôn ngữ
    LN=open('../out/apac/vietnam.ln2','rb').read();BM=struct.unpack_from('<128H',a.fw,0x18E864-0x1000);giai=lambda b:''.join(chr(c) if c<128 else chr(BM[c-128]) for c in b)
    for l in range(8):
        a.u.mem_write(AP['lang'],bytes([l]));i=a.goi(AP['cpidx']);c=struct.unpack_from('<H',a.fw,0x1DC9A6-0x1000+2*i)[0]
        if l in(0,6):kt('bảng mã khi chọn '+('English','Tiếng Việt')[l==6],c==(1253 if l==6 else 1252))
    f=bytearray(FF*0x2000000);z=Dh(QT,f);z.goi(QT['dau']);z.goi(QT['gan']);import re
    class Nap(Ch):
        def __init__(s,k,f):Ch.__init__(s,k,f)
    # v5.8 nạp câu chữ của nó trước, như trên đồng hồ thật
    LQ=open('../out/vietnam.ln2','rb').read();assert z.ghi_tep('0:\\VQ.LN2',LQ)==0
    def ten8(u,ad,sz,g):
        if b'Text' in bytes(u.mem_read(u.reg_read(R[1]),24)):u.mem_write(0x1fff3380,b'0:\\VQ.LN2\0');u.reg_write(R[1],0x1fff3380)
    def cau8(d):
        o=[]
        for i in range(1,2400,7):d.u.mem_write(0x1fff8000,bytes(256));d.goi(0x1046A4,i,0x1fff8000,200);o.append(bytes(d.u.mem_read(0x1fff8000,256)).split(b'\0')[0])
        return o
    z.u.hook_add(UC_HOOK_CODE,ten8,begin=QT['mo'],end=QT['mo']);z.goi(0x94D90,15);C8=cau8(z);cho8=bytes(f[0x490000:0x4a0000]);assert cho8!=FF*0x10000
    m=Nap(AP,f);m.goi(AP['dau']);m.goi(AP['gan'])
    # thư mục Garmin\\Text: tạo bằng cách đặt tệp ở gốc và chỉ hàm mở tệp tới đó
    assert m.ghi_tep('0:\\VI.LN2',LN)==0;mo_=[]
    def doiten(u,ad,sz,g):
        p=u.reg_read(R[1]);t=bytes(u.mem_read(p,48)).split(b'\0')[0]
        if b'Text' in t:
            mo_.append(t)
            if t==b'0:\\Garmin\\Text\\vietnam.ln2':u.mem_write(0x1fff3380,b'0:\\VI.LN2\0');u.reg_write(R[1],0x1fff3380)
    m.u.hook_add(UC_HOOK_CODE,doiten,begin=AP['mo'],end=AP['mo']);m.u.mem_write(AP['lang'],b'\x06');ngoai=bytes(f[0x490000:0x4c7000]);n0=len(m.xoa_)
    X=[];g_=m.xoa
    khoi={0xE72DC:lambda ad,*_:X.append(ad) or f.__setitem__(slice(ad&~0xffff,(ad&~0xffff)+0x10000),FF*0x10000) or 1}
    m.u.hook_add(UC_HOOK_CODE,lambda u,ad,z_,g:m.ngoai(khoi[0xE72DC]),begin=0xE72DC,end=0xE72DC)
    m.hp=0x1fff9000;m.goi(AP['quet']);kt('chép tệp ngôn ngữ vào ngăn, chỉ mở tệp vietnam.ln2: '+str(sorted({x.decode()[15:] for x in mo_ if x.endswith(b'vietnam.ln2')})),bytes(f[0x470008:0x470008+len(LN)])==LN)
    kt('chỉ xóa trong 0x450000..0x490000: '+str(sorted({hex(x) for x in X})),all(0x450000<=x<0x490000 for x in X) and bytes(f[0x490000:0x4c7000])==ngoai)
    m.hp=0x1fff9000;m.goi(AP['nap'],6);T={}
    # số thứ tự câu trong firmware: tra mã khóa qua bảng 0x19c718 như đồng hồ (so bằng nội dung)
    CAU=[l.split(b'\t',1) for l in LN.split(b'\n')[1:] if b'\t' in l];gt={}
    for k,x in CAU:gt.setdefault(x.replace(b'\\n',b'\n'),k)
    def lay(i,dai=200):m.u.mem_write(0x1fff8000,bytes(256));m.goi(AP['chuoi'],i,0x1fff8000,dai);return bytes(m.u.mem_read(0x1fff8000,256)).split(b'\0')[0]
    L=[lay(i) for i in range(1,0x9c3)];viet=sum(x in gt for x in L);print('    ví dụ:',[giai(x) for x in L if any(c>127 for c in x)][:14])
    kt(f'{viet} trên {len(L)} câu của firmware lấy ra đúng câu trong tệp tiếng Việt',viet>2200)
    m.u.mem_write(AP['cp'],struct.pack('<H',1253))
    # quay về v5.8: khởi động (đọc lại câu chữ), rồi chép và xóa vùng ERR_RAM như firmware gốc vẫn làm
    b8=Dh(QT,f);b8.goi(QT['dau']);b8.goi(QT['gan']);b8.u.hook_add(UC_HOOK_CODE,ten8,begin=QT['mo'],end=QT['mo'])
    try:b8.goi(0x94DC4,dem=20_000_000);r=cau8(b8)
    except Exception as e:r=[e]
    kt('quay về v5.8: khởi động không treo, câu chữ còn nguyên',r==C8 and bytes(f[0x490000:0x4a0000])==cho8)
    if len(sys.argv)>1:
        dong=[(2,'Chị Hằng: tối nay ăn phở nhé'.encode(),0),(3,'Meeting at 3pm, ok?'.encode(),0),(1,'ĐƯỜNG ƯỚT, đi chậm thôi!'.encode(),0)]+[(3,x,1253) for x in L if giai(x) in('Cài đặt','Hoạt động','Ngôn ngữ')][:3]+[(4,x,1253) for x in L if giai(x) in('Chạy bộ','Bơi bể')][:1]
        o=Image.new('L',(218,40*len(dong)),255)
        for i,(n,b,c) in enumerate(dong):o.paste(a.ve(KQ[n],b,c or None),(0,40*i))
        o.resize((654,o.height*3),0).save(sys.argv[1])
    print('TỔNG LỖI',loi,'| %.0f s'%(time.time()-t0))
