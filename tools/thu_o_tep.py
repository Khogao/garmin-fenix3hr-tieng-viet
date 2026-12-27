"""Phép thử ổ tệp của bản APAC: firmware quốc tế tạo ổ và ghi tệp vào bộ nhớ ngoài giả lập 32 MB, rồi firmware APAC đã chỉnh mở lại ổ đó, và ngược lại.
Mọi mã quản lý ổ đều là mã máy thật, chạy trong Unicorn. Chạy trong tools: python thu_o_tep.py"""
import sys,struct,random,time
from unicorn import *;from unicorn.arm_const import *
sys.stdout.reconfigure(encoding='utf-8')
R=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3];FF=b'\xff'
QT=dict(tep='../out/GUPDATE.RGN',data=(0x1fdac8,0x122c),bang=0x1cedec,hang=13,doc=0x1045cc,ghi=0x10f98,xoa=0x10d388,trong=0x10d720,khoa=(0x10e0c,0x11618,0x6f634),chet=0x1101c,log=0x128b70,dau=0xa3828,gan=0xead94,dinh=0xea74c,mo=0x946b0,dong=0x94a84,docf=0x12b4cc,ghif=0x12cdd0,cap=0x11df3c,xin=0xdb1bc,khoa2=0xa06a4,tra=(0x8638c,0x86398))
AP=dict(tep='../out/apac/GUPDATE.RGN',data=(0x1f5648,0x120c),bang=0x1c6ad8,hang=16,doc=0xddd60,ghi=0x20cb0,xoa=0xe7188,trong=0xe756c,khoa=(0x20b24,0x21330,0x117378),chet=0x20d34,log=0xffe0c,dau=0x38340,gan=0x14dc18,dinh=0x14d774,mo=0x101528,dong=0x105d6c,docf=0x10341c,ghif=0x104f8c,cap=0x134134,xin=0x8e40c,khoa2=0x36554,tra=(0x57548,0x57554))
class Dh:
    def __init__(s,k,flash):
        s.k=k;s.f=flash;u=s.u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS);fw=s.fw=open(k['tep'],'rb').read()[0x3c:]
        u.mem_map(0,0x200000);u.mem_write(0x1000,fw);u.mem_map(0x1fff0000,0x40000);u.mem_map(0x40000000,0x100000);u.mem_map(0xe0000000,0x100000)
        a,n=k['data'];u.mem_write(0x20000000,fw[a-0x1000:a-0x1000+n])
        s.v={}
        for i in range(k['hang']):
            d,b,z=struct.unpack_from('<III',fw,k['bang']-0x1000+12*i);s.v[d&255]=(b,z)
        s.hp=0x1fff4000;s.nk=[];s.chet=[];s.xoa_=[];s.gh=[]
        H={k['doc']:s.doc,k['ghi']:s.ghi,k['xoa']:s.xoa,k['trong']:s.trong,k['log']:lambda *a:s.nk.append(a) or 0,k['chet']:lambda *a:s.chet.append(a) or 0,k['cap']:lambda n,*_:s.xin(n),k['xin']:lambda n,*_:s.xin(n),k['khoa2']:lambda h,*_:h}
        for x in k['khoa']+k['tra']:H[x]=lambda *_:0
        s.u.hook_add(UC_HOOK_MEM_UNMAPPED,lambda u,k,a,n,v,g:print('địa chỉ sai',hex(a),'pc',hex(u.reg_read(UC_ARM_REG_PC)),'lr',hex(u.reg_read(UC_ARM_REG_LR))) or False)
        H.update({x:f for x,f in s.them().items()})
        for x,f in H.items():u.hook_add(UC_HOOK_CODE,lambda u,a,z,g,f=f:s.ngoai(f),begin=x,end=x)
    def them(s):return {}
    def ngoai(s,f):
        a=[s.u.reg_read(x) for x in R];lr=s.u.reg_read(UC_ARM_REG_LR);r=f(*a);s.u.reg_write(R[0],(r or 0)&0xffffffff);s.u.reg_write(UC_ARM_REG_PC,lr)
    def xin(s,n):p=s.hp;s.hp+=(n+15)&~7;assert s.hp<0x20000000;return p
    def tim(s,v,o,n):
        b,z=s.v.get(v&255,(None,0));return None if b is None or o+n>z else b+o
    def doc(s,v,o,n,p):
        a=s.tim(v,o,n)
        if a is None:return 0
        s.u.mem_write(p,bytes(s.f[a:a+n]));return 1
    def ghi(s,v,o,n,p):
        a=s.tim(v,o,n)
        if a is None:return 0
        b=s.u.mem_read(p,n);s.f[a:a+n]=(int.from_bytes(s.f[a:a+n],'little')&int.from_bytes(b,'little')).to_bytes(n,'little');s.gh.append((a,n));return 1
    def xoa(s,a,*_):a&=~0xfff;s.f[a:a+0x1000]=FF*0x1000;s.xoa_.append(a);return 1
    def trong(s,a,n,*_):return int(s.f[a:a+n]==FF*n)
    def goi(s,a,*ds,dem=200_000_000):
        s.u.reg_write(UC_ARM_REG_SP,0x1fff3f00)
        for x,v in zip(R,ds):s.u.reg_write(x,v)
        if len(ds)>4:s.u.mem_write(0x1fff3f00,struct.pack('<%dI'%(len(ds)-4),*ds[4:]))
        s.u.reg_write(UC_ARM_REG_LR,0x1fff3001);s.u.emu_start(a|1,0x1fff3000,count=dem);assert s.u.reg_read(UC_ARM_REG_PC)==0x1fff3000,hex(s.u.reg_read(UC_ARM_REG_PC));return s.u.reg_read(R[0])
    FIL=0x1fff3100;TEN=0x1fff3200;SO=0x1fff3300;DEM=0x1fff3400
    def ghi_tep(s,ten,b):
        s.u.mem_write(s.TEN,ten.encode()+b'\0');r=s.goi(s.k['mo'],s.FIL,s.TEN,0xA)
        if r:return 'mo',r
        for i in range(0,len(b),1024):
            c=b[i:i+1024];s.u.mem_write(s.DEM,c);r=s.goi(s.k['ghif'],s.FIL,s.DEM,len(c),s.SO)
            if r:return 'ghi',i,r
        return s.goi(s.k['dong'],s.FIL)
    def doc_tep(s,ten,kieu=1):
        s.u.mem_write(s.TEN,ten.encode()+b'\0');r=s.goi(s.k['mo'],s.FIL,s.TEN,kieu)
        if r:return 'mo',r
        o=b''
        while True:
            r=s.goi(s.k['docf'],s.FIL,s.DEM,1024,s.SO)
            if r:return 'doc',len(o),r
            n=struct.unpack('<I',s.u.mem_read(s.SO,4))[0];o+=bytes(s.u.mem_read(s.DEM,n))
            if n<1024:break
        s.goi(s.k['dong'],s.FIL);return o
