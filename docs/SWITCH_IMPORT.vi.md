# Chuyển bản dịch Switch sang GameCube/3DS — lịch sử VN.3

Bản hiện tại VN.4 đã bổ sung toàn bộ bảng văn bản hợp lệ và ảnh menu/hướng dẫn theo kiểm kê. Đọc [VN4.vi.md](VN4.vi.md); những giới hạn số lượng dưới đây mô tả giai đoạn VN.3.

Nguồn do chủ dự án cung cấp cục bộ, xác nhận là bản dịch cũ của mình cùng team và cho phép dùng lại. Ghi công theo yêu cầu: **Việt hóa bởi Votri Valley**. Dòng này hiện ở chân màn hình Settings tại tiêu đề; không sửa ảnh nền game gốc. Không đưa thư mục Switch, archive, DDS, FNT gốc hoặc ROM lên GitHub.

## Phạm vi hiện có

Catalog `localization/vi/game.json`: 1.279 bản ghi riêng, 208 bảng MDT theo ngữ cảnh; 0 reviewed. Trong đó 541 câu EVD, 329 câu core/phim (`etc`, gồm 10 câu phim mở đầu), 126 st1, 114 st2, 122 st3, 47 st4. Đây không phải mẫu số toàn game. Hai đĩa có 1.624 lần ghép vào nguồn; những bản ghi dùng chung chỉ cần sửa một lần.

Không chuyển mù theo số thứ tự: Switch dùng MDT little-endian với offset 64-bit, GameCube dùng big-endian/32-bit; nhiều bảng khác số câu. Dùng nội dung block Đức nguyên bản làm tham chiếu cho bảng đa ngôn ngữ, rồi kiểm chính xác mã điều khiển của đích Pháp. 876 vị trí không nhận diện là tiếng Việt, 7 lệch control, 141 không khớp tham chiếu và 2.014 thuộc bảng một ngôn ngữ lệch số câu được bỏ qua. Một số bảng rỗng/malformed cũng được báo riêng. Các số là vị trí kiểm tra, có lặp giữa đĩa, không cộng thành tỷ lệ dịch toàn game.

Các bảng `ss/Fra` trong nguồn Switch cũ phần lớn còn tiếng Anh và khác số câu; menu, vật phẩm, tài liệu và chế độ phụ chưa được chuyển đầy đủ. Phần chưa có bản dịch giữ nội dung của slot Pháp. Một số chữ menu nằm trong texture và cần xử lý riêng.

## Cơ chế runtime

`vn_text.bin` là gói tùy chọn PVNTXT01, không chứa archive gameplay. Mỗi bảng được khóa bằng FNV64 của **đường dẫn resource chuẩn hóa + NUL + MDT gốc đã bỏ padding cuối 00/CD**, kèm số câu gốc. Cùng MDT ở ngữ cảnh khác không bị ghép nhầm. Payload có checksum; gói khóa theo đúng fingerprint font.

Khi chuyển endian MDT, runtime chỉ đóng dấu word `x0` không dùng của block Pháp sau khi nguồn khớp. `getAddr` trả chuỗi Việt từ gói cho ID đã xác minh; các ID khác đi theo đường gốc. Count, offsets, thứ tự archive và control chức năng được giữ nguyên. Gói sai/font sai thì không cấp chuỗi Việt. Đường nạp được kiểm bằng native C++ và ASan/UBSan; chưa chứng minh runtime trên New 3DS.

Slot Pháp được chọn nội bộ khi có gói, vì block English của nhiều event GameCube chỉ là nhãn placeholder, không có phụ đề thật. Giữ nguyên override `RE4_GAME_LANGUAGE` trong `pueblo.cfg`: xóa/đổi override cũ sang `fra` nếu cần thử Việt. Chọn ngôn ngữ UI màn dưới không đổi slot story. Nếu bỏ gói, ứng dụng dùng cách chọn ngôn ngữ upstream; không tự phục hồi font đã chép, hãy dùng dữ liệu baseline riêng để đối chiếu.

