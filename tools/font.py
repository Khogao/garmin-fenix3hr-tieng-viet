import struct
FONTS=[0x1f6374,0x1f2240,0x1ecbcc,0x1e6594,0x1dcb10]
ALL=[0x1f6374,0x1f2240,0x1ecbcc,0x1e6594,0x1dcb10,0x1db828,0x1d9d40,0x1d8dfc,0x1d7888,0x1d706c,0x1d6610,0x1d56e4,0x1d4030,0x1d28b8]
class Font:
    def __init__(s,d,a):
        s.a=a;s.hdr=d[a:a+0x24];s.size=struct.unpack_from('<I',d,a+4)[0]
        s.rt,s.gt,s.bm=struct.unpack_from('<III',d,a+8)
        s.maxc,s.h,s.asc,s.desc=struct.unpack_from('<4H',d,a+0x14)
        n=(s.gt-s.rt)//4
        s.nr=struct.unpack_from('<I',d,a+0x30)[0]
        s.r=[struct.unpack_from('<3I',d,a+0x34+12*i) for i in range(s.nr)]
        s.ng=(s.bm-s.gt)//4
        s.g=[(lambda o,f,w:(o|((f&0x7f)<<16),f,w))(*struct.unpack_from('<HBB',d,a+s.gt+4*i)) for i in range(s.ng)]
        s.data=d[a+s.bm:a+s.size]
    def idx(s,c):
        for x in s.r:
            if x[0]<=c<=x[1]:return x[2]+c-x[0]
    def raw(s,i):
        o=s.g[i][0];e=s.g[i+1][0] if i+1<s.ng else len(s.data)
        return s.data[o:e]
CTZ=None
def set_table(d):
    global CTZ;a=0x1cec44-0x1000+0xd5;CTZ=list(d[a:a+16])
def dec(b,words):
    """b: compressed bytes. LSB-first bitstream."""
    z=0;i=0
    while True:
        c=b[i];i+=1
        if c&15:n=z+CTZ[c&15];break
        if c>>4:n=z+4+CTZ[c>>4];break
        z+=8
        if z==0x28:return None,0
    v=int.from_bytes(b,'little')|0;p=0
    def rd(k):
        nonlocal p
        r=(v>>p)&((1<<k)-1);p+=k;return r
    rd(n);sb=rd(5)+1;esc=rd(sb);out=0;pos=0;last=0;tot=words*32
    while pos<tot:
        s=rd(sb);c=1
        if s==esc:
            k=rd(n)
            if k==0:s=esc
            else:s=last;c=k+1
        for _ in range(c):
            if pos>=tot:break
            out|=s<<pos;pos+=sb
        last=s
    out&=(1<<tot)-1
    return out.to_bytes(words*4,'little'),(p+7)//8
def unpack(f,i):
    o,fl,w=f.g[i];st=(w*2+7)//8;n=st*f.h;b=f.data[o:]
    if fl&0x80: r,used=dec(b[:n*2+64],(n+3)//4)
    else: r,used=b[:n],n
    px=[[ (r[y*st+x//4]>>(2*(x%4)))&3 for x in range(w)] for y in range(f.h)]
    return px,used
