"""Sao lưu đồng hồ, chép firmware và bản dịch vào, so lại từng byte. Trước khi cắm phải chọn English trên đồng hồ.
Chạy: python -I tools/cai_firmware.py [--root THƯ_MỤC_THỬ] [--wait SỐ_GIÂY_CHỜ_ĐỒNG_HỒ]"""
import argparse,datetime,hashlib,os,re,shutil,string,sys,time
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NGUON={'GUPDATE.RGN':os.path.join(P,'out','GUPDATE.RGN'),'vietnam.ln2':os.path.join(P,'out','vietnam.ln2')}
sys.path.insert(0,os.path.join(P,'tools'))
a=argparse.ArgumentParser();a.add_argument('--root');a.add_argument('--wait',type=int,default=0);a=a.parse_args()
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
def say(*x):print(time.strftime('%H:%M:%S'),*x,flush=True)
def stop(m):say('STOP',m);sys.exit(1)
def find():
    for r in ([a.root] if a.root else [c+':/' for c in string.ascii_uppercase if c!='C']):
        try:
            s=open(os.path.join(r,'GARMIN','GarminDevice.xml'),encoding='utf8').read()
        except OSError:continue
        if '<PartNumber>006-B2413-00</PartNumber>' in s:return r,s
from check_accept import check
SHA={n:sha(p) for n,p in NGUON.items()};b=open(NGUON['GUPDATE.RGN'],'rb').read()
if check(NGUON['GUPDATE.RGN'])!='ACCEPT' or sum(b[0x3c:])&255:stop('firmware file is not valid')
if not open(NGUON['vietnam.ln2'],'rb').read(16).startswith(b'006-D5590-17|v'):stop('language file is not valid')
end=time.time()+a.wait
def _raise(e):raise e
def run():
    while not (f:=find()):
        if time.time()>end:stop('watch not found')
        time.sleep(2)
    time.sleep(0 if a.root else 5)
    root,xml=find() or stop('watch disconnected')
    G=os.path.join(root,'GARMIN');T=os.path.join(G,'TEXT')
    if os.path.exists(os.path.join(G,'VITMP.BIN')):os.remove(os.path.join(G,'VITMP.BIN'));say('removed partial file of the last attempt')
    v=re.search(r'<SoftwareVersion>(\d+)',xml).group(1);say('watch found',root,'firmware',v)
    if v!='560':stop('installed firmware is not 560, a person must look first')
    if shutil.disk_usage(root).free<6_000_000:stop('not enough free space')
    B=os.path.join(P,'_luu-tru','dong-ho-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    n=0
    for d,_,fs in os.walk(G,onerror=_raise):
        q=os.path.join(B,'GARMIN',os.path.relpath(d,G));os.makedirs(q,exist_ok=True)
        for x in fs:
            shutil.copyfile(os.path.join(d,x),os.path.join(q,x));n+=1
    say('backup files',n,B)
    def put(src,dst):
        tmp=os.path.join(os.path.dirname(dst),'VITMP.BIN')
        with open(src,'rb') as i,open(tmp,'wb') as o:
            k=0
            while (c:=i.read(65536)):
                o.write(c);o.flush();os.fsync(o.fileno());k+=len(c)
                if k%524288==0:say('  written',k)
        if sha(tmp)!=sha(src):os.remove(tmp);stop('copy differs: '+dst)
        os.replace(tmp,dst)
    def drop(p):   # remove from the watch only when the backup copy is identical
        if os.path.exists(p):
            q=os.path.join(B,'GARMIN',os.path.relpath(p,G))
            if not os.path.exists(q) or sha(q)!=sha(p):stop('backup differs: '+p)
            os.remove(p);say('moved to backup',os.path.basename(p))
    # tên hoạt động phải đang là tiếng Anh, nếu không đồng hồ không tự đổi tên theo ngôn ngữ mới
    from fitdump import msgs
    ten=[]
    for x in os.listdir(os.path.join(G,'SPORTS')):
        b=open(os.path.join(G,'SPORTS',x),'rb').read()
        ten+=[b[r[3][0]:r[3][0]+r[3][1]].split(b'\0')[0] for m,r in msgs(b) if m==12]
    if not ten:stop('cannot read activity names')
    if any(not x.isascii() for x in ten):stop('activity names are Vietnamese: choose English on the watch first; nothing was written')
    drop(os.path.join(G,'GUPDATE.RGN'));os.makedirs(T,exist_ok=True)
    put(NGUON['vietnam.ln2'],os.path.join(T,'vietnam.ln2'));say('vietnam.ln2 ok')
    for x in os.listdir(T):   # chỉ giữ Tiếng Việt và English (English nằm sẵn trong firmware)
        if x.lower().endswith('.ln2') and x!='vietnam.ln2':drop(os.path.join(T,x))
    put(NGUON['GUPDATE.RGN'],os.path.join(G,'GUPDATE.RGN'));say('GUPDATE.RGN ok')
    time.sleep(2)
    for q,h in ((os.path.join(G,'GUPDATE.RGN'),SHA['GUPDATE.RGN']),(os.path.join(T,'vietnam.ln2'),SHA['vietnam.ln2'])):
        if sha(q)!=h:stop('final check failed: '+q)
    say('DONE all bytes match; TEXT =',os.listdir(T))

while True:
    try:
        run();break
    except OSError as e:
        say('connection lost, nothing half-written is active; waiting again:',e);time.sleep(5)