## Font và dữ liệu SD

Font màn trên: 361 glyph, atlas 1024×384 CI4, 197.504 byte, nhỏ hơn buffer common-font gốc 230.688 byte. Giữ chỉ số biểu tượng; chữ Latin/Việt được dựng nhất quán từ Noto Serif JP SemiBold có OFL 1.1. Bốn ký tự thiếu trong font Noto được giữ từ ROM cục bộ. Không thu hẹp toàn bộ font. Hội thoại được nối lại từ các dòng mềm của Switch rồi chia dòng cân đối theo advance; tính cả dòng cuối để tránh một từ đứng lẻ. Giữ ranh giới trang, đoạn trống và hàng lựa chọn có cursor. Có kiểm giới hạn queue; cần xem vị trí, cỡ chữ, ngắt trang và dấu trên máy thật.

Public chỉ có `localization/fonts/common-p-vn.patch.json`, một delta có hash nguồn/đích; cần font gốc đúng từ đĩa của người dùng để áp dụng. Installer chỉ thay font và **4 byte độ dài** entry font trong FST từng đĩa; tên/offset/FST còn lại và archive gameplay giữ nguyên. Sau đó phải tạo lại textures.pak/pre bằng Prep VN từ nguồn. Phim H.264 gốc không bị ghi chữ lên video; phụ đề dùng MDT/MVD của engine.

## Tái tạo cục bộ

Đọc BUILD.md để có baseline từ hai đĩa **Europe G4BP08 revision 0** và Prep VN tự build. Không dùng đường dẫn dữ liệu riêng bên trong checkout công khai.

```bash
# Chỉ import khi có nguồn Switch được phép dùng; không cần bước này để build catalog hiện có.
python3 tools/localization/import_switch.py --switch /PRIVATE/Switch/romfs \
  --data /PRIVATE/SD-BASELINE/3ds/pueblo/data --prep /PATH/BASELINE-PREP \
  --catalog /PRIVATE/imported-game.json --report /PRIVATE/import-report.json

# Đích phải mới; từ chối ghi đè save/dữ liệu có sẵn.
python3 tools/localization/install_game_data.py /PRIVATE/SD-BASELINE /PRIVATE/SD-VN3 \
  --catalog localization/vi/game.json --font-patch localization/fonts/common-p-vn.patch.json
/PATH/VN-PREP --out /PRIVATE/SD-VN3 --textures
```

Nếu tái tạo delta font thay vì dùng delta đã có, chạy `game_font.py BASELINE/common_p.fnt /PRIVATE/common_p-vn.fnt --noto build/fonts/NotoSerifJP-SemiBold.otf --qa /PRIVATE/font-qa` bằng venv assets. Script kiểm hash font Noto cố định. Không đưa FNT/atlas trích từ game vào repository. Import lại giữ bản reviewed khi nguồn không đổi; nguồn đổi thành needs_review, mục mất thành obsolete. Đối chiếu cả ngữ cảnh/ID trước khi chấp nhận update; hash không tự đoán ID đã di chuyển.

## Bằng chứng và giới hạn

- Docker chính thức build được CIA/3DSX VN.3; kiểm CIA/NCCH đúng Title ID 000400000F565600.
- 18 unit/integration tests qua; có kiểm delta font, FST chỉ đổi độ dài và native reader bị hỏng gói/font.
- Native C++ chạy với **toàn bộ 208 bảng nguồn thật/1.279 câu**: hash/ngữ cảnh đúng, exact words sau wrap, chỉ word dấu đổi, tiếng Anh không trả nhầm chuỗi Việt; ASan/UBSan qua.
- 11 màn UI từ renderer CPU thật ở 320×240 đã dựng; thấy credit đúng yêu cầu. Có mẫu font 400×240 offline; đây không phải ảnh chụp gameplay.
- Chưa kiểm console, phụ đề đồng bộ cảm nhận, lưu/tải, chuyển đĩa, Verdugo, game cuối hoặc chế độ phụ. Không gọi VN.3 là full/100%.
