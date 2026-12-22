import collections
PAIRS=[(5, 4), (6, 4), (4, 4), (6, 5), (5, 5), (4, 5), (4, 24), (4, 16), (7, 4), (3, 16), (4, 2), (3, 24), (5, 16), (3, 2), (7, 5), (4, 8), (4, 32), (5, 6), (5, 2), (3, 32), (6, 3), (6, 6), (3, 4), (8, 2), (5, 3), (5, 8), (4, 3), (3, 8), (7, 3), (7, 2), (5, 12), (8, 3), (8, 4), (2, 16), (4, 12), (7, 6), (5, 24), (3, 3), (4, 6), (6, 2), (8, 1), (5, 32), (5, 20), (6, 7), (9, 2), (2, 8), (6, 8), (9, 3)]
def one(v,tot,n,sb):
    m=(1<<sb)-1;S=[(v>>p)&m for p in range(0,tot,sb)]
    c=collections.Counter(S)
    if sb<=12:esc=min(range(1<<sb),key=lambda e:(c[e],e))
    else:
        esc=1
        while c[esc]:esc+=1
    out=0;p=0
    def wr(x,k):
        nonlocal out,p
        out|=x<<p;p+=k
    wr(1<<(n-1),n);wr(sb-1,5);wr(esc,sb);last=0;i=0;N=len(S)
    while i<N:
        r=0
        while i+r<N and S[i+r]==last and r<(1<<n):r+=1
        lit=sb+(n if last==esc else 0)
        if r>=2 and sb+n<r*lit:wr(esc,sb);wr(r-1,n);i+=r;continue
        wr(S[i],sb)
        if S[i]==esc:wr(0,n)
        last=S[i];i+=1
    return out.to_bytes((p+7)//8,'little')
def encode(px):
    h=len(px);w=len(px[0]);st=(w*2+7)//8;b=bytearray(st*h)
    for y in range(h):
        for x in range(w):b[y*st+x//4]|=px[y][x]<<(2*(x%4))
    v=int.from_bytes(b,'little')
    return min((one(v,st*h*8,n,sb) for n,sb in PAIRS),key=len)
