# Bài học khi làm tiếng Việt cho Fenix 3 HR và Forerunner 920XT

Phiên bản 1.0. Ngày lập: 23/12/2026.

Fenix 3 HR: đã cài và chạy ổn trên đồng hồ thật. Forerunner 920XT: mới dựng và thử trong máy giả lập (chương trình đóng vai đồng hồ trên máy tính), chưa cài. Mọi điều nói về 920XT ở đây vì vậy chưa được đồng hồ thật xác nhận.

## 1. Mười điều cần nhớ nhất
1. **Bỏ lớp vỏ ngoài 0x3c byte** của tệp Garmin phát hành. Còn vỏ thì đồng hồ đọc sai số máy và xóa tệp mà không báo.
2. **Tổng mọi byte phải chia hết cho 256**, chỉnh ở byte cuối. Giữ nguyên số phiên bản gốc để Garmin Express không báo lệch.
3. **Việc đầu tiên trên máy mới là tìm hiểu cách đồng hồ chứa chữ.** Đường làm phụ thuộc hẳn vào điều này (mục 2).
4. **Menu và thông báo là hai đường riêng.** Menu đẹp không có nghĩa thông báo đọc được. Với người đeo hằng ngày, thông báo quan trọng hơn.
5. **Địa chỉ không dùng chung giữa các máy.** 920XT cùng đời, cùng thư viện với Fenix mà mọi địa chỉ đều khác. Cách nghĩ thì dùng lại được.
6. **Dùng chỗ của tiếng Hy Lạp (ngôn ngữ số 15).** Đặt tệp riêng `vietnam.ln2` để không dính tên ngôn ngữ khác.
7. **Chọn English trên đồng hồ trước khi chép** bản có đổi tên môn tập. Bỏ bước này thì tên cũ kẹt lại.
8. **Tăng số bản ở dòng đầu tệp `.ln2`** mỗi lần sửa câu, nếu không đồng hồ không đọc lại.
9. **Chạy chính mã máy của đồng hồ trong máy giả lập** rồi mới nạp. Bản viết lại bằng Python chỉ chứng minh rằng mình hiểu, không chứng minh đồng hồ chạy đúng.
10. **Sao lưu, chép, đọc lại so từng byte.** Dừng ngay nếu số máy hoặc số firmware khác bản đã kiểm.

## 2. Hai máy khác nhau ở đâu

| | Fenix 3 HR (5.60) | Forerunner 920XT (9.90) |
|---|---|---|
| Mã máy | 006-B2413-00 | 006-B1765-00 |
| Chữ bên trong | UTF-8, một font chứa nhiều loại chữ | 8 bit, mỗi lúc một bảng tối đa 255 chữ |
| Hình chữ | Có nén, 4 mức xám, 5 cỡ | Không nén, 1 bit mỗi điểm, 4 cỡ, lưu xoay 180 độ |
| Chỗ trống trong firmware | Rất ít, phải lấy chỗ của chữ khác | Khoảng 132 KB liền nhau |
| Thông báo | Giữ UTF-8, giải mã lúc vẽ | Đổi sang bảng 8 bit ngay khi nhận |
| Cách làm | Thay hình trong font cũ, sửa hàm đọc chữ và bộ giải mã UTF-8 | Thêm 4 font và một bảng 255 chữ mới, sửa 9 chỗ trong mã gốc |
| Emoji | 54 hình | 8 hình, vì bảng chỉ có 255 ô |
| Cái mất | Chữ Nga, Hy Lạp, 54 chữ cái Đông Âu | Tiếng Nga và tiếng Hy Lạp |

Bài học từ bảng này:
- **Đo chỗ trống trước khi chọn cách.** Trên 920XT, thêm font mới gọn và ít rủi ro hơn hẳn việc chen vào font cũ.
- **Thử cách đơn giản trước.** Ở 920XT tôi định làm font Unicode mới. Đọc kỹ hàm vẽ mới thấy font 8 bit có sẵn vẽ thẳng được 255 ô, bớt được cả một lớp chuyển đổi.
- **Không đổi bảng chữ hệ thống sang UTF-8 trên 920XT.** Hàm xuống dòng của máy cắt theo từng byte, sẽ chặt đôi chữ có dấu.
- **Giữ số ô của ç, ñ, ê và các hình mũi tên, phím** (0x0F, 0x10, 0x1C–0x1F, 0x80) trên 920XT: câu gốc và mã máy gọi thẳng theo số.
- **English và Tiếng Việt phải dùng chung một font có dấu**, để thông báo vẫn đủ dấu khi đồng hồ để English.

## 3. Thông báo: các lỗi phải thử trước
- Dấu tách rời (chữ và dấu là hai ký tự, gọi là NFD): phải ghép lại, nhận mọi thứ tự dấu.
- Emoji nhiều phần: bỏ màu da, ký tự nối và ký tự ẩn.
- Tin bị cắt giữa một chữ: không được đọc hay ghi quá bộ đệm.
- Ký tự lạ: hiện khoảng trống hoặc một hình duy nhất, không để ra chuỗi ô vuông.
- Dấu ngoặc cong, gạch dài, ₫, €: phải có hình hoặc có chữ thay.
- Hình emoji thu nhỏ có thể sai nghĩa. Hình 🙏 ở cỡ 16 điểm từng trông như mũi tên, phải vẽ lại khe giữa hai tay.

