"""Vẽ một dòng tin bằng chính hàm vẽ của đồng hồ (0x151806) trong Unicorn, ra ảnh. Dùng: python ve_that.py ra.png"""
import sys,struct
from unicorn import *;from unicorn.arm_const import *
from PIL import Image
import thu_han as t
GC=0x2000A000;BM=0x2000A100;KHUNG=0x20020000;W=218
class Ve(t.May):
    def __init__(s,fw,**k):
        super().__init__(fw,**k);s.hp=0x20012000
        for a,f in{0xdb1bc:s.xin,0xa06a4:lambda h,*_:h,0x86398:lambda *_:0}.items():s.u.hook_add(UC_HOOK_CODE,lambda u,a,z,g,f=f:s.ngoai(f),begin=a,end=a)
    def xin(s,n,*_):p=s.hp;s.hp+=(n+15)&~7;assert s.hp<KHUNG;return p
    def ve_dong(s,f,chuoi,x=2,y=0,H=44,goi=0x151806):
        u=s.u;s.hp=0x20012000;st=(W+7)//8*4;u.mem_write(KHUNG,b'\xff'*(st*H));u.mem_write(0x20001000,(chuoi if isinstance(chuoi,bytes) else chuoi.encode())+b'\0'*8)
        u.mem_write(BM,struct.pack('<IHHBBHHHII',KHUNG,W,H,4,0,0,st,0,0,0))
        g=bytearray(0x80);p=lambda o,v,k='<H':struct.pack_into(k,g,o,v)
        asc=struct.unpack('<H',u.mem_read(f+0x18,2))[0]
        p(0x30,x);p(0x2e,y+asc)
        p(0x1e,H);p(0x20,W);p(0x26,15);p(0x28,0);p(0x38,BM,'<I')
        for o in(0x50,0x52,0x54,0x56):p(o,0x1000)
        u.mem_write(GC,bytes(g));s.goi(goi,GC,f,0x20001000,0,2)
        d=bytes(u.mem_read(KHUNG,st*H));im=Image.new('L',(W,H))
        for yy in range(H):
            for xx in range(W):im.putpixel((xx,yy),(d[yy*st+xx//2]>>(4*(xx&1))&15)*17)
        return im
if __name__=='__main__':
    m=Ve(t.FW,tep=t.HZ);assert m.nap()
    D=[(2,'Chị Hằng: 你好, see you'),(2,'明天上午十点在机场见。'),(2,'谢谢！ＯＫ 😊 繁體認證'),(1,'您的快递已到达小区门口'),(3,'设置 Cài đặt Settings'),(0,'心率 128 bpm 平均功率'),(4,'天气 28°')]
    o=Image.new('L',(W,44*len(D)),255)
    for i,(n,c) in enumerate(D):o.paste(m.ve_dong(t.FT[n],c),(0,44*i))
    o.resize((W*3,o.height*3),0).save(sys.argv[1]);print('XONG',m.ngoaile[:2])
