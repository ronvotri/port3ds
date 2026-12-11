# VN.8 validation — 2026-12-11

See [VN8.vi.md](VN8.vi.md) and localization/metadata/vn8-validation.json. Build 41af42f merges upstream v0.2.1. 30 tests and 16 actual CPU UI screens passed; version/status removed from player UI, internal build diagnostics retained. Fixed VN.5 base remains unchanged. No VN.8 gameplay/hardware validation.

# VN.5 — menu rõ và phim Việt, 2026-11-30

Latest VN.7 validation (2026-12-02): see [VN7.vi.md](VN7.vi.md) and `localization/metadata/vn7-validation.json`. Port 0.1.0, binary source c2885ff, local WSL/Docker build exit0, 30 tests and 16 CPU UI screens at 320x240 passed ASan/UBSan. Fixed VN.5 base ZIP and all kit manifest hashes verified; 2,635 non-binary data files in retained VN.6 SD match VN.5 manifest. Patch only replaces CIA/3DSX and works cumulatively on VN.5 or VN.6. CIA Title ID unchanged. No VN.7 hardware/gameplay verification. Patch ZIP SHA256 778cf6720338f3f442df113e1e78330746a0cdb6a6fa7eb89ffe4c3ed6c64fa3.

- CI [46293004067](https://github.com/ronvotri/port3ds/actions/runs/46293004067) success; tag `vn-beta6-menu-movie-fix-5-sharp`, source `1fbfee9bc99d72e298cab54ab33c868a31d29724`. 30 tests, gồm native ASan/UBSan cho hình học menu, trục giữa, màu/viền và lựa chọn.
- Phông Sans Bold chung baseline, stroke, kích thước 1,5×; hàng 30 đơn vị, chữ cao 21 đơn vị. Runtime French=4, block MDT=2. Point sampling chỉ cho các nhãn menu chính/độ khó khi STA_TITLE, không sửa sampler nguồn.
- Phim opening có “6 năm sau…”, giữ 512×256, 30.000/1.001 fps, 2.278 frame. Đã giải mã lại MVD Windows và xem mẫu 400×240; các record đúng biên.
- Windows native đã chạy đủ hai RVZ, 9 phim và 6 bước chuẩn bị SD. Tạo lại cache từ delta cuối; áp update lên VN.4 đối chiếu khớp toàn bộ cây 3ds/cia của bản VN.5. Không kèm save/settings.
- CIA SHA256 `f5379df3e79c05f589b3cd25c4b913f756a07863c8edc5c321b021cfd9fda38d`; 3DSX `ee5e5bd2f34021f411626de46f84150a8db7814265dcc2a4a59d0e849122f25d`. Chi tiết: localization/metadata/vn5-validation.json. Chưa nghiệm thu toàn bộ gameplay trên máy thật.

---

# Bộ Windows một nút — 2026-11-30

- Đã chạy quy trình native Windows từ hai RVZ Europe G4BP08 revision 0 tới CHEP_VAO_THE: giải hai đĩa, tạo texture, chuyển đủ 9 phim/9 track âm thanh, áp font/menu/chữ và tái tạo cache.
- Python embedded có chữ ký hợp lệ của Python Software Foundation; FFmpeg tải trực tiếp, kiểm SHA256 trước khi chạy. Hai Prep EXE tự build từ nguồn và nhúng manifest UTF-8; chỉ phụ thuộc DLL hệ thống KERNEL32/msvcrt.
- Chạy thật trong đường dẫn có dấu Việt, dấu cách và ký tự &; nhận đĩa theo header, không theo tên tệp. Đã sửa việc truyền chế độ UTF-8 cho Python con. 29 tests Linux đạt.
- Đủ 2.635 tệp khớp manifest. Font/FST hai đĩa, vn_text.bin, textures.pak/pre khớp SHA256 với bộ VN.4 Linux đã chốt; 74 tệp menu khớp target SHA. ROM gốc giữ SHA ban đầu.
- File CMD mở từ thư mục khác vẫn đúng đường dẫn, từ chối thiếu ROM; chặn chạy đồng thời; chạy lại sau hoàn tất từ chối ghi đè, toàn bộ kết quả giữ nguyên hash.
- ZIP Windows 65 tệp, 25.667.963 byte, SHA256 `f7b49dc53ec68fe4d9f18aa70d741e4781d03442ce6530c8c5b9264bbe07fb47`. Không có ROM, SD game, save hoặc FFmpeg cache. Chi tiết: localization/metadata/windows-oneclick-validation.json. Binary game vẫn là build VN.4 bên dưới; đây là kiểm công cụ chuẩn bị SD, không phải gameplay máy thật.

---

# VN.4 — kiểm offline ngày 2026-11-29

- Catalog 3.229/3.229 bản ghi, 284 bảng có nội dung; 0 unresolved/rejected, reviewed=0. Pack 325.434 byte. Chi tiết coverage: localization/metadata/vn4-coverage.json.
- 26 tests Linux đạt; native ASan/UBSan kiểm đủ 284 bảng MDT nguồn thật/3.229 câu, exact words sau wrap, context hash, chỉ stamp x0 và fallback ngôn ngữ gốc.
- Audit layout: tối đa 600 đơn vị font, 8 dòng/trang, không có mục vượt ngưỡng. Các dòng cuối một từ bị đánh dấu đều là placeholder aaa của nguồn. Mẫu font thực 400×240 đã xem offline.
- Delta 133 spec/394 binding/37 biến thể tệp áp vào 74 tệp hai đĩa. Đối chiếu từng byte xác nhận chỉ 1.349.456 byte texel trong các texture đã chọn thay đổi; header/palette/offset/MDT giữ nguyên. Font và FST khớp delta, FST chỉ đổi độ dài font.
- Prep VN.4: 50.109 ảnh nguồn, 10.222 texture riêng, 18.745 texture/mip key, 0 lỗi giải mã; preload 408 tệp/27.812 key. Cache và manifest SD mới đã cập nhật, baseline/VN.3 giữ nguyên.
- CI [46283304502](https://github.com/ronvotri/port3ds/actions/runs/46283304502) success; tag `vn-beta6-full-test-4`, build commit `ca7dc8fc8d61f3bed1d93b22d4941bb648bc1f57`. Artifact ZIP SHA256 `3383324a14beb01c911abedf37547edc8eb084c79c3e9edc704b1e133c7238f7`.
- PuebloCTR-VN.cia SHA256 `99066aa98d466174ba70fba781846db380c33d1503344c01b2ccfd8ee8c07c81`.
- PuebloCTR-VN.3dsx SHA256 `48f612e7c389fe4f9b0b7c941563cb5ad27bfeda2007052ba5ea5bc13d2c359c`.
- Pack SHA256 `6e178fa86a5bd73d3625cc5d56670a86041789d76242d5cfdd282b9b32ab9f41`. Toàn bộ 2.635 tệp SD/3.340.853.907 byte khớp manifest. Đọc COMMIT.txt và artifact-report.json đi kèm; không dùng hash VN.3 dưới đây cho VN.4.
- Chưa kiểm console, save/load, timing phụ đề, toàn bộ nhánh gameplay, Disc 2 hoặc Verdugo. Checklist: docs/HARDWARE_QA.vi.md.

---

## Lịch sử VN.3
# VN.3 — kiểm offline ngày 2026-11-29

- CI [46275095311](https://github.com/ronvotri/port3ds/actions/runs/46275095311): build và draft-release success; tag `vn-beta6-story-test-3-layout1`, commit `6a9b1c57df58c39650b783bb622a9731f3ee22e3`.
- CIA SHA256 `b33346173c8f65c23be0692d8f2fb7e3c920db536b85e262b27b112aa76811a1`; 3DSX `83dcfb284a7072b897a8e34cbd42657fd85701d9254028b394e003e17fb14519` (khớp local). Pack `4d9178ac08d4b4880885ef0f47e562a151935af64708ad36e154f94f2f1fd5c5`.
- Docker chính thức build CIA/3DSX thành công; Title ID 000400000F565600. Checksum cuối cùng đọc artifact-report.json và COMMIT.txt kèm binary.
- 18 tests qua, có ASan/UBSan native reader, fallback gói hỏng/font sai, delta source/bounds/hash và FST chỉ đổi 4 byte độ dài.
- Private integration dùng toàn bộ 208 MDT gốc được chọn/1.279 câu: hash ngữ cảnh và exact words sau wrap đúng, chỉ x0 của block đích đổi, language English không trả nhầm tiếng Việt. ASan/UBSan qua.
- Catalog nhập 1.279 câu riêng từ nguồn Switch được chủ dự án cho phép; 0 reviewed. Pack 130.288 byte, 0 rejected khi compile. Font 197.504 byte, SHA256 36e18e4a60a6cc69646cdc3c8d1e71591f416f9fbbcf4fea0b56c3e227fdc25d.
- Dựng/xem 11 màn UI CPU thật 320×240 với credit Việt hóa bởi Votri Valley; mẫu font offline 400×240 có dấu Việt. Không phải ảnh gameplay hoặc console.
- SD-VN3 tạo riêng từ baseline, font/FST áp lại theo hash; Prep VN đã tái tạo texture pack/pre: 50.109 ảnh nguồn, 10.205 texture riêng, 18.728 key texture/alias, 0 lỗi giải mã; preload 408 file/27.816 key. Không ghi đè baseline/VN.2.
- Dàn lại dòng mềm Switch thành hội thoại cân đối. Audit 1.279 câu: tối đa 599 đơn vị chiều rộng, 3 dòng/trang; không có dòng cuối một từ ở prose và không có mục vượt ngưỡng. Ranh giới trang/đoạn trống và hàng chọn giữ riêng.
- Chưa đầy đủ nội dung, chưa thử máy thật/save/load/subtitle timing/Disc 2/Verdugo/playthrough. Xem SWITCH_IMPORT.vi.md và HARDWARE_QA.vi.md.

---

## Bằng chứng lịch sử VN.2 (không dùng checksum này cho VN.3)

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
# VN.6 / beta7.1 — 2026-12-01

Binary build `e29d562`, upstream `4e41ac9743ec3b3590376523a12cc57c85f0e67b`, version `B7.1-VN.6-TEST`. Local WSL/Docker build finished exit 0. CIA SHA256 `986cef2585f7fbbb87c4b1c4144391870f0c5203281b08908bf128efd2d4cb58`; 3DSX SHA256 `dd148a71a1cd22ec13e29025a5b21c33ec8a435c20855a5f76425b8b016e2e3f`. Verified CIA Title ID `000400000F565600` and binary structures.

Catalog validate: 197 UI entries, 196 translated, 1 needs_review (retained Chinese language name after source changed); 17 new strings translated. 30 tests passed. Actual CPU renderer produced 16 screens at 320×240 with ASan/UBSan, including three cheat categories, gyro horizontal/vertical and missing/damaged-file screens; inspected images and bitmap bounds. Title geometry/point-sampler code and VN.5 translation data preserved. SHA comparison verified VN.5 + patch reproduces VN.6 full game files; patch changes only CIA/3DSX. Hardware, gameplay, save/load migration and timing are untested for VN.6.

