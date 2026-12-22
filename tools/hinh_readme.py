"""Vẽ hình cho README từ font  và câu dịch thật. Chạy trong tools: python hinh_readme.py"""
import sys,os;sys.path.insert(0,'../tools')
from xem_chu import nap,dong,L
from cau_dich import VI
from PIL import Image,ImageDraw
F=nap('../out/GUPDATE.RGN')[1];CAU=set(VI.values());os.makedirs('../docs',exist_ok=True)
def chu(n,t,den=0,nen=255):
    R=dong(F[n],t);im=Image.new('L',(len(R[0]),len(R)));im.putdata([nen+(den-nen)*p//3 for r in R for p in r]);return im
def m(t):assert t in CAU,('không có trong bản dịch',t);return t
def man():return Image.new('L',(218,218),255)
def giua(im,n,t,y,cx=109,den=0,nen=255):g=chu(n,t);im.paste(den,(round(cx-g.width/2),y),chu(n,t,255,0));return g
def ds(muc,x=46):
    im=man();d=ImageDraw.Draw(im)
    for t,n,y in zip(muc,(3,3,4,3,3),(28,57,90,132,161)):im.paste(0,(x,y),chu(n,m(t),255,0))
    for y in(87,130):d.line((0,y,218,y),fill=0)
    d.polygon([(103,18),(115,18),(109,12)],fill=0);d.polygon([(103,198),(115,198),(109,204)],fill=0);return im
def so():
    im=man();d=ImageDraw.Draw(im)
    for y in(62,109,156):d.line((0,y,218,y),fill=0)
    d.line((109,62,109,156),fill=0)
    for t,v,cx,y in(('Thời gian','42:18',109,10),('Nhịp tim','148',55,62),('Cadence','172',163,62),('Pace TB','5:32',55,111),('Cự ly','7,65',163,111)):
        giua(im,0,m(t),y,cx);giua(im,4,v,y+(14 if y<20 else 12),cx)
    giua(im,0,m('Power'),158);giua(im,3,'236',173);return im
def tin():
    im=man();ImageDraw.Draw(im).rectangle((0,0,218,48),fill=0);giua(im,1,m('Thông báo'),20,den=255,nen=0)
    for i,t in enumerate(('Mai 7 giờ chạy bộ','ở công viên nhé 🏃','Nhớ mang nước 😊','trời có thể mưa 🌧','Hẹn gặp 👍❤')):giua(im,2,t,54+i*27)
    return im
def vo(im,k=2):
    s=218*k;b=18*k;o=Image.new('RGBA',(s+2*b,s+2*b),(0,0,0,0));M=Image.new('L',((s+2*b)*4,)*2,0);ImageDraw.Draw(M).ellipse((0,0,(s+2*b)*4-1,(s+2*b)*4-1),fill=255)
    o.paste((38,41,39,255),(0,0),M.resize((s+2*b,)*2,Image.LANCZOS))
    M=Image.new('L',(s*4,s*4),0);ImageDraw.Draw(M).ellipse((0,0,s*4-1,s*4-1),fill=255)
    o.paste(im.resize((s,s),0).convert('RGBA'),(b,b),M.resize((s,s),Image.LANCZOS));return o
S={'hoat-dong':ds(['Chạy trail','Chạy indoor','Đạp xe','Bơi biển/hồ','Chèo máy']),'cai-dat':ds(['Thời tiết','Điểm Stress','Cảm biến','HR zone','Hệ thống']),'so-lieu':so(),'thong-bao':tin()}
for n,i in S.items():vo(i).save(f'../docs/man-{n}.png')
def bang(ten,ls,k=2):
    khoi=[]
    for n,f in enumerate(F):
        g=[chu(n,t) for t in ls];khoi.append((f.h,g))
    W=max(i.width for _,g in khoi for i in g)+24;H=sum(30+sum(i.height+4 for i in g)+14 for _,g in khoi);im=Image.new('L',(W,H),255);d=ImageDraw.Draw(im);y=0
    for h,g in khoi:
        d.rectangle((0,y,W,y+21),fill=225);im.paste(chu(0,f'Cỡ {h}',nen=225),(12,y+2));y+=30
        for i in g:im.paste(i,(12,y));y+=i.height+4
        y+=14
    im.resize((W*k,H*k),0).save(f'../docs/{ten}.png',optimize=True);print(ten,W*k,H*k)
bang('bang-chu',L)
bang('cau-menu',['  '.join(map(m,r)) for r in(['Chạy trail','Đạp trong nhà','Bơi bể','Leo núi'],['Nhiệt độ','Trang dữ liệu','Độ cao','Tỷ lệ nảy'],['Tạo điểm mốc','Không làm phiền','Mốc kế tiếp'],['Tốc độ','Cự ly','Độ cao','Bình minh'])])
