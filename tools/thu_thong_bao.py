"""Chạy mã máy của đồng hồ trên máy tính với các tin nhắn khó. Chạy trong tools: python thu_thong_bao.py 0   (0 đến 4 là cỡ chữ; cần chạy dung_firmware.sh trước)"""
import sys,unicodedata;sys.path.insert(0,'../tools');sys.stdout.reconfigure(encoding='utf-8')
import font,emoji;from vn import VN;from gia_lap import May,ve
cu=bytearray(open('../out/tam/buoc-1.RGN','rb').read()[0x3c:]);moi=bytearray(open('../out/GUPDATE.RGN','rb').read()[0x3c:])
font.set_table(bytes(cu));A,B=May(cu),May(moi);N=lambda s:unicodedata.normalize('NFD',s)
FT=[a+0x1000 for a in font.FONTS]
hinh=lambda m,f,s:ve(m,f,s.encode() if isinstance(s,str) else s)
v='Chị Nguyễn hỏi: tối nay ăn phở được không? ĐƯỜNG ƯỚT, Ổ KHÓA ỄNH'
loi=0
def kt(ten,dk):
    global loi;loi+=not dk;print('ĐẠT ' if dk else 'LỖI ',ten)
CHON=[int(x) for x in sys.argv[1:]] or range(5)
for n,f in enumerate(FT):
    if n not in CHON:continue
    fo,fn=hinh(A,f,'\ufffd')[0][0],hinh(A,f,'\ufffc')[0][0]
    def anh(m,o):
        fw=m.fw;h=int.from_bytes(fw[f-0x1000+0x16:f-0x1000+0x18],'little');a,w=o;st=(w*2+7)//8;p=a-0x1000
        r,_=font.dec(bytes(fw[p:p+st*h*2+64]),(st*h+3)//4);return w,r[:st*h]
    A0={c:anh(A,hinh(A,f,c)[0][0]) for c in list(map(chr,range(32,127)))+VN};B0={c:anh(B,hinh(B,f,c)[0][0]) for c in A0}
    kt(f'cỡ {n}: {len(A0)} chữ thường gặp giống hệt bản đang cài',A0==B0)
    kt(f'cỡ {n}: đủ 134 chữ Việt gửi kiểu dấu tách rời',all((lambda r:len(r[0])==1 and anh(B,r[0][0])==B0[c])(hinh(B,f,N(c))) for c in VN))
    kt(f'cỡ {n}: câu dấu tách rời = câu thường',[anh(B,x) for x in hinh(B,f,N(v))[0]]==[anh(B,x) for x in hinh(B,f,v)[0]])
    la={anh(A,fo),anh(A,fn)}
    T=['\u200e\u2068Chị Hằng\u2069','7:30\u202fPM','\ufffc Ảnh','ok 😊👍🏻❤️','🧿 lạ','𝗞𝗵𝘂𝘆ế𝗻','x\ufffdy','👨‍👩‍👧','中文 한글 ไทย عربي','▪ A ► B ─ │ ●']
    kt(f'cỡ {n}: 10 tin khó không ra ô vuông / dấu hỏi lạ',not any(anh(B,x) in la for t in T for x in hinh(B,f,t)[0]))
    d=v.encode();q=N(v+' 😊').encode();du=1
    for s in(d,q):
        for k in range(len(s)+1):
            o,doc=hinh(B,f,s[:k]);du&=doc==k+1 and not any(anh(B,x) in la for x in o)
    kt(f'cỡ {n}: cắt cụt ở mọi vị trí ({len(d)+len(q)+2} ca): không ký tự lạ, không đọc lố',du)
if 0 not in CHON:print('TỔNG LỖI',loi);sys.exit()
vuot=sum(hinh(A,FT[2],v.encode()[:k])[1]!=k+1 for k in range(len(v.encode())+1));print('bản đang cài: số vị trí cắt làm đồng hồ đọc lố quá cuối tin:',vuot)
import random;random.seed(1)
for i in range(400):
    s=bytes(random.choice((random.randrange(1,256),0xCC,0xE1,0xF0,0x65)) for _ in range(random.randrange(1,24)));o,doc=hinh(B,FT[i%5],s);loi+=doc!=len(s)+1
print('400 chuỗi rác ngẫu nhiên: xong');print('TỔNG LỖI',loi)
