"""In cấu trúc tệp FIT: python fitdump.py tệp..."""
import struct,sys
def crc(b):
    T=[0,0xCC01,0xD801,0x1400,0xF001,0x3C00,0x2800,0xE401,0xA001,0x6C00,0x7800,0xB401,0x5000,0x9C01,0x8801,0x4400];c=0
    for x in b:
        for n in(x&15,x>>4):c=((c>>4)&0xfff)^T[c&15]^T[n]
    return c
def msgs(b):
    """-> (global num, {field:(offset,size,basetype)}) cho từng bản ghi dữ liệu"""
    h=b[0];n=struct.unpack_from('<I',b,4)[0];p=h;D={};E=h+n
    while p<E:
        q=b[p];p+=1
        if q&0x80:l=(q>>5)&3
        else:l=q&15
        if not q&0x80 and q&0x40:
            e='<>'[b[p+1]];g=struct.unpack_from(e+'H',b,p+2)[0];k=b[p+4];p+=5
            F=[tuple(b[p+3*i:p+3*i+3]) for i in range(k)];p+=3*k;dv=0
            if q&0x20:
                j=b[p];p+=1;dv=sum(b[p+3*i+1] for i in range(j));p+=3*j
            D[l]=(g,F,dv)
        else:
            g,F,dv=D[l];r={}
            for f,s,t in F:r[f]=(p,s,t);p+=s
            p+=dv;yield g,r
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for f in sys.argv[1:]:
        b=open(f,'rb').read();n=struct.unpack_from('<I',b,4)[0]
        print('==',f,len(b),'hdr',b[0],'data',n,'crc hdr',b[0]==14 and crc(b[:12])==struct.unpack_from('<H',b,12)[0],'crc',crc(b[:-2])==struct.unpack_from('<H',b,len(b)-2)[0])
        for g,r in msgs(b):
            print(g,{k:(b[o:o+s].split(b'\0')[0].decode('utf8','replace') if t==7 else b[o:o+s].hex()) if s<40 else s for k,(o,s,t) in r.items() if t==7 or s<=4 and b[o:o+s].strip(b'\xff')} if g in(0,12,206) or any(t==7 for _,_,t in r.values()) else '')
