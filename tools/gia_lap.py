"""Giả lập Thumb-2 tối thiểu: chạy đúng mã máy trong firmware (hàm đọc chữ 0x246ac và mọi hàm nó gọi). Gặp lệnh lạ thì dừng báo lỗi."""
import re,struct
from capstone import *
M=0xffffffff;R=['r%d'%i for i in range(13)]+['sp','lr','pc'];AL={'sb':'r9','sl':'r10','fp':'r11','ip':'r12'}
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
class May:
    def __init__(s,fw):s.fw=fw;s.ram=bytearray(0x40000);s.g=[0]*16;s.n=s.z=s.c=s.v=0;s.kho={}
    def _m(s,a,k):
        if 0x20000000<=a<=0x20040000-k:return s.ram,a-0x20000000
        if 0x1000<=a<=0x1000+len(s.fw)-k:return s.fw,a-0x1000
        raise Exception('địa chỉ sai %x tại %x'%(a,s.pc))
    def rd(s,a,k):b,o=s._m(a,k);return int.from_bytes(b[o:o+k],'little')
    def wr(s,a,k,v):
        b,o=s._m(a,k);assert b is s.ram,'ghi vào flash';b[o:o+k]=(v&((1<<8*k)-1)).to_bytes(k,'little')
    def r(s,x):
        x=AL.get(x,x);i=R.index(x);return (s.pc+4)&M if i==15 else s.g[i]
    def w(s,x,v):s.g[R.index(AL.get(x,x))]=v&M
    def op(s,x):
        x=x.strip()
        return int(x[1:],0)&M if x[0]=='#' else s.r(x)
    def dk(s,c):
        n,z,cc,v=s.n,s.z,s.c,s.v
        return {'eq':z,'ne':not z,'hs':cc,'lo':not cc,'mi':n,'pl':not n,'vs':v,'vc':not v,'hi':cc and not z,'ls':not cc or z,'ge':n==v,'lt':n!=v,'gt':not z and n==v,'le':z or n!=v,'':1}[c]
    def nz(s,v):s.n=v>>31&1;s.z=int(v&M==0)
    def cong(s,a,b,ci,f):
        t=a+b+ci;x=t&M
        if f:s.nz(x);s.c=int(t>M);s.v=int(((a^x)&(b^x))>>31&1)
        return x
    def chay(s,a,*ds,buoc=400000):
        for i,x in enumerate(ds[:4]):s.g[i]=x&M
        s.g[13]=0x20030000
        for i,x in enumerate(ds[4:]):s.wr(s.g[13]+4*i,4,x)
        s.g[14]=0xfffffffe;s.pc=a;it=[]
        DK=('eq','ne','hs','lo','mi','pl','vs','vc','hi','ls','ge','lt','gt','le')
        while s.pc!=0xfffffffe&~1:
            buoc-=1
            if not buoc:raise Exception('chạy mãi không dừng')
            if s.pc not in s.kho:
                o=s.pc-0x1000;i=next(md.disasm(bytes(s.fw[o:o+4]),s.pc,1),None);assert i,hex(s.pc);s.kho[s.pc]=(i.mnemonic,i.op_str,i.size)
            m,o,z=s.kho[s.pc];nx=s.pc+z;cu=it.pop(0) if it else None
            if m[:2]=='it' and set(m[2:])<={'t','e'}:
                c=o.strip();ng=DK[DK.index(c)^1];it=[c]+[c if t=='t' else ng for t in m[2:]];s.pc=nx;continue
            m=m.replace('.w','')
            if cu is not None:
                if not s.dk(cu):s.pc=nx;continue
                trongit=1
            else:trongit=0
            P=[x.strip() for x in re.split(r',(?![^\[{]*[\]}])',o)]
            if m=='push':
                L=[x.strip() for x in o.strip('{}').split(',')];s.g[13]-=4*len(L)
                for k,x in enumerate(sorted(L,key=lambda x:R.index(AL.get(x,x)))):s.wr(s.g[13]+4*k,4,s.r(x))
            elif m=='pop':
                L=sorted([x.strip() for x in o.strip('{}').split(',')],key=lambda x:R.index(AL.get(x,x)));q=s.g[13];s.g[13]+=4*len(L)
                for k,x in enumerate(L):
                    v=s.rd(q+4*k,4)
                    if x=='pc':nx=v&~1
                    else:s.w(x,v)
            elif m in('mov','movs','movw','mvn'):
                sh=s.op(P[1]);s.w(P[0],sh if m!='mvn' else ~sh)
                if m=='movs' and not trongit:s.nz(sh)
            elif re.fullmatch(r'(ldr|str)(b|h|sb|sh)?',m):
                k={'':4,'b':1,'h':2,'sb':1,'sh':2}[m[3:]];mm=re.match(r'\[(.*?)\](!)?$',P[1]);I=[x.strip() for x in mm[1].split(',')]
                b=s.r(I[0]);b=b&~3 if I[0]=='pc' else b;of=0
                if len(I)>1:
                    of=s.op(I[1]) if I[1][0]!='-' else -s.r(I[1][1:])
                    if len(I)>2:of=of<<int(I[2].split('#')[1])
                ad=(b+of)&M
                if m[0]=='l':
                    v=s.rd(ad,k)
                    if m[3:4]=='s' and v>>(8*k-1):v-=1<<8*k
                else:s.wr(ad,k,s.r(P[0]))
                if mm[2]:s.w(I[0],ad)
                if len(P)>2:s.w(I[0],b+s.op(P[2]))
                if m[0]=='l':s.w(P[0],v)
            elif m in('add','adds','addw','sub','subs','cmp','rsb'):
                if m=='cmp':d,a1,a2=None,s.r(P[0]),P[1:]
                elif len(P)==2 or(len(P)==3 and P[2].startswith(('lsl','lsr'))):d,a1,a2=P[0],s.r(P[0]),P[1:]
                else:d,a1,a2=P[0],s.r(P[1]),P[2:]
                b=s.op(a2[0])
                if len(a2)>1:
                    t,n=a2[1].split();n=int(n[1:],0);b=(b<<n if t=='lsl' else b>>n)&M
                f=m=='cmp' or m.endswith('s') and not trongit
                x=s.cong(a1,b,0,f) if m.startswith('add') else s.cong(b,~a1&M,1,f) if m=='rsb' else s.cong(a1,~b&M,1,f)
                if d:s.w(d,x)
            elif m in('lsl','lsls','lsr','lsrs','asr','asrs','eor','eors','orr','orrs','and','ands'):
                a1=s.r(P[0]) if len(P)==2 else s.r(P[1]);Q=P[1:] if len(P)==2 else P[2:];b=s.op(Q[0]);t=m[:3]
                if len(Q)>1:
                    u,n=Q[1].split();n=int(n[1:],0);b=(b<<n if u=='lsl' else b>>n)&M
                if t=='lsl':b&=255;x=a1<<b;ca=x>>32&1 if b else s.c
                elif t=='lsr':b&=255;x=a1>>b;ca=a1>>(b-1)&1 if b else s.c
                elif t=='asr':b&=255;x=(a1-(a1>>31<<32))>>b;ca=a1>>(b-1)&1 if b else s.c
                else:x={'eor':a1^b,'orr':a1|b,'and':a1&b}[t];ca=s.c
                s.w(P[0],x)
                if m.endswith('s') and not trongit:s.nz(x&M);s.c=ca
            elif m in('uxth','uxtb'):s.w(P[0],s.r(P[-1])&(0xffff if m=='uxth' else 255))
            elif m=='mla':s.w(P[0],s.r(P[1])*s.r(P[2])+s.r(P[3]))
            elif m in('cbz','cbnz'):
                if (s.r(P[0])==0)==(m=='cbz'):nx=int(P[1][1:],0)
            elif m=='bl':s.g[14]=nx|1;nx=int(o[1:],0)
            elif m=='bx':nx=s.r(P[0])&~1
            elif m=='tbb':
                I=[x.strip() for x in o.strip('[]').split(',')];b=nx if I[0]=='pc' else s.r(I[0]);nx=s.pc+4+2*s.rd(b+s.r(I[1]),1)
            elif m[0]=='b' and m[1:] in DK+('',):
                if s.dk(m[1:]):nx=int(o[1:],0)
            elif m=='nop':pass
            else:raise Exception('lệnh chưa hỗ trợ %x %s %s'%(s.pc,m,o))
            s.pc=nx
        return s.g[0]
def ve(may,font_dc,b,gioihan=300):
    """chạy 0x246ac như đồng hồ; trả [(địa chỉ hình, rộng)], số byte đã đọc (kể cả byte 0 kết thúc)"""
    S=0x20001000;may.ram[0x1000:0x1000+len(b)+17]=b+b'\0'+b'\xa5'*16;may.wr(0x20000100,4,S);out=[]
    while True:
        r=may.chay(0x246ac,font_dc,0x20000100,0x20000104,0x20000108,0xfde9)
        if r==0:break
        out.append((may.rd(0x20000104,4),may.rd(0x20000108,4)));assert len(out)<gioihan,'không dừng'
    return out,may.rd(0x20000100,4)-S
