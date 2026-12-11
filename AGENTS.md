# Quy tắc tiếp quản

- Bản gốc phát hành cố định do người dùng xác nhận: RE4-WINDOWS-1-CLICK-TXT.zip, thực chất VN.5 sharp, SHA trong localization/metadata/fixed-release-base.json. Mọi patch tương lai phải cộng dồn từ VN.5 này, không nâng nền lên VN.6 hoặc bản mới hơn nếu chưa được người dùng yêu cầu. Giữ nguyên bộ Windows gốc; không cần phát hành lại bộ ROM-to-SD mỗi lần. Kiểm patch áp trên bản gốc ra đúng bản đích, giữ save/settings.

- Đọc HANDOVER.md, localization/metadata/upstream-lock.json và git status trước khi sửa. Không force push, không ghi đè thay đổi người dùng.
- Repository phát hành là ronvotri/port3ds, công khai. main = upstream nguyên bản; vn = Việt hóa. Không đẩy ROM, dump, archive game, font game gốc, video/âm thanh game, save, thông tin cá nhân hay credential. Dữ liệu riêng ở ngoài checkout.
- Linux có phân biệt hoa/thường là bắt buộc (src/Tools và src/tools). Không dùng submodule checkout trên Windows để build game. Môi trường hiện có WSL Debian; checkout chuẩn /root/puebloctr/PuebloCTR-VN. Bản Windows dùng quản lý và Git. Không nhầm submodule dirty do xung đột hoa/thường với sửa đổi có chủ đích.
- Giữ baseline tại /root/puebloctr/baseline và work/baseline-artifacts (đã chuyển từ DELIVERY/baseline khi dọn 11/12/2026). Không Việt hóa trực tiếp baseline hoặc ROM.
- Chỉ sửa catalog trong localization/vi; ui_assets.h được tạo tự động. Chạy catalog validate, unittest, generate_ui và build. Không sửa riêng build/tree rồi bỏ mất quy trình: engine overlay nằm trong tools/localization/apply_variant.py.
- Không tự nâng trạng thái translated thành reviewed. Khi nguồn đổi, giữ bản dịch và đánh dấu needs_review. Không tự nhận đã test máy thật.
- Không đổi Title ID 000400000F565600, đường dẫn /3ds/pueblo-vn hay định dạng save nếu chưa có yêu cầu và kế hoạch di chuyển an toàn.
- Không tắt Defender hoặc thêm ngoại lệ để chạy PuebloPrep. Gói đã cảnh báo không được dùng; tự build từ nguồn trong WSL.
- Ghi commit sau từng giai đoạn, cập nhật tài liệu và SHA đi cùng artifact. CI không có ROM; chuẩn bị SD chỉ thực hiện cục bộ.
