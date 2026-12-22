"""Nét chữ Việt bản 2: dấu tách sạch, dấu hỏi vẽ tay từng cỡ, chữ hai dấu luôn chừa khoảng trống."""
import sys,unicodedata,copy;sys.path.insert(0,'../tools')
from vn import V,VN,BASE,TONE
P=lambda s:[[' .o#'.index(c if c!='_' else ' ') for c in r] for r in s.split()]
# dấu hỏi: bản rời (thường), bản thấp để xếp trên mũ
HOOK=[P('o##_ __o# _.#o _.#_'),P('o##._ __o## __##. __oo_'),P('.##._ __.#o __.#o _.#._ _.o__'),P('o##o__ __.##_ __.##_ _.##._ __oo__'),
      P('_o####o_ .######o .o._o### ____.### __.###o_ __###o__ __ooo___')]
HOOK3=[P('o#. _o# _#_'),P('o##_ __## _##_'),P('.##_ __#o _.#_'),P('o##o_ __.## _.##_ __o__'),P('_o###o_ .#####o ____##o __o##o_ __###__')]
# cỡ nhỏ nhất: dấu trên mũ chỉ có 2 hàng nên vẽ đậm
TREN0={'acute':P('_## ##_'),'grave':P('##_ _##'),'tilde':P('.##_# #_##.')}
# mũ â ê ô vẽ tay, rộng và đậm hơn mũ của Garmin
MU=[P('_o##o_ ##..##'),P('__##__ _####_ ##._##'),P('__##__ _o##o_ o#._#o'),P('__.##.__ _.####._ .##..##.'),P('____###____ ___#####___ __###o###__ .###o_o###.')]
lat=lambda a:[r[::-1] for r in a]
# chữ hoa cỡ 18 và 22: cả cụm mũ + dấu thanh vẽ tay, vừa đúng khoảng trống trên thân chữ
CUM=[{'acute':P('_____## _o#o_#_ ##_##__'),'hook':P('____o#o _o#o__# ##_##__'),'tilde':P('_##_#o_ __o#o__ _##_##_')},
     {'acute':P('______## __##_o#_ _####___ ##._##__'),'hook':P('_____##o __##__## _####_#_ ##._##__'),'tilde':P('_o##_#_ _#_##o_ __o##o_ _##__##')}]
for c in CUM:c['grave']=lat(c['acute'])
# chữ hoa có dấu á: giữa vành trên để trống cho dấu thanh
VANH=[P('##___## _o###o_'),P('##___## _o###o_'),P('#o___o# _o###o_'),P('##_____## o##___##o __#####__'),P('###_____### o###___###o _#########_ __o#####o__')]
TV=[{'acute':P('_o##'),'hook':P('_##o'),'tilde':P('##_##')},{'acute':P('_## #o_'),'hook':P('##o _o#'),'tilde':P('_##_# #_##_')},{'acute':P('_o# o#_'),'hook':P('##o _o#'),'tilde':P('o##_# #_o#o')},
    {'acute':P('_o## o#._'),'hook':P('o##. __#o'),'tilde':P('o##_# #_o#o')},{'acute':P('__o### _o##o_ _##o__'),'hook':P('o###o __o## __##_'),'tilde':P('o##o_## ##_o##o')}]
