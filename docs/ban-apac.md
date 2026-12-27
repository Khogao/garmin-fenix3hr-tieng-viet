# Bản APAC Anh–Việt (thử nghiệm)

Phiên bản 0.1. Ngày lập: 22/12/2026. **Mới chạy trong mô phỏng, chưa cài lên đồng hồ thật.** Nền là firmware fenix 3 HR Trung Quốc 5.40 (mã máy 2473), chữ và câu Việt lấy từ bản v5.8.

Bản này làm để nghiên cứu. Nó không hơn bản v5.8 về tiếng Việt: firmware cũ hơn (5.40 so với 5.60) và ít emoji hơn.

![Chữ do hàm vẽ của firmware APAC vẽ ra trong mô phỏng](thu-apac.png)

## Dựng và thử
Tải [fenix3HR_K26_CHN_regionfileonly__540.rgn](https://download.garmin.com/software/fenix3HR_K26_CHN_regionfileonly__540.rgn) vào `goc`, dựng bản v5.8 trước, rồi chạy trong `tools`:

    python dung_apac.py    # out/apac/GUPDATE.RGN và vietnam.ln2
    python thu_apac.py     # chữ và menu, phải ra TỔNG LỖI 0
    python thu_o_tep.py    # ổ tệp, phải ra TỔNG LỖI 0 (vài phút)

Cài: `python -I tools/cai_firmware.py --apac`. Quay về v5.8: chạy lại không có `--apac`. **Đường quay về này chưa kiểm được, kể cả trong máy giả lập; cài bản APAC có thể không quay lại được.**

## Những gì đã đổi so với firmware APAC gốc
- **Font.** Bản gốc lấy chữ từ tệp font châu Á rời (vùng 0xA1, 11 MB). Ở đây 5 font Anh–Việt nằm thẳng trong firmware, thay 5 font chữ Anh cũ và lấp 38 KB trống; 4 font số dùng bản quốc tế. Phép kiểm "thiếu font rời" (0x97d14) luôn trả lời là đủ.
- **Ngôn ngữ.** Chỉ còn English và Tiếng Việt (chỗ cũ của Bahasa). Ngăn chứa câu chữ (0x56) nằm ở 0x450000, 256 KB, đúng chỗ của ERR_RAM. Không dùng tới 0x490000, nơi bản quốc tế cất câu chữ của nó: có rác ở đó thì bản quốc tế treo lúc khởi động.
- **Ổ tệp.** Giữ đúng vị trí và cỡ của máy quốc tế (0x4c7000, 6.969 sector thay vì 3.840), nên không mất dữ liệu. Bảng sector trong RAM dài thêm, chuyển sang 0x2002f300; vùng cấp phát động bớt 928 byte.
- **Khóa hàm xóa ổ** ở 0x38860: hàm gốc xóa cả ổ khi số phiên bản cũ lưu trong máy nhỏ hơn 1.00.
- **Mã máy** đổi thành 2413, cả ở chỗ kiểm tệp cập nhật, để sau này cài lại được bản quốc tế.

## Chưa kiểm được trên máy tính
- Hai máy có cùng phần cứng hay không. Hai firmware dùng cùng một tập thanh ghi điều khiển, nhưng đó chưa phải bằng chứng đủ.
- Cảm biến nhịp tim, GPS, Bluetooth, WiFi: phần mềm riêng của các chip này trên máy quốc tế có hợp với firmware 5.40 không.
- Cài đặt đã lưu bởi bản 5.60 có được bản 5.40 đọc đúng không.

**Trạng thái, 23/12/2026:** đã dừng nghiên cứu, chưa cài lên đồng hồ. Đường quay về từ bản này sang bản quốc tế chưa kiểm được trong máy giả lập.
