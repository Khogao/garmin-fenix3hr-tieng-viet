"""Vẽ chữ từ font trong firmware đang cài ra ảnh PNG để soi. Chạy trong tools: python xem_chu.py THƯ_MỤC_RA"""
import sys;sys.path.insert(0,'../tools')
import font
from PIL import Image
def nap(p,bo=0x3c):
    d=open(p,'rb').read()[bo:];font.set_table(d);return d,[font.Font(d,a) for a in font.FONTS]
def dong(f,t,gl=None):
    R=[[] for _ in range(f.h)]
    for c in t:
        g=(gl or {}).get(c) or font.unpack(f,f.idx(ord(c)))[0]
        for y in range(f.h):R[y]+=g[y]
    return R
def anh(rows,k,p):
    W=max(map(len,rows));im=Image.new('L',(W,len(rows)),255)
    for y,r in enumerate(rows):
        for x,v in enumerate(r):im.putpixel((x,y),255-v*85)
    im.resize((W*k,len(rows)*k),0).save(p)
L=['ăâđêôơư àáảãạ ằắẳẵặ ầấẩẫậ èéẻẽẹ ềếểễệ','ìíỉĩị òóỏõọ ồốổỗộ ờớởỡợ ùúủũụ ừứửữự ỳýỷỹỵ','ĂÂĐÊÔƠƯ ÀÁẢÃẠ ẰẮẲẴẶ ẦẤẨẪẬ ÈÉẺẼẸ ỀẾỂỄỆ','ÌÍỈĨỊ ÒÓỎÕỌ ỒỐỔỖỘ ỜỚỞỠỢ ÙÚỦŨỤ ỪỨỬỮỰ ỲÝỶỸỴ']
if __name__=='__main__':
    d,F=nap('../out/GUPDATE.RGN')
    for n,f in enumerate(F):
        R=[]
        for l in L:R+=dong(f,l)+[[0]]*3
        anh(R,(5,4,3,3,2)[n],f'{sys.argv[1]}/f{n}.png');print(n,f.h,len(R))
