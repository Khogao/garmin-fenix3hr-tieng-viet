"""Dựng out/vietnam.ln2 từ dich/cau-dich.tsv. Không đụng firmware.
Chạy trong tools: python dung_ban_dich.py 03.36      (số phải cao hơn bản trên đồng hồ)"""
import sys,re,os;sys.stdout.reconfigure(encoding='utf-8')
from cau_dich import EN,VI,GH,PT,BANG,rong,rong_toi_da,doc
SO=sys.argv[1];assert re.fullmatch(r'\d\d\.\d\d',SO),'số bản có dạng 03.36'
RA='../out/vietnam.ln2';CU=doc(RA) if os.path.exists(RA) else {}
ma={c:i+128 for i,c in reversed(list(enumerate(map(chr,BANG))))}
la={c for v in VI.values() for c in v if ord(c)>127 and c not in ma};assert not la,('chữ không có trong firmware',la)
enc=lambda s:bytes(ord(c) if ord(c)<128 else ma[c] for c in s)
cho=lambda s:sorted(re.findall(r'%\d(?!\d)|\\n',s));pt=lambda s:set(re.findall(r'%(?!\d)(.?)',s));u=lambda s:len(s.encode())
okpt=PT|{c for e in EN.values() for c in pt(e)}
so_lieu=lambda k:k.split('_')[0] not in('SETUP','NOTIFICATION','WIDGET','ALERT','ALERTS','SELECT','LIST','GOLF','SUMMARY','MENU','STATUS','MESSAGE','LST','STP')
loi=doi=0
for k,v in VI.items():
    e=EN[k]
    if cho(v)!=cho(e):print('LỖI chỗ điền',k,e,v);loi+=1
    if pt(v)-okpt:print('LỖI cặp %',k,v);loi+=1
    if not v.strip() or v!=v.strip() and e==e.strip():print('LỖI khoảng trắng',k);loi+=1
    if 'CHOOSE_NAME' in k and u(v)>23:print('LỖI tên hoạt động quá 23 byte',k,v);loi+=1
    if v!=CU.get(k):          # chỉ nhắc độ rộng cho câu vừa đổi
        doi+=1;L=rong_toi_da(k);D=so_lieu(k)
        L=max(L,95 if k.endswith('_STR_S') and D else 123 if k.endswith('_STR_M') and D else 110 if k.endswith('_STR_L') else 0)
        print('ĐỔI',k,'|',e,'|',CU.get(k),'->',v)
        if rong(v)>L:print('   RỘNG',rong(v),'giới hạn',L)
        if u(v)>max(u(e),GH.get(k,[0,0])[1],24):print('   DÀI',u(v),'byte')
tong=sum(u(v)+1 for v in VI.values());assert tong<65535-5087,'tổng các câu quá dài'
if loi:sys.exit(f'{loi} lỗi, chưa ghi tệp')
open(RA,'wb').write(b'006-D5590-17|v'+SO.encode()+b'\n'+b''.join(b'TXT_'+k.encode()+b'\t'+enc(v)+b'\n' for k,v in VI.items()));assert doc(RA)==VI
print('XONG bản',SO,'|',len(VI),'câu, đổi',doi)
