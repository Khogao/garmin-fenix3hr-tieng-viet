"""Emoji và ký hiệu đen trắng, tự vẽ bằng hình học trên lưới 24x24, thu về cỡ font. TEN -> (hàm vẽ, các ký tự dùng chung hình)."""
import math
from PIL import Image,ImageDraw
K=16
class But:
    def __init__(s,px,net):
        s.px=px;s.n=px*K;s.im=Image.new('L',(s.n,s.n),0);s.d=ImageDraw.Draw(s.im);s.u=s.n/24;s.t=net*K
    def p(s,*a):return [(x*s.u,y*s.u) for x,y in a]
    def line(s,*a,t=1,f=255):
        q=s.p(*a);w=max(1,round(s.t*t));s.d.line(q,fill=f,width=w,joint='curve')
        for x,y in q:s.d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=f)
    def poly(s,*a,f=255):s.d.polygon(s.p(*a),fill=f)
    def dot(s,x,y,r,f=255):s.d.ellipse(((x-r)*s.u,(y-r)*s.u,(x+r)*s.u,(y+r)*s.u),fill=f)
    def ring(s,x,y,r,t=1):s.d.ellipse(((x-r)*s.u,(y-r)*s.u,(x+r)*s.u,(y+r)*s.u),outline=255,width=round(s.t*t))
    def arc(s,x,y,rx,ry,a,b,t=1):
        n=24;s.line(*[(x+rx*math.cos(math.radians(a+(b-a)*i/n)),y+ry*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)],t=t)
    def rect(s,a,b,c,e,f=255,o=False,t=1):
        q=(a*s.u,b*s.u,c*s.u,e*s.u);s.d.rectangle(q,outline=255 if o else None,width=round(s.t*t) if o else 1,fill=None if o else f)
    def heart(s,x,y,r,f=255):
        s.dot(x-r*.5,y-r*.3,r*.55,f);s.dot(x+r*.5,y-r*.3,r*.55,f);s.poly((x-r*1.0,y-r*.05),(x+r*1.0,y-r*.05),(x,y+r*1.05),f=f)
    def ra(s):
        im=s.im.resize((s.px,s.px),Image.BOX);v=list(im.tobytes())
        R=[[min(3,round(p/255*3.5)) for p in v[y*s.px:(y+1)*s.px]] for y in range(s.px)]
        xs=[x for r in R for x,p in enumerate(r) if p]
        return [r[min(xs):max(xs)+1] for r in R]
def mat(f):
    def g(b):b.ring(12,12,11.3);f(b)
    return g
mt=lambda b,r=1.7,y=9:(b.dot(8,y,r),b.dot(16,y,r))
def mieng_cuoi(b,to=False):
    if to:b.d.pieslice((6*b.u,8*b.u,18*b.u,20*b.u),0,180,fill=255)
    else:b.arc(12,12.5,5.5,5,20,160)
def nham(b):b.arc(8,10,2.4,2.6,200,340,t=.9);b.arc(16,10,2.4,2.6,200,340,t=.9)
def giot(b,x,y,r=2):b.dot(x,y,r);b.poly((x-r*.9,y-.3),(x+r*.9,y-.3),(x,y-r*2.2))
def sao(b,cx,cy,R,r=.42,f=255,n=5):b.poly(*[(cx+(R if i%2==0 else R*r)*math.sin(math.pi*i/n),cy-(R if i%2==0 else R*r)*math.cos(math.pi*i/n)) for i in range(2*n)],f=f)
def tay(b,len_=True):
    y=(lambda v:v) if len_ else (lambda v:24-v)
    b.poly((1,y(10.5)),(5.5,y(10.5)),(5.5,y(22)),(1,y(22)))
    b.poly((7.5,y(11)),(11.5,y(2)),(14.5,y(2)),(15,y(5)),(13.8,y(9.3)),(21.5,y(9.3)),(23,y(11)),(21,y(21)),(19.5,y(22)),(7.5,y(22)))
def mui(b,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));q=lambda x,y:(12+x*c-y*s,12+x*s+y*c)
    b.line(q(-10,0),q(9,0),t=1.3);b.line(q(2.5,-7),q(9.8,0),q(2.5,7),t=1.3)
