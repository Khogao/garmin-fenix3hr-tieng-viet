"""Chạy mã máy của bản Anh–Hoa–Việt trong Unicorn (bộ mô phỏng chip ARM): nạp bộ chữ, rồi đọc tin Anh, Hoa, Việt ở 5 cỡ chữ.
Chạy trong tools: python thu_han.py. Bộ nhớ ngoài và tệp được giả lập; mọi phần còn lại là mã thật."""
import sys,struct,random,time
from unicorn import *;from unicorn.arm_const import *
sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'.')
import font,han_font,dung_3_han
FW=open('../out/han/GUPDATE.RGN','rb').read()[0x3c:];CU=open('../out/GUPDATE.RGN','rb').read()[0x3c:];HZ=open('../out/hanzi.bin','rb').read()
_,D=dung_3_han.dich();font.set_table(FW);FT=[a+0x1000 for a in font.FONTS]
R=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3];HEAP=0x20010000;O=0x2002ff48
class May:
    def __init__(s,fw,tep=None,vung=None):
        u=s.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS);u.mem_map(0,0x200000);u.mem_write(0x1000,fw);u.mem_map(0x1fff0000,0x40000)
        s.tep=tep;s.vung=bytearray(vung or b'\xff'*0x40000);s.nk=[];s.cat=None;s.hong=0;s.malloc=True
        for a,f in {0x1045cc:s.doc,0x10f98:s.ghi,0x10d468:s.xoa,0x946b0:s.mo,0x94a84:s.dong,0x12b4cc:s.doct,0x11df3c:s.cap,0x8638c:s.tra}.items():
            u.hook_add(UC_HOOK_CODE,lambda u,a,z,g,f=f:s.ngoai(f),begin=a,end=a)
        s.thap=0x20030000;u.hook_add(UC_HOOK_MEM_WRITE,s.nhin)
        s.ngoaile=[]
    def nhin(s,u,kieu,a,n,v,g):
        sp=u.reg_read(UC_ARM_REG_SP);s.thap=min(s.thap,sp)
        if not(HEAP<=a and a+n<=HEAP+512 or a==O or sp-64<=a<0x20009000 or 0x20006000<=a<0x20007000 or a in(0x2002fff0,) or 0x20000100<=a<0x20000110):s.ngoaile.append((hex(a),n))
    def ngoai(s,f):
        a=[s.u.reg_read(x) for x in R];lr=s.u.reg_read(UC_ARM_REG_LR)
        r=f(*a);s.u.reg_write(R[0],r&0xffffffff)
        for x in(R[1:]+[UC_ARM_REG_R12]):s.u.reg_write(x,0xdeadbeef)
        s.u.reg_write(UC_ARM_REG_PC,lr)
    def doc(s,v,o,n,p):
        assert v==0x89
        if s.hong or o+n>0x40000:return 0
        s.u.mem_write(p,bytes(s.vung[o:o+n]));return 1
    def ghi(s,v,o,n,p):
        assert v==0x89 and o+n<=0x40000,(v,o,n)
        if s.cat is not None:
            s.cat-=1
            if s.cat<0:raise EOFError
        b=s.u.mem_read(p,n)
        for i in range(n):s.vung[o+i]&=b[i]                 # flash chỉ đổi 1 thành 0
        s.nk.append(('ghi',o,n));return 1
    def xoa(s,v,*_):assert v==0x89;s.vung[:]=b'\xff'*0x40000;s.nk.append(('xoa',));return 1
    def mo(s,f,ten,kieu,_):
        t=bytes(s.u.mem_read(ten,40)).split(b'\0')[0];assert t==b'0:\\GARMIN\\TEXT\\hanzi.bin' and kieu==1
        s.vt=0;s.nk.append(('mo',));return 0 if s.tep is not None else 4
    def dong(s,*_):s.nk.append(('dong',));return 0
    def doct(s,f,p,n,da):b=s.tep[s.vt:s.vt+n];s.vt+=len(b);s.u.mem_write(p,b);s.u.mem_write(da,struct.pack('<I',len(b)));return 0
    def cap(s,n,*_):assert n==512;s.nk.append(('cap',));s.u.mem_write(HEAP,b'\xa5'*512);return HEAP if s.malloc else 0
    def tra(s,p,*_):assert p==HEAP;s.nk.append(('tra',));return 0
    def goi(s,a,*ds):
        s.u.reg_write(UC_ARM_REG_SP,0x20008ff0)
        for x,v in zip(R,ds):s.u.reg_write(x,v)
        if len(ds)>4:s.u.mem_write(0x20008ff0,struct.pack('<I',ds[4]))
        s.u.reg_write(UC_ARM_REG_LR,0x1fff0001);s.u.emu_start(a|1,0x1fff0000,count=5_000_000);assert s.u.reg_read(UC_ARM_REG_PC)==0x1fff0000
        return s.u.reg_read(R[0])
    def nap(s):s.goi(0x165b34);return struct.unpack('<I',s.u.mem_read(O,4))[0]
    def chu(s,f,b):
        u=s.u;u.mem_write(0x20001000,b+b'\0'+b'\xa5'*16);u.mem_write(0x20000100,struct.pack('<I',0x20001000));o=[]
        while True:
            r=s.goi(0x246ac,f,0x20000100,0x20000104,0x20000108,0xfde9)
            if not r:break
            a,w=struct.unpack('<II',u.mem_read(0x20000104,8));h=struct.unpack('<H',u.mem_read(f+0x16,2))[0];st=(w*2+7)//8
            assert r==2;x,_=font.dec(bytes(u.mem_read(a,min(st*h*2+64,0x20030000-a))),(st*h+3)//4);o.append((w,x[:st*h]));assert len(o)<400
        return o,struct.unpack('<I',u.mem_read(0x20000100,4))[0]-0x20001000
def menu():
    """menu tiếng Hoa: vẽ câu trong china.ln2 theo bảng mã chung (0x20000d50 = UTF-8), kể cả câu bị cắt giữa chữ"""
    import ve_that;v=ve_that.Ve(FW,tep=HZ);v.nap();ok=n=0
    for l in open('../out/china.ln2','rb').read().split(b'\n')[5:2400:60]:
        b=l.split(b'\t',1)[1].replace(b'\\n',b' ')[:36]
        for x in(b,b[:-1]):
            n+=1;a=v.ve_dong(FT[2],x);v.u.mem_write(0x20000d50,struct.pack('<H',65001));ok+=a.tobytes()==v.ve_dong(FT[2],x,goi=0x151828).tobytes() and a.getextrema()[0]==0
    kt(f'menu tiếng Hoa: {ok}/{n} câu vẽ đúng theo bảng mã UTF-8, kể cả câu bị cắt',ok==n)
def ngat(m):
    """hàm ngắt dòng 0x11b05c của đồng hồ: chữ UTF-32, tối đa 190 điểm một dòng"""
    m.u.mem_write(0x1fff8000,bytes(0x2000));f=FT[2];doc=[];g=m.doc
    def d(*a):doc.append(1);return g(*a)
    m.doc=d
    for ten,t in(('Hoa','您的快递已到达小区门口，请尽快下楼领取。如有问题请联系快递员，谢谢！明天上午十点我们在机场等你。'),('trộn','Phi ơi, 明天十点在机场见 nhé, đừng trễ 谢谢你 see you'),('Việt','Chị Nguyễn hỏi tối nay ăn phở được không, nhớ trả lời sớm')):
        m.u.mem_write(0x20006000,bytes(0x1000));m.u.mem_write(0x20006000,(t+'\0').encode('utf-32-le'))
        m.u.mem_write(0x20008ff0,struct.pack('<4I',190,9,1,0x20006800))
        r=m.goi(0x11b05c,0x20006000,0,f,0);o=bytes(m.u.mem_read(0x20006800,0x800)).decode('utf-32-le').split('\0')[0]
        D=o.split('\n');w=[sum(x for x,_ in m.chu(f,x.encode())[0]) for x in D];print('   ',ten,r,'dòng',list(zip(D,w)))
        kt(f'ngắt dòng tiếng {ten}: đủ chữ, không dòng nào rộng quá 190',o.replace('\n','').replace(' ','')==t.replace(' ','') and max(w)<=190 and len(D)>2)
    m.doc=g
loi=0
def kt(t,d):
    global loi;loi+=not d;print('ĐẠT ' if d else 'LỖI ',t,flush=True)
if __name__=='__main__':
    t0=time.time()
    # --- nạp
    m=May(FW,HZ);kt('nạp lần đầu: vùng nhớ khớp từng byte, bật chữ Hán',m.nap()==HEAP and m.vung[:len(HZ)]==HZ and m.nk[-1]==('dong',));kt('nạp không ghi ra ngoài bộ đệm và ngăn xếp',not m.ngoaile);V=bytes(m.vung)
    a=May(FW,HZ,V);kt('khởi động lại: không xóa, không ghi',a.nap()==HEAP and not any(x[0] in('ghi','xoa') for x in a.nk))
    a=May(FW,None,V);kt('xóa tệp sau khi nạp: chữ Hán vẫn còn',a.nap()==HEAP)
    a=May(FW,None);kt('không có tệp: tắt chữ Hán, trả lại bộ nhớ',a.nap()==0 and a.nk[-1]==('tra',))
    a=May(FW,b'rac'*400);kt('tệp sai: không xóa vùng nhớ',a.nap()==0 and ('xoa',) not in a.nk)
    a=May(FW,HZ);a.malloc=False;kt('hết bộ nhớ RAM: bỏ qua',a.nap()==0)
    a=May(FW,HZ);a.hong=1;kt('đọc bộ nhớ ngoài lỗi: tắt chữ Hán',a.nap()==0)
    n=len([x for x in m.nk if x[0]=='ghi']);ok=1
    for c in (0,1,7,n//2,n-2,n-1):
        a=May(FW,HZ);a.cat=c
        try:a.nap();ok=0
        except Exception:pass
        b=May(FW,HZ,a.vung);ok&=b.nap()==HEAP and b.vung[:len(HZ)]==HZ
    kt(f'mất điện giữa chừng ở 6 chỗ trong {n} lần ghi: lần sau tự nạp lại đúng',ok)
    H2=HZ[:4]+struct.pack('<I',99)+HZ[8:];a=May(FW,H2,V);kt('tệp bản mới hơn: tự thay',a.nap()==HEAP and a.vung[:len(H2)]==H2)
    # --- hình
    _,ds,al,_=han_font.dung();M={**{c:c for c in ds},**al};random.seed(1)
    def mong(c,h,asc):
        g=han_font.net(M[c])[0];tr=min(max(asc-14,0),h-17);o=bytearray(5*h)
        for y in range(17):
            for x in range(17):
                if g[y][x]:o[(tr+y)*5+x//4]|=3<<(2*(x%4))
        return 18,bytes(o)
    for n,f in enumerate(FT):
        h,asc=struct.unpack_from('<HH',FW,f-0x1000+0x16);L=sorted(M) if n==2 else random.sample(sorted(M),700);sai=[]
        for i in range(0,len(L),100):
            p=L[i:i+100];o,_=m.chu(f,''.join(map(chr,p)).encode());sai+=[chr(c) for c,x in zip(p,o) if x!=mong(c,h,asc)]+['?']*(len(o)!=len(p))
        kt(f'cỡ {h}: {len(L)} chữ Hán đúng hình, đúng chỗ',not sai)
        c5=May(CU);T=['Chị Hằng: 7:30 tối nay ăn phở nhé 😊','Hello, meeting at 3pm…','ĐƯỜNG ƯỚT Ổ KHÓA','x\ufffdy 한 ไทย ع','']
        kt(f'cỡ {h}: tin Anh, Việt, emoji giống hệt v5.8',all(m.chu(f,t.encode())==c5.chu(f,t.encode()) for t in T))
        tr='你好, Phi! Tối nay 在机场见。ＡＢ！';a,_=m.chu(f,tr.encode());b,_=m.chu(f,'AB!'.encode());kt(f'cỡ {h}: trộn ba thứ tiếng; chữ toàn khổ ＡＢ！ thành AB!',a[-3:]==b and len(a)==len(tr) and a[0]==mong(ord('你'),h,asc))
        s='你好 Tối 機場'.encode();ok=1
        for k in range(len(s)+1):
            o,doc=m.chu(f,s[:k]);ok&=doc==k+1
        for _ in range(60):
            s=bytes(random.choice((random.randrange(1,256),0xE4,0xE5,0xBD,0xA0)) for _ in range(random.randrange(1,20)));o,doc=m.chu(f,s);ok&=doc==len(s)+1
        kt(f'cỡ {h}: tin bị cắt cụt và tin rác không làm đọc lố',ok)
    m.hong=1;kt('bộ nhớ ngoài lỗi lúc vẽ: chữ Hán thành khoảng trống, không treo',len(m.chu(FT[2],'你好 a'.encode())[0])==4);m.hong=0
    kt('chữ Hán hiếm không có hình: khoảng trống rộng bằng một chữ',m.chu(FT[2],'\u9fbf'.encode())[0]==[(18,bytes(130))] and 0x9fbf not in M)
    ngat(m);menu()
    kt('mọi lần ghi đều trong bộ đệm',not m.ngoaile);print('ngăn xếp dùng nhiều nhất',0x20008ff0-m.thap,'byte |',m.ngoaile[:3]);print('TỔNG LỖI',loi,'| %.0f giây'%(time.time()-t0))
