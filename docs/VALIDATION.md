# Báo cáo kiểm tra — 2026-11-29

Bản kiểm thử UI, không phải Việt hóa toàn game. Build tag `vn-beta6-ui-test-2`, commit `b642e04abe635f1c8d311256281843e2493c05bd`.

- CI https://github.com/ronvotri/port3ds/actions/runs/46259943241 : build và draft-release đều success, không dùng dữ liệu ROM. Bản draft chưa được công bố.
- CIA: 7,482,304 byte, Title ID 000400000F565600, SHA256 `55677e3d33475221a5cfa3672cea8c91d5fa86c4613a0d863bdfaa08202a53e3`.
- 3DSX: 13,037,024 byte, SHA256 `90985e822cf02b2bf3cf7eb3a4d6dd3f298c416d42aef9bfabb083d4fddc4b91`.
- Baseline build từ upstream beta6; 3DSX SHA256 `66cb4420fe259dcf3a4cde23fc02155beccff60fa7e85da7a2c7ff7815b2047d` khớp release chính thức. CIA baseline qua kiểm CIA/NCCH và Title ID 000400000F504300; không yêu cầu SHA giống release do đóng gói metadata.
- Hai ROM G4BP08 revision 0 đủ disc index 0/1; SHA256 sau xử lý vẫn giống ban đầu. Prep --check: disc0 1.327 file, disc1 1.277 file, 0 problems, folder matches discs.
- SD-VN: 2.634 file sao chép và đối chiếu SHA256, root /3ds/pueblo-vn. textures.pre có 408 file/27.816 key; tự build Prep VN tạo lại cho hash trùng baseline (`b90c9629ba811ff5fca2ae5c60db5d563f47083a975ae67031c2aaec90077c74`).
- 9/9 phim: container, số NAL/frame và giải mã toàn bộ FFmpeg đạt. PCM stereo 32 kHz hợp lệ; chênh thời lượng âm thanh/video lớn nhất 0,2 giây. Chưa kiểm đồng bộ cảm nhận hoặc MVD trên console; phụ đề chưa Việt hóa.
- UI: 180/180 bản ghi đã điền bản nháp, 0 reviewed; source hash/placeholder/NFC đạt. 165 codepoint cần dùng đều có trong ba font JP Regular/SemiBold/Black. Contact sheet đã xem; kiểm khung ngang đã biết không báo tràn.
- Dựng 11 màn bằng mã renderer CPU thực tế ở 320×240 với stub nền tảng; ASan/UBSan không phát hiện lỗi trên các đường chạy này. Đã xem 3 tab tiếng Việt và startup. Đây không phải gameplay/emulation/console QA.
- 8 unit tests đạt: giữ review khi không đổi, giữ history khi nguồn đổi, giữ bản dịch bị xóa/tái xuất hiện, placeholder lặp, MDT bounds, chọn block English và bảo toàn control/alignment.
- Nhánh local update/beta6-rehearsal: merge beta6 đã có sẵn (no-op); sync giữ đủ 180 bản dịch; 0 new/changed/removed; tests đạt. Chưa có beta7 để chứng minh tích hợp bản mới thực tế.
- Kiểm kê game: 781 archive parse được, 352 MDT, 4.462 vị trí/2.668 mục riêng; 46 mục bỏ qua/chưa đọc. Chưa giải mã Unicode và chưa dịch. Chỉ block MDT đã roundtrip byte-identical; chưa có roundtrip đóng gói toàn archive đã nghiệm thu.

## Những mục chưa thể đánh dấu đạt

Cài/khởi động CIA và 3DSX trên New 3DS, save/load thực, cập nhật CIA giữ save, cài song song, font Việt trong gameplay, chuyển Disc 2, điểm sau Verdugo, game cuối và chế độ phụ. Thực hiện docs/HARDWARE_QA.vi.md; báo lỗi kèm phiên bản, SHA và log. Không gán kết quả baseline/UI cho toàn game.

VN.2 khóa Pillow 13.0.0 và numpy 2.5.4 theo requirements-assets.txt upstream. Đã tái tạo và xem 11 màn native bằng bộ dependency này, ASan/UBSan đạt. Patch mã nguồn đã thử áp lên beta6 sạch; cây Git sau áp khớp chính xác tree `f2b26acad17f47ecca2d0123455b581be12a774d` của commit VN.2. VN.1 là bản thử trước khi khóa dependency renderer.