def nguoi_chay(b):b.dot(15.5,3.5,2.8);b.line((13.5,8.5),(10.5,14.5),t=2);b.line((10.5,14.5),(15,17),(13.5,22.5),t=1.3);b.line((10.5,14.5),(7.5,19),(2.5,19),t=1.3);b.line((13.5,8.5),(8,8.5),(5.5,12.5),t=1.1);b.line((13.5,8.5),(16.5,12.5),(20.5,11.5),t=1.1)
def xe_dap(b):b.ring(5.2,17,4.7);b.ring(18.8,17,4.7);b.line((5.2,17),(10,10),(16,10),(12,17),(10,10));b.line((12,17),(5.2,17));b.line((18.8,17),(15.5,6.5),(18.5,6.5));b.line((8,7.5),(11.5,7.5));b.line((9.8,7.5),(10,10))
def boi(b):b.dot(19,9,2.7);b.line((3,12),(9.5,6.5),(16,12.5),t=1.7);[b.line(*[(x/2,y+1.2*math.sin(x/2*1.15)) for x in range(3,46)]) for y in(16.5,21)]
def dien_thoai(b):b.d.rounded_rectangle([v*b.u for v in(5.5,1,18.5,23)],radius=2.5*b.u,fill=255);b.rect(7.5,4.5,16.5,18,f=0);b.dot(12,20.6,1,f=0)
def ong_nghe(b):b.line((5,4.5),(5.5,10),(9.5,15.5),(15,18.8),(20,19),t=2.2);b.line((4,4.5),(8,4.5),t=2.6);b.line((19.8,16.5),(19.8,20),t=2.6)
def banh(b):b.rect(3,13,21,22);b.poly((3,17),(6,19),(9,17),(12,19),(15,17),(18,19),(21,17),(21,15.3),(18,17.3),(15,15.3),(12,17.3),(9,15.3),(6,17.3),(3,15.3),f=0);[(b.line((x,8.5),(x,13)),giot(b,x,5.8,1.5)) for x in(7,12,17)]
def qua(b):b.rect(3,11,21,22.5);b.rect(1.5,6.5,22.5,10.5);b.rect(10.8,6.5,13.2,22.5,f=0);b.rect(3,10.5,21,11.6,f=0);b.arc(8.8,4,3.2,2.3,0,360);b.arc(15.2,4,3.2,2.3,0,360)
def phao(b):b.poly((1.5,22.5),(7,9),(15,17));b.line((13,10.5),(17,3));b.line((15,12.5),(22,10.5));[b.dot(x,y,1.4) for x,y in((9,3.5),(12.5,5.5),(21.5,5),(20,15.5),(22,20))]
def lua(b):b.poly((12,.8),(14.5,5.5),(19,10.5),(20,15.5),(17.5,20.5),(12,23),(6.5,20.5),(4,15.5),(5.5,10.5),(8,12.5),(9.5,7));b.poly((12.3,12),(15.5,17),(14.5,20.3),(12,21.3),(9.4,20.3),(8.8,17),f=0)
def may_anh(b):b.rect(1.5,6.5,22.5,20.5);b.rect(8,3.5,16,8);b.dot(12,13.5,5,f=0);b.dot(12,13.5,3)
def ghim(b):b.dot(12,8.8,7.8);b.poly((4.8,12),(19.2,12),(12,23.5));b.dot(12,8.8,3,f=0)
def lich(b):b.rect(2,4,22,22.5,o=True);b.rect(2,4,22,9.5);b.line((7,1.5),(7,5));b.line((17,1.5),(17,5));[b.rect(x,y,x+2.4,y+2.2) for x in(5.5,10.8,16) for y in(12.3,17)]
def dong_ho(b):b.ring(12,13,10);b.line((12,7),(12,13),(16.5,15.5));b.line((2.5,5),(6,2),t=1.4);b.line((21.5,5),(18,2),t=1.4)
def mat_troi(b):b.dot(12,12,5.3);[b.line((12+8*math.cos(a),12+8*math.sin(a)),(12+10.7*math.cos(a),12+10.7*math.sin(a))) for a in[i*math.pi/4 for i in range(8)]]
def mua(b):b.dot(7.5,10,4.8);b.dot(14,8,6);b.dot(18.5,11,4);b.rect(7.5,9,18.5,15);[b.line((x,18),(x-1.7,22.3)) for x in(8,13,18)]
def coc(b):b.poly((3,9),(17,9),(16,20.5),(14,22.5),(6,22.5),(4,20.5));b.arc(17.5,13.5,4,3.6,-90,90);[b.line((x,1.5),(x+1.2,4),(x,6.3),t=.9) for x in(7,12)]
def bia(b):b.rect(3.5,7,16.5,22.5);b.arc(17,14.5,4.6,4.6,-85,85);b.dot(5.5,5.5,3);b.dot(10,4.3,3.4);b.dot(14.7,5.5,3);b.line((7.7,11.5),(7.7,19),f=0,t=.9);b.line((12.3,11.5),(12.3,19),f=0,t=.9)
def nhac(b):b.dot(6,19.3,3.4);b.dot(17.5,17,3.4);b.line((8.6,19),(8.6,5),(20,2.8),(20,17));b.poly((8.6,4),(20.6,1.8),(20.6,6.3),(8.6,8.5))
def oto(b):b.poly((1,12.5),(4.8,11.2),(7.5,5.5),(16,5.5),(20,11.2),(23,12.5),(23,18.5),(1,18.5));b.poly((7,11),(8.8,7.3),(11.3,7.3),(11.3,11),f=0);b.poly((13,11),(13,7.3),(15,7.3),(17.3,11),f=0);[(b.dot(x,18.5,3.7,f=0),b.dot(x,18.5,2.7)) for x in(6.5,17.5)]
def may_bay(b):b.poly((23,1),(21,1),(16,5.5),(3,3.5),(1.8,5),(12,9.5),(7,15),(2.5,14.5),(1.5,16),(6,18),(8,22.5),(9.5,21.5),(9,17),(14.5,12),(19,22.2),(20.5,21),(18.5,8),(23,3))
def hoa(b):[b.dot(12+4.7*math.sin(a),8.2-4.7*math.cos(a),3.1) for a in[i*2*math.pi/5 for i in range(5)]];b.dot(12,8.2,2.1,f=0);b.line((12,14.5),(12,23));b.line((12,20),(17,16.5),t=1.4)
def chap(b):b.poly((11.3,1),(11.3,19),(7,23),(2.5,23),(2.5,18.5),(6,14));b.poly((12.7,1),(12.7,19),(17,23),(21.5,23),(21.5,18.5),(18,14))
def vay(b):[b.line((x,y),(x+.3,14),t=1.9) for x,y in((6.2,6),(10,2.8),(13.8,3),(17.6,5.6))];b.poly((4.8,12),(19.5,12),(19,18.5),(15.5,22.8),(9.5,22.8),(5.5,18.5));b.line((6,17),(2.2,12.5),t=1.8)
def ok_tay(b):b.ring(7.8,14.5,5.4,t=1.6);b.line((12.3,11.5),(14.2,2.5),t=1.6);b.line((13,13.5),(18.3,4),t=1.6);b.line((13,16.5),(21.5,8),t=1.6);b.poly((11.5,14),(16,14),(15.5,20),(12,23),(7.5,22.5),(8.5,19.5))
def co(b):b.poly((3,20.5),(2,12.5),(5.5,3),(11,1.5),(12.3,5.5),(9.3,7.3),(9.3,12),(13,10),(18.5,10.5),(22,14.5),(21.5,19),(16,22.5),(8,22.5))
def canh_bao(b):b.poly((12,1),(23.5,22.5),(.5,22.5));b.line((12,9),(12,14.8),f=0,t=1.25);b.dot(12,18.9,1.5,f=0)
def tim_vo(b):b.heart(12,11.3,10.5);b.line((12.5,4.5),(9.5,10),(14,13),(11,20),f=0,t=1.1)
def tien(b):b.ring(12,12,11);b.line((12,5),(12,19));b.line((16,8.5),(10,7.5),(8.3,10),(15.5,13.8),(14,16.5),(7.8,15.8))
def tram(b):b.line((2.3,4),(2.3,17),t=1.3);[b.arc(x,10.5,2.7,6.3,0,360,t=1.05) for x in(8.5,17.8)];b.line((2.5,21.7),(21,20.3),t=1.2)
TEN={
'cuoi':(mat(lambda b:(mt(b),mieng_cuoi(b))),'🙂😊☺😇🤗😌'),
'cuoi_to':(mat(lambda b:(mt(b,1.6,7),mieng_cuoi(b,1))),'😀😃😄😁😆😅😋😛😝😜🤪'),
'cuoi_ra_nuoc_mat':(mat(lambda b:(nham(b),b.d.pieslice((6.5*b.u,8*b.u,17.5*b.u,20*b.u),0,180,fill=255),giot(b,2.6,15.5,2.3),giot(b,21.4,15.5,2.3))),'😂🤣😹'),
'nhay_mat':(mat(lambda b:(b.dot(8,9,1.7),b.line((14,9.3),(18.3,8.3)),mieng_cuoi(b))),'😉😏'),
'mat_tim':(mat(lambda b:(b.heart(7.4,8.6,3.2),b.heart(16.6,8.6,3.2),b.arc(12,13,5,5,20,160))),'😍🥰🤩😻'),
'hon':(mat(lambda b:(b.dot(7.5,8.5,1.6),b.line((12.5,8.7),(16,8.2)),b.heart(14.5,16,3.5))),'😘😗😙😚'),
'khoc':(mat(lambda b:(mt(b,1.6,8.5),b.arc(12,19.5,4.3,3.8,200,340),giot(b,7.2,15.5,2))),'😢😥🥲😪🥺😰'),
'khoc_to':(mat(lambda b:(b.line((6,8.5),(10,8.5)),b.line((14,8.5),(18,8.5)),b.line((7.8,9),(7.8,20),t=1.4),b.line((16.2,9),(16.2,20),t=1.4),b.dot(12,16,2.2))),'😭😿'),
'buon':(mat(lambda b:(mt(b),b.arc(12,19.5,5,4.5,205,335))),'🙁☹😞😔😟😕😣😖😩😫😓'),
'gian':(mat(lambda b:(b.line((5.8,6.8),(10,9)),b.line((18.2,6.8),(14,9)),b.dot(8.3,10.8,1.4),b.dot(15.7,10.8,1.4),b.arc(12,19.5,4.5,3.8,205,335))),'😠😡🤬😤👿'),
'ngac_nhien':(mat(lambda b:(mt(b,1.7,8.5),b.dot(12,16.3,3))),'😮😲😱😯😳😨🤯😧'),
'thuong':(mat(lambda b:(mt(b),b.line((7.8,16),(16.2,16)))),'😐😑😶🙄😒😬🤨🤔🙃'),
'kinh':(mat(lambda b:(b.rect(3.5,7,11,12.3),b.rect(13,7,20.5,12.3),b.line((3,7.6),(21,7.6)),b.arc(12,13.5,4.5,4,25,155))),'😎🤓'),
'ngu':(mat(lambda b:(b.line((5.5,12.5),(9.5,12.5)),b.line((14.5,12.5),(18.5,12.5)),b.dot(12,17.7,1.8),b.line((10,4.7),(14,4.7),(10,8.7),(14,8.7),t=.8))),'😴🥱💤'),
'om':(mat(lambda b:(mt(b,1.5,8),b.poly((4,13),(20,13),(18,19.5),(12,21.5),(6,19.5)))),'😷🤒🤕🤧🤢🤮'),
'tim':(lambda b:b.heart(12,11.3,10.5),'❤♥💕💖💗💙💚💛💜🖤🧡💓💞💝💘🤍🤎💟❣'),
'tim_vo':(tim_vo,'💔'),'thich':(tay,'👍'),'khong_thich':(lambda b:tay(b,False),'👎'),'chap_tay':(chap,'🙏👏🤝'),'vay':(vay,'👋✋🖐🤚🙌'),'ok':(ok_tay,'👌'),'co_bap':(co,'💪'),
'phao':(phao,'🎉🎊🥳'),'qua':(qua,'🎁'),'banh':(banh,'🎂🍰'),'lua':(lua,'🔥'),'sao':(lambda b:sao(b,12,12.8,12),'⭐🌟★☆✨💫'),
'dau':(lambda b:b.line((2.5,13),(9,20),(21.5,4),t=1.8),'✓✔✅☑'),'cheo':(lambda b:(b.line((3.5,3.5),(20.5,20.5),t=1.8),b.line((20.5,3.5),(3.5,20.5),t=1.8)),'✗✕✖❌✘❎🚫⛔'),
'canh_bao':(canh_bao,'⚠🚨'),'dien_thoai':(dien_thoai,'📱📲💬'),'ong_nghe':(ong_nghe,'📞☎'),'may_anh':(may_anh,'📷📸🖼\ufffc'),'ghim':(ghim,'📍📌'),'lich':(lich,'📅📆🗓'),'dong_ho':(dong_ho,'⏰⌚🕐⏱⏳⌛'),
'mat_troi':(mat_troi,'☀🌞'),'mua':(mua,'🌧☔☁⛈'),'ca_phe':(coc,'☕🍵'),'bia':(bia,'🍺🍻🥂🍷'),'nhac':(nhac,'🎵🎶♪♫'),'oto':(oto,'🚗🚕🚙'),'may_bay':(may_bay,'✈🛫🛬'),'hoa':(hoa,'🌹🌸🌺🌷💐🌼🌻'),
'chay':(nguoi_chay,'🏃'),'dap_xe':(xe_dap,'🚴🚲'),'boi':(boi,'🏊'),'tien':(tien,'💰💵💸💲'),'100':(tram,'💯'),
'phai':(lambda b:mui(b,0),'→➡⇒👉➜'),'trai':(lambda b:mui(b,180),'←⬅👈'),'len':(lambda b:mui(b,-90),'↑⬆👆☝'),'xuong':(lambda b:mui(b,90),'↓⬇👇'),
}
# dùng lại hình có sẵn trong font / hình trống 1 cột
CO_SAN={'❗':'!','❕':'!','‼':'!','❓':'?','❔':'?','●':'•','▪':'•','■':'•','◆':'•','○':'•','◦':'•','►':'›','▶':'›','▸':'›','‣':'•','⁃':'-','−':'-','‑':'-','‐':'-','‒':'-','―':'-','─':'-','━':'-','│':'|','┃':'|','≥':'>','≤':'<','≈':'~','′':"'",'″':'"','⁄':'/',
 '\u2002':' ','\u2003':' ','\u2004':' ','\u2005':' ','\u2006':' ','\u2007':' ','\u2008':' ','\u2009':' ','\u200a':' ','\u202f':' ','\u205f':' ','\u3000':' ','\u2028':' ','\u2029':' '}
