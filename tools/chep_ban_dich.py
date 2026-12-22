"""Chỉ chép tệp ngôn ngữ (không đụng firmware): sao lưu, chép, kiểm từng byte.
Dùng: python -I tools/chep_ban_dich.py [--root THƯ_MỤC_THỬ]"""
import argparse,datetime,hashlib,os,re,shutil,string,sys,time
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a=argparse.ArgumentParser();a.add_argument('--root');a=a.parse_args()
S=os.path.join(P,'out','vietnam.ln2')
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
def stop(m):print('DỪNG:',m);sys.exit(1)
sys.stdout.reconfigure(encoding='utf-8')
def ver(p):
    h=open(p,'rb').read(40).split(b'\n')[0].decode();m=re.fullmatch(r'006-D5590-17\|v(\d+)\.(\d+)',h)
    return (int(m[1]),int(m[2])) if m else stop('đầu tệp lạ '+h)
root=None
for r in ([a.root] if a.root else [c+':/' for c in string.ascii_uppercase if c!='C']):
    try:x=open(os.path.join(r,'GARMIN','GarminDevice.xml'),encoding='utf8').read()
    except OSError:continue
    if '<PartNumber>006-B2413-00</PartNumber>' in x:root=r;break
if not root:stop('không thấy đồng hồ')
if '<SoftwareVersion>560<' not in x:stop('firmware không phải 5.60; bảng mã có thể khác')
T=os.path.join(root,'GARMIN','TEXT');D=os.path.join(T,'vietnam.ln2')
if not os.path.exists(D):stop('đồng hồ không có vietnam.ln2; chưa cài firmware này?')
if ver(S)<=ver(D):stop(f'phiên bản {ver(S)} không cao hơn bản trên đồng hồ {ver(D)}')
# Đồng hồ chỉ đổi tên hoạt động khi tên đang lưu khớp ngôn ngữ hiện tại; tên mặc định đổi thì phải sang English trước khi chép
ten=lambda p:{l for l in open(p,'rb').read().split(b'\n') if b'PROFILE_CHOOSE_NAME_' in l}
if ten(S)!=ten(D):
    sys.path.insert(0,os.path.join(P,'tools'));from fitdump import msgs
    SP=os.path.join(root,'GARMIN','SPORTS');n=[]
    for f in os.listdir(SP):
        b=open(os.path.join(SP,f),'rb').read()
        for m,r in msgs(b):
            if m==12:o,z,_=r[3];n.append(b[o:o+z].split(b'\0')[0])
    if not n:stop('không đọc được tên hoạt động')
    if any(not x.isascii() for x in n):stop('tên hoạt động đang là tiếng Việt; trên đồng hồ chọn English trước, rồi cắm lại')
B=os.path.join(P,'_luu-tru','dong-ho-TEXT-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));os.makedirs(B)
shutil.copyfile(D,os.path.join(B,'vietnam.ln2'))
if sha(D)!=sha(os.path.join(B,'vietnam.ln2')):stop('bản sao lưu lệch')
tmp=os.path.join(T,'VITMP.BIN')
with open(S,'rb') as i,open(tmp,'wb') as o:
    while (c:=i.read(65536)):o.write(c);o.flush();os.fsync(o.fileno())
if sha(tmp)!=sha(S):os.remove(tmp);stop('chép lệch, đồng hồ giữ bản cũ')
os.replace(tmp,D)
if sha(D)!=sha(S):stop('kiểm cuối lệch')
print('XONG',ver(S),'sao lưu:',B)
