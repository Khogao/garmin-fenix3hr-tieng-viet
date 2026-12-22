"""Compose Vietnamese glyphs from the watch's own letters. Glyph = list of rows of 0..3."""
import sys,unicodedata,copy;sys.path.insert(0,'../tools')
import font
from PIL import Image,ImageDraw
BASE={'\u0302':'circ','\u0306':'breve','\u031b':'horn'}
TONE={'\u0301':'acute','\u0300':'grave','\u0303':'tilde','\u0309':'hook','\u0323':'dot'}
VN=[c for b in 'aăâeêioôơuưy' for t in ['','\u0301','\u0300','\u0303','\u0309','\u0323'] for c in (unicodedata.normalize('NFC',b+t),unicodedata.normalize('NFC',b.upper()+t))]+['đ','Đ']
class V:
    def __init__(s,f):
        s.f=f;s.base=f.asc-0  # first row below baseline
        s.cache={}
        s.capt=s.top('H');s.xt=s.top('x');s.base=max(y for y,r in enumerate(s.g('H')) if any(r))+1
        s.stem=max(1,round((s.base-s.capt)/7))
        s.acc={}
        for lo,ch in ((1,'aáàãâă'),(0,'AÁÀÃÂĂ')):
            lim=s.xt if lo else s.capt
            for c,n in zip(ch[1:],('acute','grave','tilde','circ','breve')):
                G=s.g(c);A=s.g(ch[0]);dx=(len(G[0])-len(A[0]))/2
                s.acc[lo,n]=s.crop([r for r in G[:lim]])
    def g(s,c):
        if c not in s.cache:
            i=s.f.idx(ord(c));s.cache[c]=None if i is None else font.unpack(s.f,i)[0]
        return s.cache[c]
    def top(s,c):return min(y for y,r in enumerate(s.g(c)) if max(r)>=2)
    @staticmethod
    def crop(R):
        ys=[y for y,r in enumerate(R) if any(r)];xs=[x for r in R for x,p in enumerate(r) if p]
        return [r[min(xs):max(xs)+1] for r in R[min(ys):max(ys)+1]],min(ys)
    def draw(s,w,h,fn):
        k=8;im=Image.new('L',(w*k,h*k),0);fn(ImageDraw.Draw(im),k)
        im=im.resize((w,h),Image.BOX);return [[min(3,round(im.getpixel((x,y))/255*3.4)) for x in range(w)] for y in range(h)]
    def hook(s,h):
        # question-mark-like hook, h rows high
        t=max(1.25,h/3.4);w=max(3,round(h*0.8))
        def fn(D,k):
            W=w*k;H=h*k;T=t*k;r=W/2
            bw=round(T);top=H*0.62
            D.arc([0,0,W-1,top],200,360+80,fill=255,width=bw)
            D.rectangle([W/2-T/2,top-T,W/2+T/2,H],fill=255)
        return s.draw(w,h,fn)
    def rows(s,lo):return s.xt if lo else s.capt
    def compose(s,ch):
        d=unicodedata.normalize('NFD',ch);b=d[0];ms=d[1:];lo=b.islower()
        horn='\u031b' in ms;mod=next((BASE[m] for m in ms if m in BASE and m!='\u031b'),None)
        tone=next((TONE[m] for m in ms if m in TONE),None)
        G0=s.g(b)
        src='ı' if b=='i' and tone!='dot' else b
        G=copy.deepcopy(s.g(src)) if src!='ı' else s.dotless()
        W=len(G[0]);H=s.f.h;lim=s.rows(lo)
        # horizontal centre of the letter
        ink=[x for r in G[lim:s.base] for x,p in enumerate(r) if p>=2];cx=(min(ink)+max(ink)+1)/2
        if b=='y':cx=W/2
        if horn:
            G,W=s.horn(G,lo)
        if mod or (tone and tone!='dot'):
            above=[]
            ma,my=s.acc[lo,mod] if mod else (None,0)
            if tone and tone!='dot':
                if tone=='hook':
                    hh=max(3,len(s.acc[lo,'acute'][0])+ (0 if mod else 1));ta=s.hook(hh)
                else:ta=s.acc[lo,tone][0]
            else:ta=None
            if mod and ta is None:
                y0=my;above=[(ma,y0)]
            elif ta is not None and not mod:
                bot=s.acc[lo,'acute'][1]+len(s.acc[lo,'acute'][0]);above=[(ta,max(0,(s.acc[lo,tone][1] if tone!='hook' else min(bot,lim-1)-len(ta))))]
            else:
                ma=s.thin(ma)
                need=len(ma)+len(ta);bot=lim if lo else lim
                gap=1 if (lo and s.f.h>=22) else 0
                y1=lim-gap-len(ma)
                if y1-len(ta)<0:
                    sq=len(ta)-y1
                    if not lo:
                        ta2=ta
                        while sq>2 and len(ta2)>3:ta2=s.thin(ta2);sq=len(ta2)-y1
                        ta=ta2;G=s.squash(G,lim,s.base,max(0,sq));y1+=max(0,sq)
                    else:
                        while len(ta)>max(2,y1):ta=s.thin(ta)
                above=[(ma,y1),(ta,y1-len(ta))]
            for a,y in above:
                x=round(cx-len(a[0])/2)
                if mod and a is above[-1][0] and len(above)==2 and tone in('acute','grave','hook'):pass
                lft=min(0,x);rgt=max(0,x+len(a[0])-W)
                if lft or rgt:
                    G=[[0]*(-lft)+r+[0]*rgt for r in G];W+=rgt-lft;x-=lft;cx-=lft
                for j,r in enumerate(a):
                    for i,p in enumerate(r):
                        if p and 0<=y+j<H:G[y+j][x+i]=max(G[y+j][x+i],p)
        if tone=='dot':
            n=max(2,round(s.stem*1.15));y=min(s.base+max(1,s.stem-(1 if s.f.h<22 else 0)),H-n);x=round(cx-n/2)
            if b=='y':
                # clear of the descender, right of it
                x=min(W-n,max(max((i for i,p in enumerate(r) if p),default=0) for r in G[y:y+n])+2);x=max(x,0)
                if x+n>W:G=[r+[0]*(x+n-W) for r in G];W=x+n
            for j in range(n):
                for i in range(n):G[y+j][x+i]=3
        return G
    def dotless(s):
        I=copy.deepcopy(s.g('i'))
        for y in range(s.xt-0):I[y]=[0]*len(I[0])
        # keep soft antialias row above x-height from 'í'
        ia=s.g('í')
        if s.xt>0 and not s.touch(s.xt-1):I[s.xt-1]=ia[s.xt-1][:len(I[0])]+[0]*(len(I[0])-len(ia[0]))
        return I
    def touch(s,y):return max(s.g('í')[y])>=2
    @staticmethod
    def thin(a):
        """drop the row most similar to its neighbour"""
        if len(a)<=2:return a
        j=min(range(len(a)-1),key=lambda j:sum(abs(p-q) for p,q in zip(a[j],a[j+1])))
        r=[max(p,q) for p,q in zip(a[j],a[j+1])];return a[:j]+[r]+a[j+2:]
    @staticmethod
    def squash(G,t,b,n):
        G=[r[:] for r in G]
        for _ in range(n):
            j=min(range(t+1,b-2),key=lambda j:sum(abs(p-q) for p,q in zip(G[j],G[j+1])))
            del G[j];G.insert(0,[0]*len(G[0]));t+=1
        return G
    def horn(s,G,lo):
        lim=s.rows(lo);st=s.stem;h=(s.base-s.capt)
        right=max(x for r in G[lim:s.base] for x,p in enumerate(r) if p>=2)
        ext=max(2,round(h*0.24));up=max(2,round(h*0.2));dn=max(2,round(h*0.18))
        W=max(len(G[0]),right+1+ext);G=[r+[0]*(W-len(r)) for r in G]
        t=max(1.3,st*0.85)
        def fn(D,k):
            w=(ext+1)*k;hh=(up+dn)*k;T=round(t*k)
            pts=[(w-T/2-1,0),(w-T/2-1,up*k*0.7),(w*0.55,up*k+dn*k*0.45),(0,(up+dn)*k-T/2)]
            D.line(pts,fill=255,width=T,joint='curve')
        a=s.draw(ext+1,up+dn,fn)
        for j,r in enumerate(a):
            for i,p in enumerate(r):
                y=lim-up+j;x=right+i
                if y>=0 and x<W:G[y][x]=max(G[y][x],p)
        return G,W
    def glyph(s,ch):
        return s.g(ch) if s.f.idx(ord(ch)) is not None else s.compose(ch)