# ký tự ẩn, dấu tách rời không ghép được, ký hiệu lỗi: thành khoảng trống 1 cột, không bao giờ ra ô vuông hay dấu hỏi
TRONG=[0xAD,0x300,0x301,0x302,0x303,0x304,0x306,0x307,0x308,0x309,0x30A,0x30C,0x31B,0x323,0x327,0xFE0E,0xFE0F,0x20E3,0x2640,0x2642,0xFEFF,0xFFFD]+list(range(0x200B,0x2010))+list(range(0x202A,0x202F))+list(range(0x2060,0x2070))+list(range(0x1F3FB,0x1F400))
THAY=[0xAD,0xFFFD,0xFFFC]                      # các ký tự font đã có hình nhưng phải thay
# khi font hết chỗ thì bỏ lần lượt các hình này
BO_TRUOC=['tien','boi','dap_xe','may_bay','hoa','nhac','100','bia','oto','lich','may_anh','co_bap','mua','tim_vo','ong_nghe','banh','ok','om','ngu','khong_thich','mat_troi','qua','dong_ho','kinh','hon','ghim']
PX=(14,16,19,21,28);NET=(1.15,1.45,1.35,1.5,2.4)
def ve(ten,n):
    b=But(PX[n],NET[n]);TEN[ten][0](b);return b.ra()
if __name__=='__main__':
    import sys;W=17;S=(5,4,4,3,3);im=Image.new('L',(1500,2600),255);y=6
    for n in range(5):
        for i,t in enumerate(TEN):
            g=ve(t,n);q=Image.new('L',(len(g[0]),len(g)));q.putdata([255-p*85 for r in g for p in r]);q=q.resize((q.width*S[n],q.height*S[n]),0)
            c=PX[n]*S[n]+14;im.paste(q,(8+(i%W)*c,y+(i//W)*c))
        y+=((len(TEN)-1)//W+1)*c+10
    im.crop((0,0,1500,y)).save(sys.argv[1]);print(len(TEN),'hình',sum(len(v[1]) for v in TEN.values()),'ký tự',y)
