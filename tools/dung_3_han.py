"""Bước 3 (chỉ cho bản Anh–Hoa–Việt): thêm phần đọc chữ Hán vào out/GUPDATE.RGN (v5.8). Ra out/han/GUPDATE.RGN.
Cần Rust: rustup target add thumbv7em-none-eabi. Chạy trong tools: python dung_3_han.py"""
import struct,subprocess,os,hashlib,sys
from ghep_dau import bl
sys.stdout.reconfigure(encoding='utf-8')
DC=0x1E6A40;HET=0x1E710C                      # khoảng trống ở đuôi font cỡ 38
def dich():
    subprocess.run(['rustc','--target','thumbv7em-none-eabi','-C','opt-level=z','-C','lto=fat','-C','codegen-units=1','-C','panic=abort','-C','relocation-model=static','-C','link-arg=-Than.ld','-C',f'link-arg=--defsym=DIA_CHI={DC:#x}','-C','link-arg=--no-gc-sections','-C','link-arg=--entry=noi','-o','../../out/han/han.elf','han.rs'],cwd='han',check=True)
    e=open('../out/han/han.elf','rb').read();u=lambda f,o:struct.unpack_from('<'+f,e,o)
    so,=u('I',32);n,sx=u('HH',48);S=[u('10I',so+40*i) for i in range(n)];ten=S[sx][4]
    nm=lambda b,o:e[b+o:e.index(b'\0',b+o)].decode()
    T=[s for s in S if s[2]&2 and s[5]];assert len(T)==1 and nm(ten,T[0][0])=='.text' and T[0][3]==DC,[(nm(ten,s[0]),hex(s[3]),s[5]) for s in T]
    sy=next(s for s in S if s[1]==2);st=S[sy[6]][4];D={}
    for o in range(sy[4],sy[4]+sy[5],16):
        a=u('IIIBBH',o);D[nm(st,a[0])]=a[1]&~1
    return e[T[0][4]:T[0][4]+T[0][5]],D
def bw(at,to):b=bytearray(bl(at,to));b[3]&=~0x40;return bytes(b)     # b.w = bl bỏ bit ghi lr
def va(fw):
    p=lambda a:a-0x1000
    def doi(a,cu,moi):
        cu=bytes.fromhex(cu);assert fw[p(a):p(a)+len(cu)]==cu,(hex(a),fw[p(a):p(a)+len(cu)].hex());fw[p(a):p(a)+len(moi)]=moi
    ma,D=dich();assert DC+len(ma)<=HET and not any(fw[p(DC)-2:p(DC)+len(ma)+16]),len(ma)
    fw[p(DC):p(DC)+len(ma)]=ma
    doi(0x247f2,'00e0',struct.pack('<H',0xE000|((0x2473a-0x247f6)//2&0x7ff)))   # tìm thấy: về thẳng đường cũ
    doi(0x247f4,'00212046',bw(0x247f4,D['noi']))                                 # không thấy: hỏi bộ chữ Hán
    doi(0x165b34,'80b58ab0',bw(0x165b34,D['nap']))                               # thay hàm chép ERR_RAM.bin
    doi(0x10fd0,'07b5',b'\x70\x47')                                              # không ghi ERR_RAM đè lên bộ chữ
    doi(0x179b84,'18ed0200',struct.pack('<I',0x2ed20))                           # xóa thêm 8 byte RAM lúc khởi động
    n=0
    for a in range(0x11b05c,0x11b58c,2):                                         # hàm ngắt dòng: đổi các lệnh gọi 'là chữ cái'
        if fw[p(a):p(a)+4]==bl(a,0x6e750):fw[p(a):p(a)+4]=bl(a,D['chu_cai']);n+=1
    assert n==3,n
    # --- menu tiếng Hoa: lấy mục ngôn ngữ số 18 (tiếng Nga; font đã bỏ chữ Nga), chữ trong tệp là UTF-8
    doi(0x18fda4,'Русский'.encode().hex(),'中文'.encode().ljust(14,b'\0'))
    doi(0x193bbd,b'0:\\Garmin\\Text\\greek.ln2\0'.hex(),b'0:\\Garmin\\Text\\china.ln2\0')
    doi(0x1d2414,'e304',struct.pack('<H',0xfde9))                                # bảng mã của mục 18: UTF-8
    for a,cu in((0xe8c52,'a4bf'),(0x165422,'a8bf'),(0x165428,'a8bf')):doi(a,cu,b'\x00\xbf')   # nhận UTF-8 dù không nằm trong danh sách bảng mã 8 bit
    fw[p(0x1d1360):p(0x1d136c)]=fw[p(0x1d1288):p(0x1d1294)]                      # bàn phím nhập chữ: như tiếng Anh
    return len(ma),D
if __name__=='__main__':
    os.makedirs('../out/han',exist_ok=True)
    R=open('../out/GUPDATE.RGN','rb').read();fw=bytearray(R[0x3c:]);cu=bytes(fw)
    n,D=va(fw);fw[-1]=(fw[-1]-sum(fw))&255
    o=R[:0x3c]+bytes(fw);open('../out/han/GUPDATE.RGN','wb').write(o)
    khac=sum(a!=b for a,b in zip(cu,fw));print('mã',n,'byte /',HET-DC,'| đổi',khac,'byte | nap',hex(D['nap']),'hinh',hex(D['hinh']),'| sha',hashlib.sha256(o).hexdigest()[:16])
