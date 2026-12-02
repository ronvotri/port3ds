# VN.7 / PuebloCTR 0.1.0 — 2026-12-02

Đã ghép bản phát hành chính thức `v0.1.0`, commit `0e61adb3bab735c5ed9d681fd988d513d57b839a`; binary build `c2885ff`, version `0.1.0-VN.7`. Không đổi Title ID `000400000F565600`, root `/3ds/pueblo-vn` hay định dạng save.

Theo [release upstream](https://github.com/lonelyversemaker/PuebloCTR/releases/tag/v0.1.0), tác giả đã chơi đến credits trên New 3DS và bỏ nhãn beta. Bản mới sửa treo khi chuyển vũ khí nhanh bằng D-pad; túi đồ màn dưới hỗ trợ mọi nhân vật; các chế độ/nhân vật giữ bộ D-pad riêng; health cheat áp dụng cho người chơi hiện tại; Verdugo đóng băng xanh trở lại; mũi tên Leon trên minimap không biến mất ở một số phòng. Đây là các thay đổi upstream, chưa phải nghiệm thu gameplay VN.7.

Catalog thêm tên Ada/HUNK/Krauser/Wesker, giữ tên riêng, đổi nhãn health thành “Người chơi: máu vô hạn”. 201 UI entries: 200 translated, 1 needs_review được giữ từ lần đổi tên ngôn ngữ Trung. Font, phụ đề, menu/title và phim VN.5 không đổi. Giữ nhãn menu chính/độ khó 1,5×, centered, point sampling. Save/settings hiện tại được giữ; upstream tự quản lý thêm `dpad.bin` 32 byte `PDP1` cho các chế độ phụ.

Kiểm tra: catalog validate; 30 tests qua; renderer CPU thực tế dựng 16 màn 320×240 qua ASan/UBSan, ảnh settings đã xem không tràn nhãn mới. Build WSL/Docker hoàn tất exit0; CIA/3DSX header và Title ID hợp lệ. So SHA mọi tệp dữ liệu của SD VN.6 với manifest VN.5 đã lưu; chỉ CIA/3DSX cần thay. Đối chiếu ZIP gốc cố định và toàn bộ KIT-MANIFEST bằng SHA256. Patch kiểm CRC và từng nội dung ZIP. Chưa test VN.7 trên máy thật, save/load hoặc playthrough.

Artifact `PuebloCTR-VN7-0.1.0-PATCH-TU-BAN-GOC-VN5.zip`: patch cộng dồn từ VN.5, áp được trên VN.6; kèm HUONG-DAN.txt và LOG-CAP-NHAT.txt. Chép 3ds/cia vào gốc thẻ, cài đè CIA qua FBI; không gỡ game, giữ saves/settings.bin/dpad.bin. Khi dùng CIA chỉ cần cài CIA; Homebrew Launcher thay 3DSX. Nếu dùng ftpd, restart máy trước khi chơi theo upstream. Không cần tạo lại từ ROM hoặc tải full. SHA và bằng chứng trong localization/metadata/vn7-validation.json.
