# Tiếng Việt cho Garmin Fenix 3 HR

Garmin không làm tiếng Việt cho Fenix 3 HR bản quốc tế. Dự án này thêm phần còn thiếu: menu tiếng Việt, và thông báo điện thoại hiện đủ dấu, có emoji.

<img src="docs/anh-that-thong-bao.png" width="320" alt="Ảnh chụp thông báo tiếng Việt có emoji trên đồng hồ">

*Ảnh chụp đồng hồ thật.*

| Hoạt động | Menu | Số liệu khi tập | Thông báo |
|---|---|---|---|
| ![Danh sách hoạt động](docs/man-hoat-dong.png) | ![Menu](docs/man-cai-dat.png) | ![Màn hình số liệu](docs/man-so-lieu.png) | ![Thông báo](docs/man-thong-bao.png) |

*Bốn hình này là mô phỏng, vẽ bằng đúng font và câu dịch trên đồng hồ. Bố cục và con số là minh họa.*

## Có gì
- **Thông báo đủ dấu**, dù đồng hồ để tiếng Việt hay tiếng Anh. Không còn ô vuông hay dấu hỏi thay chữ.
- **Emoji đen trắng** cho các hình hay gặp ([xem hình](docs/thong-bao-emoji.png)).
- **2.442 câu menu** tiếng Việt, chọn trong menu ngôn ngữ của đồng hồ.
- **134 chữ có dấu ở 5 cỡ chữ** ([xem bảng chữ](docs/bang-chu.png)).

## Chữ nước ngoài trong thông báo
- **Chữ Hán, Nhật, Hàn, Thái, Ả Rập, Do Thái hiện thành khoảng trống.** Phần chữ Latin và số trong cùng tin vẫn hiện bình thường. Font gốc của Garmin trên bản quốc tế vốn không có các chữ này.
- **Chữ Nga và Hy Lạp cũng hiện thành khoảng trống.** Font gốc có hai loại chữ này, bản tiếng Việt thì không. Nếu bạn hay nhận tin bằng tiếng Nga hoặc Hy Lạp, đừng cài.

Kết quả trên lấy từ mô phỏng mã máy của đồng hồ ở cả 5 cỡ chữ, chưa thử bằng thông báo thật.

## Vì sao dùng chỗ của tiếng Hy Lạp
Firmware có số ngôn ngữ cố định, nên tiếng Việt phải thay chỗ một ngôn ngữ có sẵn.
- Tiếng Hy Lạp có bảng chữ riêng, không ngôn ngữ nào khác dùng chung, nên thay nó không làm hỏng bảng chữ của tiếng khác.
- Ô tên trong menu đủ chỗ cho "Tiếng Việt".

## Đọc trước khi cài
- **Chỉ dùng cho Fenix 3 HR bản quốc tế, mã máy 006-B2413-00, đang chạy firmware 5.60.** Không dùng cho Fenix 3 thường, Tactix, Quatix hay bản châu Á. Công cụ tự kiểm và dừng nếu khác.
- **Đây là firmware đã sửa, bạn tự chịu rủi ro.** Tới nay mới cài trên một chiếc đồng hồ. Cài hỏng có thể làm đồng hồ không dùng được nữa, và có thể mất bảo hành.
- Chưa ai thử cài lại firmware gốc sau khi đã cài bản này.

## Cài
Cần máy Windows, Python 3 và hai thư viện: `pip install pillow capstone`.

1. **Tải firmware gốc 5.60** từ máy chủ Garmin: [fenix3HR_560.rgn](http://download.garmin.com/software/fenix3HR_560.rgn) (2 MB). Đặt tệp vào thư mục `goc`. Repo không chứa firmware của Garmin.
2. **Dựng firmware tiếng Việt.** Công cụ kiểm đúng tệp gốc rồi mới dựng; nếu trong `goc` chưa có tệp thì công cụ tự tải từ link trên. Chạy trong Git Bash:
   ```sh
   cd tools
   sh dung_firmware.sh
   cd ..
   ```
3. **Trên đồng hồ, chọn ngôn ngữ English**, rồi cắm vào máy tính. Bỏ bước này thì tên các môn tập có thể bị kẹt ở ngôn ngữ cũ.
4. **Chép vào đồng hồ.** Công cụ sao lưu đồng hồ trước, chép, rồi so lại từng byte:
   ```sh
   python -I tools/cai_firmware.py
   ```
   Các tệp ngôn ngữ khác trên đồng hồ được dời vào bản sao lưu.
5. Ngắt ổ GARMIN trong Windows, rút cáp và chờ đồng hồ cài. Nếu đồng hồ không tự cài, hãy sạc thêm: pin phải từ 3,6 V.
6. Chọn **Tiếng Việt** trong menu ngôn ngữ, ngay phía trên English.

Đồng hồ vẫn báo số 5.60. Đó là chủ ý, để Garmin Express không báo lệch phiên bản.

## Sửa câu dịch
Đổi chữ thì không phải cài lại firmware, nhưng trên máy tính phải dựng firmware một lần trước (bước 1 và 2 ở trên).

1. Sửa cột thứ ba trong [`dich/cau-dich.tsv`](dich/cau-dich.tsv). Cách dùng từ ở [`dich/cach-dich.md`](dich/cach-dich.md).
2. Dựng tệp, với số bản cao hơn số đang có trên đồng hồ:
   ```sh
   cd tools
   python dung_ban_dich.py 03.36
   cd ..
   ```
   Công cụ in các câu vừa đổi và báo câu quá rộng, sai chỗ điền `%1`, hoặc có chữ mà đồng hồ không vẽ được.
3. Cắm đồng hồ và chép: `python -I tools/chep_ban_dich.py`

## Sửa nét chữ hoặc emoji
Nét chữ ở `tools/vn2.py`, emoji ở `tools/emoji.py`. Sửa xong chạy lại `dung_firmware.sh`, rồi `python thu_thong_bao.py 0` đến `4`: phép thử này chạy mã máy của đồng hồ trên máy tính với các tin nhắn khó, mỗi số là một cỡ chữ.

Cách firmware hoạt động và các vị trí đã sửa: [`docs/ky-thuat.md`](docs/ky-thuat.md).

## Trạng thái
Firmware v5.8, bản dịch v03.35, ngày 22/12/2026. Đang chạy ổn trên đồng hồ thật. Chưa soi hết từng màn hình, nên có thể còn vài nhãn hơi chật.

## Giấy phép và bản quyền
Mã và bản dịch tiếng Việt trong repo này theo giấy phép [MIT](LICENSE): bạn được dùng, sửa và chia sẻ lại, kể cả cho mục đích thương mại, miễn là giữ dòng bản quyền.

Giấy phép này không bao gồm phần của Garmin. Dự án cá nhân, không liên quan tới Garmin. Garmin và Fenix là nhãn hiệu của Garmin. Firmware thuộc bản quyền Garmin và không nằm trong repo này; đừng chia sẻ tệp `GUPDATE.RGN` đã dựng.
