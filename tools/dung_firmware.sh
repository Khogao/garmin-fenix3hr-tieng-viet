#!/bin/sh
# Dựng out/GUPDATE.RGN và thử trên máy tính. Chạy trong tools: sh dung_firmware.sh
set -e
[ -f ../goc/GUPDATE-goc-5.60.RGN ] || python tai_firmware.py
python dung_0_nen.py
python dung_1_net_chu.py
python dung_2_thong_bao.py
python -I check_accept.py ../out/GUPDATE.RGN
