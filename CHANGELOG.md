# Changelog

## Beta6-VN.2-UI — 2026-11-29 (UI TEST)

- Dùng đúng Pillow 13.0.0/numpy 2.5.4 theo requirements-assets.txt của upstream để tạo chữ và nhận diện. Giữ nguyên Title ID, data root và format save. VN.1 là bản dựng thử trước khi khóa dependency renderer.

## Beta6-VN.1-UI-TEST — 2026-11-29 (chưa phải bản Việt hóa đầy đủ)

- Xác minh hai RVZ G4BP08 revision 0, giữ nguyên ROM và baseline.
- Build baseline CIA/3DSX trong Docker chính thức; tự build PuebloPrep CLI Linux; tạo dữ liệu hai đĩa, texture pak/pre và 9 phim.
- Thêm 180 bản dịch nháp UI với ID/hash/status, sync giữ bản dịch và lịch sử, placeholder/NFC tests.
- Thêm vi vào renderer màn hình dưới, overlay engine có kiểm anchor và quy trình tái tạo.
- Tách Title ID 000400000F565600, dữ liệu/save/settings tại /3ds/pueblo-vn; giữ save format upstream.
- Thêm CI và tài liệu tiếp quản; chưa dịch story và chưa thử máy thật.