for c in TV:c['grave']=lat(c['acute'])
class V2(V):
    def __init__(s,f):
        super().__init__(f)
        import font
        s.n=font.FONTS.index(f.a);s.acc={}
        for lo,ch in ((1,'aáàãâă'),(0,'AÁÀÃÂĂ')):
            lim=s.xt if lo else s.capt;A=s.g(ch[0])
            for c,n in zip(ch[1:],('acute','grave','tilde','circ','breve')):
                G=s.g(c);R=[(y,G[y]) for y in range(lim) if not any(A[y])]
                while R and max(R[-1][1])<=1:R.pop()      # bỏ hàng mờ sát thân chữ
                while R and max(R[0][1])<=1:R.pop(0)
                xs=[x for _,r in R for x,p in enumerate(r) if p>=1]
                s.acc[lo,n]=([r[min(xs):max(xs)+1] for _,r in R],R[0][0])
        for lo in (0,1):
            y1=s.acc[lo,'circ'][1]+len(s.acc[lo,'circ'][0]);s.acc[lo,'circ']=(MU[s.n],(y1 if lo else s.capt-1)-len(MU[s.n]))
    def glyph(s,ch):return s.compose(ch) if ch in 'âêôÂÊÔ' else super().glyph(ch)
    def horn(s,G,lo):
        """móc ngắn: nhô phải và nhô lên ít hơn bản 1"""
        lim=s.rows(lo);h=s.base-s.capt
        right=max(x for r in G[lim:s.base] for x,p in enumerate(r) if p>=2)
        ext=(2,2,2,3,4)[s.n];up=(1,1,2,2,3)[s.n];dn=(2,2,2,3,4)[s.n]
        W=max(len(G[0]),right+1+ext);G=[r+[0]*(W-len(r)) for r in G];t=max(1.4,s.stem*0.85)
        def fn(D,k):
            w=(ext+1)*k;T=round(t*k);b=(up+dn)*k
            D.line([(w-T/2-1,0),(w-T/2-1,up*k+dn*k*0.2),(w*0.5,up*k+dn*k*0.7),(0,b-T/2)],fill=255,width=T,joint='curve')
        for j,r in enumerate(s.draw(ext+1,up+dn,fn)):
            for i,p in enumerate(r):
                y=lim-up+j;x=right+i
                if y>=0 and x<W:G[y][x]=max(G[y][x],p)
        return G,W
    def compose(s,ch):
        d=unicodedata.normalize('NFD',ch);b=d[0];ms=d[1:];lo=int(b.islower())
        mod=next((BASE[m] for m in ms if m in BASE and m!='\u031b'),None);horn='\u031b' in ms
        tone=next((TONE[m] for m in ms if m in TONE),None)
        G=s.dotless() if b=='i' and tone!='dot' else copy.deepcopy(s.g(b))
        lim=s.rows(lo);W=len(G[0])
        ink=[x for r in G[lim:s.base] for x,p in enumerate(r) if p>=2];cx=(min(ink)+max(ink)+1)/2
        if horn:G,W=s.horn(G,lo)
        put=[]
        T=None if tone in(None,'dot') else HOOK[s.n] if tone=='hook' else s.acc[lo,tone][0]
        if mod:
            M,my=s.acc[lo,mod]
            if T is None:put=[(M,my,cx-len(M[0])/2)]
            else:
                if tone=='hook':T=HOOK3[s.n]
                elif s.n==0:T=TREN0[tone]
                T=[r[:] for r in T];cao=lim-1        # chữ hoa: các hàng 0..cao-1, chừa 1 hàng trên thân chữ, không ép thân chữ
                if lo:
                    while my-1-len(T)<0 and len(T)>2:T=s.thin(T)
                    put=[(M,my,cx-len(M[0])/2),(T,max(0,my-1-len(T)),cx-len(T[0])/2)]
                elif mod=='circ' and s.n<2:
                    C=CUM[s.n][tone];put=[(C,cao-len(C),cx-len(C[0])/2)]
                elif mod=='breve':
                    M=VANH[s.n];T=TV[s.n][tone];put=[(M,cao-len(M),cx-len(M[0])/2),(T,0,cx-len(T[0])/2)]
                elif mod=='circ' and tone!='tilde':
                    while len(M)>max(2,cao-1):M=s.thin(M)
                    while len(T)>cao-1:T=s.thin(T)
                    my=cao-len(M);mw=len(M[0]);tw=len(T[0]);trai=tone=='grave';x0=round(cx-mw/2)
                    I={(my+j,x0+i) for j,r in enumerate(M) for i,p in enumerate(r) if p>=2}
                    cham=lambda tx:any((j+a,tx+i+c) in I for j,r in enumerate(T) for i,p in enumerate(r) if p>=2 for a in(-1,0,1) for c in(-1,0,1))
                    tx=x0-tw-1 if trai else x0+mw+1;d=1 if trai else -1
                    while not cham(tx+d):tx+=d
                    le=max(0,(tx+tw-x0-mw) if not trai else x0-tx)     # phần nhô ra; kéo cả cụm về giữa một nửa
                    dx=round(le/2)*(1 if trai else -1);put=[(M,my,x0+dx),(T,0,tx+dx)]
                else:
                    m=3 if s.n==4 else 2
                    while len(M)>m:M=s.thin(M)
                    while len(T)>max(2,cao-len(M)):T=s.thin(T)
                    my=max(cao-len(M),len(T));put=[(M,my,cx-len(M[0])/2),(T,max(0,my-len(T)-(1 if s.n==4 else 0)),cx-len(T[0])/2)]
        elif T:
            bot=s.acc[lo,'acute'][1]+len(s.acc[lo,'acute'][0])
            put=[(T,max(0,bot-len(T)) if tone=='hook' else s.acc[lo,tone][1],cx-len(T[0])/2)]
        put=[[a,y,round(x)] for a,y,x in put]
        l=min([0]+[x for _,_,x in put]);r=max([W]+[x+len(a[0]) for a,_,x in put])
        if l<0 or r>W:G=[[0]*-l+q+[0]*(r-W) for q in G];cx-=l;W=r-l
        for a,y,x in put:
            for j,q in enumerate(a):
                for i,p in enumerate(q):
                    if p:G[y+j][x-l+i]=max(G[y+j][x-l+i],p)
        if tone=='dot':
            n=max(2,round(s.stem*1.15));y=min(s.base+max(1,s.stem-(1 if s.f.h<22 else 0)),s.f.h-n);x=round(cx-n/2)
            if b=='y':
                x=max((i for q in G[max(0,y-1):y+n+1] for i,p in enumerate(q) if p),default=0)+2
                if x+n>W:G=[q+[0]*(x+n-W) for q in G]
            for j in range(n):
                for i in range(n):G[y+j][x+i]=3
        return G
