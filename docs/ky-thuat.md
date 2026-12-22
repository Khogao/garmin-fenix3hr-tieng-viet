# Ghi chú kỹ thuật

Phiên bản 1.0. Ngày lập: 22/12/2026. Địa chỉ dưới đây là của riêng firmware 5.60 cho máy 006-B2413-00. Vị trí trong tệp = địa chỉ trong mã máy trừ 0x1000, sau khi bỏ 0x3c byte đầu của tệp RGN.

## Tệp cài
- Tệp Garmin phát hành là RGN lồng trong RGN. `tai_firmware.py` bỏ lớp vỏ ngoài 0x3c byte; còn vỏ thì đồng hồ đọc sai mã máy và **xóa tệp mà không báo**. `tools/check_accept.py` làm lại đúng phép kiểm đó.
- Tổng mọi byte phải chia hết cho 256; sửa ở byte cuối.
- Giữ số 5.60, để Garmin Express và điện thoại không thấy khác, và để biết khi Garmin ra bản mới. Nếu có bản mới thì đừng bấm cài: mọi địa chỉ phải tìm lại.

## Ngôn ngữ
Tiếng Việt dùng mục ngôn ngữ số 15. Mục này được chọn vì có bảng chữ riêng, không ngôn ngữ nào khác dùng chung, và ô tên đủ chỗ cho "Tiếng Việt" (14 byte).

| Thứ | Vị trí trong tệp |
|---|---|
| Bảng chữ 128 ô (byte 0x80 đến 0xFF thành chữ) | 0x17ab14 |
| Tên trong menu | 0x18ed3c |
| Bộ chữ và số bảng chữ | 0x1d033c |
| Con trỏ tới đường dẫn tệp | 0x191630 |
| Đường dẫn `0:\Garmin\Text\vietnam.ln2` | 0x192c0e |

Dòng đầu của `vietnam.ln2` là `006-D5590-17|v03.35`. Đồng hồ chỉ đọc lại tệp khi số bản đổi.

## Font và thông báo
- Thông báo không đọc tệp ngôn ngữ mà vẽ thẳng từ 5 font trong firmware. Máy này không có vùng font phụ như bản châu Á, nên chữ Việt phải nằm trong 5 font đó. Chỗ trống lấy từ các chữ không phải Latin và 54 chữ cái Đông Âu.
- `dung_0_nen.py` đưa chữ Việt vào font và mở mục ngôn ngữ, `dung_1_net_chu.py` vẽ lại nét chữ (`vn2.py`), `dung_2_thong_bao.py` sửa hàm đọc chữ ở 0x236ac và bộ giải mã UTF-8 ở 0x6d8d0, rồi thêm emoji (`emoji.py`).
- `ghep_dau.py` là đoạn mã 64 byte ghép dấu tách rời, đặt vào nhánh Shift-JIS không dùng.
- `goc/gioi-han.json`: với mỗi câu, độ rộng (pixel) và độ dài (byte) lớn nhất mà các bản dịch chính hãng từng dùng.

## Tên môn tập
Đồng hồ lưu tên môn trong `GARMIN\SPORTS` và chỉ đổi tên lúc đổi ngôn ngữ, khi tên đang lưu trùng khít tên mặc định của ngôn ngữ trước đó. Vì vậy phải chọn English trước khi chép bản có đổi tên môn.
