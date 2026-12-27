"""Dựng out/china.ln2 (menu tiếng Hoa) từ bản dịch chính hãng của Garmin cho fenix 3: goc/fenix3_Text_Chinese_360.rgn.
Tải: https://download.garmin.com/software/fenix3_Text_Chinese_360.rgn . Chạy trong tools: python dung_menu_hoa.py 03.60"""
import sys,re,json;sys.stdout.reconfigure(encoding='utf-8')
SO=sys.argv[1];assert re.fullmatch(r'\d\d\.\d\d',SO)
b=open('../goc/fenix3_Text_Chinese_360.rgn','rb').read();H={}
for l in b[b.index(b'006-D'):].split(b'\n')[1:]:
    if b'\t' in l:k,v=l.split(b'\t',1);H[k.decode()]=v.decode('gb18030')
V=[l.split(b'\t')[0].decode() for l in open('../out/vietnam.ln2','rb').read().split(b'\n')[1:] if b'\t' in l]
from cau_dich import EN
GH=json.load(open('../goc/gioi-han.json',encoding='utf-8'))['khoa']
H['TXT_LANG_ID_STR_M']='中文'
# rút gọn các câu dài hơn mọi bản dịch từng dùng trên máy này
H['TXT_Altimeter_Cal_Fail_STR_M']='校准失败\\n信息不足';H['TXT_SETUP_DATA_FLD_CAT_Added_Fields_FRMT_STR_M']='已添加%1个数据栏'
H['TXT_SETUP_SENSORS_Speed_Cadence_FRMT_STR_L']='速度/踏频 - %1';H['TXT_SUMMARY_ACTIVITY_LAP_DETAILS_TITL_Interval_IM_FRMT_STR_S']='第%1圈-混合泳'
for x,y in(('Heart','心率'),('HR','心率'),('Power','功率')):
    k=f'TXT_SETUP_TIME_IN_ZONE_OPTNS_Time_In_{x}_Zone_FRMT_STR_S'
    if k in H:H[k]=f'{y}区间%1时间'
for k in H:
    if k.startswith('TXT_Until_') and '_PERCENT_' in k:H[k]=re.sub(r' *([<>]) *',r'\1',H[k].replace('直到','').replace('上一步的','上步')).replace('%1 ','%1')
cho=lambda s:sorted(re.findall(r'%\d(?!\d)|\\n',s))
dai=[(k,H[k],len(H[k].encode()),GH.get(k[4:],[0,99])[1]) for k in V if len(H[k].encode())>max(GH.get(k[4:],[0,0])[1],len(EN[k[4:]].encode()),24)]
ten=[(k,H[k]) for k in V if 'CHOOSE_NAME' in k and len(H[k].encode())>23]
o=b'006-D5590-16|v'+SO.encode()+b'\n'+b''.join(k.encode()+b'\t'+H[k].encode()+b'\n' for k in V)
assert sum(len(H[k].encode())+1 for k in V)<65535-5087
open('../out/china.ln2','wb').write(o);print('XONG',len(V),'câu',len(o),'byte | dài hơn mọi bản dịch chính hãng:',len(dai),dai,'| tên môn quá 23 byte',ten)
