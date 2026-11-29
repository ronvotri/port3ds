# Changelog

## Beta6-VN.3-TEST — 2026-11-29 (partial story test)

- Nhập 1.279 câu từ bản Switch được chủ dự án cho phép, khóa nguồn theo ngữ cảnh/MDT và control; không sửa archive gameplay.
- Thêm font Việt màn trên dạng delta OFL, gói chữ tùy chọn kiểm font/hash và fallback. Slot Pháp giữ phụ đề EVD; cấu hình ngôn ngữ thủ công vẫn ưu tiên.
- Dàn lại dòng hội thoại theo chiều rộng font, cân cả dòng cuối, giữ trang/đoạn và lựa chọn; sửa câu có từ khi đứng lẻ do ngắt dòng Switch.
- Credit tại màn hình Settings tiêu đề: Việt hóa bởi Votri Valley. Giữ Title ID/data root/save format.
- 18 tests và native integration toàn bộ 208 bảng/1.279 câu đạt. Chưa đủ nội dung và chưa thử console; xem docs/SWITCH_IMPORT.vi.md.

## Beta6-VN.2-UI — 2026-11-29 (UI TEST)

- Dùng đúng Pillow 13.0.0/numpy 2.5.4 theo requirements-assets.txt của upstream để tạo chữ và nhận diện. Giữ nguyên Title ID, data root và format save. VN.1 là bản dựng thử trước khi khóa dependency renderer.

## Beta6-VN.1-UI-TEST — 2026-11-29 (chưa phải bản Việt hóa đầy đủ)

- Xác minh hai RVZ G4BP08 revision 0, giữ nguyên ROM và baseline.
- Build baseline CIA/3DSX trong Docker chính thức; tự build PuebloPrep CLI Linux; tạo dữ liệu hai đĩa, texture pak/pre và 9 phim.
- Thêm 180 bản dịch nháp UI với ID/hash/status, sync giữ bản dịch và lịch sử, placeholder/NFC tests.
- Thêm vi vào renderer màn hình dưới, overlay engine có kiểm anchor và quy trình tái tạo.
- Tách Title ID 000400000F565600, dữ liệu/save/settings tại /3ds/pueblo-vn; giữ save format upstream.
- Thêm CI và tài liệu tiếp quản; chưa dịch story và chưa thử máy thật.
