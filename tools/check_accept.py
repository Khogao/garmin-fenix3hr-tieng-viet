"""Replay the watch's own update check (code 0xb9a10..0xb9ac4, 0x12c500, 0x12c53c) on a file.
Usage: python -I check_accept.py file..."""
import struct,sys
def check(p):
    f=open(p,'rb').read()
    # 0x12c500: 5-byte magic, then relative seek 0x28
    if f[:5]!=b'KpGrd':return 'DELETE: bad magic'
    pos=5+0x28
    ok=False
    while True:
        # 0x12c53c: skip 4, read 3 (must start 'R'), skip 4, read size
        h=f[pos+4:pos+7]
        if len(h)<3 or h[:1]!=b'R':break
        reg=h[1];size=struct.unpack_from('<I',f,pos+11)[0];pos+=15;ok=True
        if reg==0x0e:
            b=f[pos+0x1feff0:pos+0x1ff000]
            if len(b)<16:return 'DELETE: too short'
            model,ver=struct.unpack_from('<HH',b,10);pos+=0x1ff000
            if model!=2413:return f'DELETE: model read as {model}, need 2413 (region starts {f[pos-0x1ff000:pos-0x1ff000+5]})'
            print('   model',model,'version',ver)
        else:pos+=size
    return 'ACCEPT' if ok else 'no region'
if __name__=='__main__':
    for p in sys.argv[1:]:print(p,'->',check(p))
