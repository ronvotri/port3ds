# VN.6 / PuebloCTR beta7.1 — 2026-12-01

Nâng từ upstream beta6 lên tag `v0.1.0-beta7.1`, commit `4e41ac9743ec3b3590376523a12cc57c85f0e67b`. Binary VN.6 được build từ `e29d562`; các commit sau chỉ bổ sung kiểm tra host UI và tài liệu.

Theo changelog upstream, beta7/beta7.1 sửa đồng bộ giọng thoại sau load, cải thiện phòng dung nham và chiến đấu, sửa glow xuyên tường, điều khiển D-pad ở màn lưu và độ mượt sau sleep. Bổ sung túi đồ Ashley trên màn dưới, gắn/tháo phụ kiện, hình vũ khí ở ô D-pad, health cheat riêng Leon/Ashley, trang phân loại cheat, độ nhạy gyro ngang/dọc và màn báo lỗi tệp.

VN overlay đã thích nghi mảng 19 giá trị của settings; giữ ngôn ngữ Việt ở chỉ số 8 và toàn bộ giá trị mặc định mới khác. Dịch 17 mục mới. Một tên ngôn ngữ Trung đổi nguồn được giữ `needs_review`; không tự nâng `reviewed`. Data font, menu/title, video, text pack VN.5 và mọi file game giữ nguyên. Title ID `000400000F565600`, root `/3ds/pueblo-vn`; không đổi định dạng save. Upstream settings vẫn 32 byte phiên bản 2 và dùng spare bits cho giá trị mới.

Kiểm tra: catalog validate, 30 unittest; build Docker trong WSL case-sensitive hoàn tất exit 0; kiểm cấu trúc CIA/3DSX và Title ID. Renderer CPU thực tế dựng 16 màn 320×240 qua ASan/UBSan, gồm ba trang cheat, điều khiển gyro và hai màn lỗi tệp; kiểm ảnh offline đạt. Chưa chạy thử VN.6 trên máy thật hay hoàn thành playthrough.

Hai ZIP riêng tại DELIVERY: `PuebloCTR-VN6-BETA7.1-FULL.zip` và `PuebloCTR-VN6-BETA7.1-PATCH-TU-VN5.zip`. Mỗi gói có `HUONG-DAN.txt` và `LOG-CAP-NHAT.txt`; full chứa dữ liệu game nên chỉ lưu riêng. Patch dành đúng VN.5 sharp, thay CIA/3DSX; kiểm SHA toàn cây để chứng minh VN.5 + patch = VN.6 full. Bản cũ hơn dùng full. Không chứa save/settings/config cá nhân. Không đăng dữ liệu game lên GitHub.

Nguồn: https://github.com/lonelyversemaker/PuebloCTR/commit/4e41ac9743ec3b3590376523a12cc57c85f0e67b và https://github.com/lonelyversemaker/PuebloCTR/commit/14f93629850c0b41ac320c82dc23d583166b7a00 . Hash binary trong `localization/metadata/vn6-validation.json`; hash ZIP trong private `work/vn6/packages.json` và file `.zip.sha256.txt` cạnh ZIP.
