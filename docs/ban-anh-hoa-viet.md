# Bản Anh, Hoa, Việt (v6.0, thử nghiệm)

Phiên bản 0.1. Ngày lập: 22/12/2026. **Mới chạy trong mô phỏng, chưa cài lên đồng hồ thật.** Nền là firmware 5.60 của bản v5.8, không phải firmware châu Á.

![Chữ do hàm vẽ của đồng hồ vẽ ra trong mô phỏng](thu-anh-hoa-viet.png)

## Dựng và thử
Cần thêm Rust (`rustup target add thumbv7em-none-eabi`), `pip install unicorn`, và [bản dịch tiếng Hoa của Garmin](https://download.garmin.com/software/fenix3_Text_Chinese_360.rgn) đặt trong `goc`. Dựng bản v5.8 trước (`dung_firmware.sh`), rồi chạy trong `tools`:

    python han_font.py            # out/hanzi.bin: bộ chữ Hán, 256 KB
    python dung_menu_hoa.py 03.60 # out/china.ln2: menu tiếng Hoa
    python dung_3_han.py          # out/han/GUPDATE.RGN
    python thu_han.py             # phải ra TỔNG LỖI 0

Cài: `python -I tools/cai_firmware.py --hoa`. Bỏ `--hoa` là về bản nhẹ, chỉ Anh và Việt.

## Cách làm
- Bộ chữ nằm ở vùng 0x89 (0x450000, 256 KB) của bộ nhớ ngoài. Firmware gốc chỉ dùng vùng này để ghi `ERR_RAM.bin` khi gặp lỗi; bản này tắt việc ghi đó (0x10fd0) và thay hàm chép tệp (0x165b34) bằng hàm nạp `hanzi.bin` lúc khởi động. 16 byte đầu ghi sau cùng, nên mất điện giữa chừng thì lần sau nạp lại.
- Font không có ký tự thì hàm đọc chữ rẽ sang `han/han.rs` (0x247f4). Hình 17x17 điểm được gói thành luồng nén hợp lệ rồi đi tiếp đường vẽ cũ. Con trỏ bộ đệm 512 byte nằm ở 0x2002ff48, ngay sau .bss.
- 6.514 hình, hiện được 8.905 chữ. Chữ phồn thể không có hình riêng thì hiện bằng chữ giản thể. Khoảng 270 chữ hiếm nhất của GB2312 để trống.
- Mục ngôn ngữ số 18 (trước là tiếng Nga) thành 中文, tệp `china.ln2`, bảng mã UTF-8.
- Hàm ngắt dòng không còn chèn dấu gạch nối giữa hai chữ Hán.

## Chưa kiểm được trên máy tính
Thời gian nạp bộ chữ ở lần khởi động đầu; tốc độ cuộn tin dài; 8 byte RAM sau .bss có thật sự không ai dùng; các nhãn menu tiếng Hoa có bị cắt không.

**Trạng thái, 23/12/2026:** đã dừng nghiên cứu, chưa cài lên đồng hồ. Phép thử menu tiếng Hoa còn 1 trong 80 câu chưa đạt, chưa tìm nguyên nhân.