if __name__=='__main__':
    t0=time.time();loi=0
    def kt(t,d):
        global loi;loi+=not d;print('ĐẠT ' if d else 'LỖI ',t,'| %.0f s'%(time.time()-t0),flush=True)
    random.seed(3);ngau=lambda n:random.randbytes(n);f=bytearray(FF*0x2000000)
    f[0:0x4c7000]=ngau(0x4c7000)                       # phần ngoài ổ: rác, để thấy nếu bị đụng tới
    def mo(k):
        d=Dh(k,f);d.goi(k['dau']);r=d.goi(k['gan']);return d,r
    q,r=mo(QT);kt('bản quốc tế tạo ổ mới trên bộ nhớ trống',r==0 and q.gh);TEP={}
    for i in range(24):
        n='0:\\Q%02d.BIN'%i;TEP[n]=ngau(random.choice((0,1,511,512,513,4096,9000,60000,150000)));assert q.ghi_tep(n,TEP[n])==0
    kt('bản quốc tế đọc lại 24 tệp',all(q.doc_tep(n)==b for n,b in TEP.items()))
    ngoai=bytes(f[:0x4c7000]);truoc=bytes(f)
    a,r=mo(AP);kt('bản APAC gắn được ổ của bản quốc tế',r==0)
    kt('lúc gắn không định dạng: số sector bị xóa '+str(len(a.xoa_))+', số byte đổi '+str(sum(x!=y for x,y in zip(f[0x4c7000:0x800000],truoc[0x4c7000:0x800000]))),len(a.xoa_)<4)
    kt('bản APAC đọc đúng 24 tệp cũ',all(a.doc_tep(n)==b for n,b in TEP.items()))
    for i in range(24):
        n='0:\\A%02d.BIN'%i;TEP[n]=ngau(random.choice((0,1,511,512,513,4096,9000,60000,150000)));assert a.ghi_tep(n,TEP[n])==0
    for i in range(0,24,3):n='0:\\Q%02d.BIN'%i;TEP[n]=ngau(33333);assert a.ghi_tep(n,TEP[n])==0
    kt('bản APAC ghi 24 tệp mới, ghi đè 8 tệp cũ, đọc lại đúng cả 48',all(a.doc_tep(n)==b for n,b in TEP.items()))
    q,r=mo(QT);kt('quay về bản quốc tế: gắn được, đọc đúng cả 48 tệp',r==0 and all(q.doc_tep(n)==b for n,b in TEP.items()))
    a,r=mo(AP);kt('sang lại APAC: vẫn đúng',r==0 and all(a.doc_tep(n)==b for n,b in TEP.items()))
    sai=lambda d,N:[n for n in N if d.doc_tep(n)!=TEP[n]]
    # làm đầy hơn 3.840 sector (mức của bản APAC gốc) để dùng tới phần ổ mà bản gốc không biết
    i=0
    while max(x for x,_ in a.gh)<0x4c7000+0x1700*0x1000 and i<30:
        n='0:\\L%02d.BIN'%i;TEP[n]=ngau(600000);r=a.ghi_tep(n,TEP[n]);i+=1
        if r!=0:del TEP[n];print('dừng',i,r);break
    cao=(max(x for x,_ in a.gh)-0x4c7000)>>12;kt(f'ghi thêm {i} tệp lớn, dùng tới sector {cao} (bản gốc chỉ biết 3.840)',cao>3840)
    x=sai(a,[n for n in TEP if 'L' in n]);kt('đọc lại đúng các tệp lớn '+str(x),not x)
    q,r=mo(QT);x=sai(q,TEP);kt('bản quốc tế đọc đúng tất cả '+str(x),r==0 and not x)
    kt('không byte nào ngoài ổ tệp bị đụng tới',bytes(f[:0x4c7000])==ngoai)
    f2=f;f=bytearray(FF*0x2000000);a,r=mo(AP);k=a.ghi_tep('0:\\X.BIN',b'abc'*5000);q,r2=mo(QT);kt('APAC tự định dạng ổ trống: bản quốc tế cũng đọc được',r==0 and k==0 and r2==0 and q.doc_tep('0:\\X.BIN')==b'abc'*5000)
    print('TỔNG LỖI',loi)