if __name__=='__main__':
    from pix import F
    lines=['ăâđêôơư àáảãạ ằắẳẵặ ầấẩẫậ èéẻẽẹ ềếểễệ','ìíỉĩị òóỏõọ ồốổỗộ ờớởỡợ ùúủũụ ừứửữự ỳýỷỹỵ','ÀÁẢÃẠ ẰẮẲẴẶ ẦẤẨẪẬ ÈÉẺẼẸ ỀẾỂỄỆ ÌÍỈĨỊ','ÒÓỎÕỌ ỒỐỔỖỘ ƠỜỚỞỠỢ ÙÚỦŨỤ ƯỪỨỬỮỰ ỲÝỶỸỴ','Nhịp tim nghỉ Vùng công suất Đã kết nối','CÔNG SUẤT TỐC ĐỘ NHỊP TIM Tiếng Việt']
    S=4
    for n,f in enumerate(F):
        v=V(f);rows=[]
        for l in lines:
            R=[[] for _ in range(f.h)]
            for c in l:
                g=v.glyph(c)
                for y in range(f.h):R[y]+=g[y]
            rows+=R+[[0]*len(R[0])]*2
        W=max(map(len,rows));im=Image.new('L',(W,len(rows)),0)
        for y,r in enumerate(rows):
            for x,p in enumerate(r):im.putpixel((x,y),p*85)
        S=(4,3,3,3,2)[n];im.resize((W*S,len(rows)*S),0).save(f'../tools/vn{n}.png');print(n,W,len(rows),v.stem,v.capt,v.xt,v.base)