## 4. Dịch menu
Quy tắc đầy đủ ở [`dich/cach-dich.md`](../dich/cach-dich.md). Điều rút ra:
- **Làm bản ngắn cho người dùng xem sớm.** Phần lớn các lần sửa trong ngày là do cách dịch, không phải do kỹ thuật.
- Dịch được thì dịch sát nghĩa; quá rộng thì để nguyên tiếng Anh. Không trộn hai thứ tiếng trong một nhãn, không dùng chữ tắt khó đoán.
- Tháng viết T01–T12 để không lẫn với thứ T2–T7.
- **Lấy các bản dịch chính thức làm thước:** câu không nên rộng hơn hoặc dài hơn câu dài nhất Garmin từng dùng ở cùng khóa.
- Bảng câu dùng lại được: 1.571 trong 2.289 khóa của 920XT trùng tên với Fenix; 401 câu tiếng Anh phải dịch mới. Cùng khóa vẫn phải so câu tiếng Anh, vì có 267 khóa mang câu khác nhau.
- Cách ghép khóa với câu tiếng Anh khác nhau: Fenix lưu 4 byte đầu SHA-1 của khóa, 920XT lưu nguyên tên khóa.

## 5. Cách làm nhanh và chắc
1. Tải firmware và các tệp ngôn ngữ chính thức từ máy chủ Garmin, ghi SHA-256.
2. Kiểm số máy, vỏ tệp, tổng byte, vùng trống.
3. Tìm hàm giải mã UTF-8, hàm tìm hình chữ, hàm đo rộng, hàm vẽ, hàm nạp tệp ngôn ngữ. Đi từ hằng số và chuỗi (đường dẫn `.ln2`, số bảng chữ) sẽ nhanh.
4. Vẽ font gốc ra ảnh để chắc là đọc đúng, rồi mới vẽ chữ Việt từ chính nét chữ của Garmin.
5. Đặt mã mới vào vùng trống, mỗi chỗ nối chỉ sửa một lệnh; công cụ dựng phải dừng nếu byte cũ khác dự kiến hoặc có byte đổi ngoài danh sách.
6. Thử trong máy giả lập (mục 6), rồi mới xin phép nạp.

Ghidra (phần mềm dịch mã máy ra dạng dễ đọc) không bắt buộc: bản Fenix đang chạy làm xong không cần nó. Nó giúp đọc nhanh hơn khi sang máy mới. Rust hợp cho đoạn mã nhỏ có vòng lặp và kiểm giới hạn; viết lại cả firmware thì không có lợi.

## 6. Bộ thử tối thiểu trước khi nạp
- Mã nhận tệp của đồng hồ chấp nhận tệp đã dựng.
- Nạp tệp ngôn ngữ bằng hàm thật, đọc lại đủ mọi câu.
- 134 chữ có dấu ở cả hai kiểu NFC và NFD, mọi cỡ chữ.
- Vài trăm tin ngẫu nhiên và dữ liệu hỏng, có vùng canh sau bộ đệm.
- Xuống dòng ở nhiều độ rộng, không mất chữ.
- Vẽ bằng hàm vẽ thật ra ảnh rồi **nhìn bằng mắt**; chữ không dấu phải giống bản gốc từng điểm.
- Công cụ cài: thử trên thư mục giả, gồm cả trường hợp sai mã máy và sai firmware.

Máy giả lập không thay được đồng hồ thật ở bố cục màn hình, việc cài và thông báo thật.

## 7. Bẫy đã gặp
- **Unicorn (thư viện giả lập) chạy sai lệnh gọi hàm nằm trong khối có điều kiện.** Thêm lệnh `nop` để tách ra.
- **Bộ nhớ đệm của công cụ dò hàm** cho kết quả của firmware trước. Đổi tệp thì xóa bộ nhớ đệm.
- **Phép thử báo lỗi chưa chắc firmware lỗi.** Ở 920XT, lỗi "dòng quá rộng" là do phép thử chỉ cho 20 dòng; lỗi một câu là do câu đó nằm ngoài phần máy đọc từ tệp.
- **Phép thử sạch lỗi chưa chắc đúng.** Có lần ảnh vẽ ra gần như trắng mà vẫn báo 0 lỗi, vì cả hai bản cùng vẽ ra ngoài khung. Luôn mở ảnh ra xem.
- Không đặt tên tệp Python trùng thư viện (`dis.py`).
- Đừng sửa cùng lúc nét chữ, bảng chữ và câu dịch: đổi bảng chữ thì phải dựng lại cả tệp ngôn ngữ.

## 8. Đường đã thử và dừng
- **Bản Fenix Anh–Hoa–Việt và bản dựng từ firmware APAC:** dựng được, chưa cài, đã dừng. Bản APAC từng có lỗi nặng: ghi chữ đè lên vùng mà bản quốc tế dùng, nên quay về có thể hỏng lúc khởi động. Đã sửa, nhưng đường quay về chưa kiểm lại được.
- **Bớt ngôn ngữ hay thêm vùng nhớ cho ngôn ngữ không làm đồng hồ nhẹ hơn.**
- Trước khi đổi sang firmware vùng khác, phải so bản đồ bộ nhớ của hai bên và thử cả chiều về.

## 9. Riêng tư và bản quyền
- Bản sao đồng hồ có buổi tập, vị trí GPS và số máy: chỉ để trong `_luu-tru/`, không commit. `WIFI/OUT.BIN` không bao giờ đưa lên mạng.
- Dữ liệu đó đã lỡ vào lịch sử commit thì repo phải để riêng tư; muốn công khai thì mở repo mới.
- Repo public không chứa firmware Garmin, chỉ có công cụ tải bản gốc rồi dựng.

## 10. Việc còn lại cho 920XT
Khi có đồng hồ: đọc mã máy trước, sao lưu, cài, xem menu và một thông báo thật, rồi cập nhật tài liệu này.
