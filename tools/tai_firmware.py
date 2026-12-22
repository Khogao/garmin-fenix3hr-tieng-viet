"""Tải firmware gốc 5.60 của fenix 3 HR từ máy chủ Garmin, kiểm đúng tệp, bỏ lớp vỏ ngoài.
Ra goc/GUPDATE-goc-5.60.RGN. Đã tải sẵn thì đặt fenix3HR_560.rgn vào goc rồi chạy, công cụ không tải lại."""
import hashlib,os,sys,urllib.request
sys.stdout.reconfigure(encoding='utf-8')
G=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'goc');T=os.path.join(G,'fenix3HR_560.rgn')
URL='http://download.garmin.com/software/fenix3HR_560.rgn';SHA='968a8e29b808627ecef8b7d04c0a23dd4bc0e19f0a3730e35532b886b20ab38e'
b=open(T,'rb').read() if os.path.exists(T) else urllib.request.urlopen(URL,timeout=60).read()
if hashlib.sha256(b).hexdigest()!=SHA:sys.exit('DỪNG: không đúng tệp firmware 5.60 mà công cụ này hỗ trợ')
open(os.path.join(G,'GUPDATE-goc-5.60.RGN'),'wb').write(b[0x3c:]);print('XONG: goc/GUPDATE-goc-5.60.RGN',len(b)-0x3c,'byte')
