# VN.8 / PuebloCTR 0.2.1 — 2026-12-11

Ghép tag chính thức v0.2.1, gồm cập nhật 0.2.0. Build source 41af42f. Không dùng nhãn beta cho bản hiện hành; dòng phiên bản/trạng thái được bỏ bằng overlay dùng chung ở mọi màn CPU UI. Mã build vẫn giữ trong log/metadata chẩn đoán. SMDH bỏ chữ “Vietnamese test”.

Theo upstream: sửa hình nền tài liệu bị lặp; Brightness hoạt động; sửa gyro trôi; tối ưu vùng RAM New 3DS, trộn âm thanh lõi phụ, hiệu ứng/ánh sáng/animation và thoát HOME. Không xem các số FPS tác giả đo là kết quả kiểm bản Việt hóa.

Giữ 201 UI entries (200 translated, 1 needs_review), 3.229 bản ghi MDT, font, menu 1,5× canh giữa/sắc nét và phim “6 năm sau…”. Không tự nâng trạng thái review. Giữ Title ID 000400000F565600, /3ds/pueblo-vn và save/settings/dpad.bin.

30 tests qua, build case-sensitive WSL/Docker exit0, 16 màn CPU UI thực tế 320×240 qua ASan/UBSan; ảnh settings ba tab đã xem và không còn dòng phiên bản. Kiểm Title ID và SHA của CIA/3DSX. Không có kiểm gameplay giả lập, save/load hay máy thật cho VN.8.

Patch cộng dồn bắt buộc từ bộ gốc cố định VN.5 sharp, áp được cả VN.6/VN.7. Đối chiếu SHA ZIP gốc và từng mục KIT-MANIFEST. Kiểm toàn bộ 2.635 tệp dữ liệu không phải binary với manifest VN.5; vn_text.bin mới phải giống bản gốc. Áp hai tệp patch vào danh sách hash VN.5 phải ra đúng payload full. Chỉ thay CIA/3DSX; không kèm save/cấu hình.

Gói riêng tại DELIVERY: PuebloCTR-VN8-0.2.1-FULL.zip và PuebloCTR-VN8-0.2.1-PATCH-TU-BAN-GOC-VN5.zip. Giữ bộ Windows gốc; không tạo lại ROM-to-SD. Hướng dẫn và log TXT đi trong gói. Không đẩy full/data lên GitHub. Xem localization/metadata/vn8-validation.json và private work/vn8/packages.json.

Nguồn: https://github.com/lonelyversemaker/PuebloCTR/releases/tag/v0.2.1 và https://github.com/lonelyversemaker/PuebloCTR/releases/tag/v0.2.0.
