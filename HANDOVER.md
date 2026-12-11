# Dọn gói ngày 2026-12-11

Theo yêu cầu chỉ giữ bộ gốc cố định và full/patch mới nhất: DELIVERY hiện chỉ có 3 ZIP cùng checksum/hướng dẫn/log. Đã kiểm SHA cả trước/sau dọn. Xóa SD-VN6-BETA7.1-FULL, SD-VN8-0.2.1-FULL và các staging, kit giải nén/prototype/tool/ảnh UI cũ. ZIP full VN.8 giữ toàn bộ dữ liệu; manifest payload lưu ở work/metadata/current-vn8-full-data-manifest.json. Muốn dựng full lần sau, giải nén ZIP VN.8 sang staging mới, không dùng đường dẫn SD cũ đã xóa. Bộ gốc VN.5 bất biến; vẫn so patch từ manifest gốc VN.5. Baseline artifacts chuyển từ DELIVERY/baseline sang work/baseline-artifacts; giữ work/SD-BASELINE và WSL baseline. ROM/source/save không thay đổi. Chi tiết private work/metadata/cleanup-2026-12-11.json.

# Bàn giao VN.8 / upstream 0.2.1 — 2026-12-11

Đọc docs/VN8.vi.md và localization/metadata/vn8-validation.json. Binary source 41af42f, label nội bộ 0.2.1-VN.8; không vẽ phiên bản/trạng thái trên UI, bỏ “test” khỏi SMDH. Ghép tag v0.2.1 gồm v0.2.0; giữ dịch/font/menu/phim, Title ID/root/save. 30 tests, 16 CPU UI screens ASan/UBSan và build Docker/WSL qua; chưa gameplay/máy thật.

Giữ bản gốc VN.5 sharp cố định và bộ Windows gốc. Gói mới: FULL VN.8 và patch cộng dồn VN.5→VN.8, áp được cả VN.6/VN.7. Không kèm save/settings/dpad.bin. Private package script work/vn8/package.py kiểm mọi dữ liệu với manifest VN.5 và patch result == full payload. ZIP VN.7 cũ được dọn sau khi gói mới kiểm CRC. Dữ liệu nguồn cũ SD-VN6-BETA7.1-FULL hiện giữ nguyên để đối chiếu; SD-VN8-0.2.1-FULL là bản chơi mới. Chỉ public source/catalog/metadata, tuyệt đối không full/data.

# Bàn giao VN.7 / upstream 0.1.0 — 2026-12-02

Dọn tiếp theo yêu cầu người dùng: xóa ZIP full VN.6, patch VN.6 và log/checksum cũ, giải phóng thêm ~2,55 GB. Giữ bộ gốc cố định, ZIP patch VN.7, metadata và thư mục SD-VN6-BETA7.1-FULL làm nguồn dữ liệu cho kiểm patch. Các link ZIP VN.6 lịch sử không còn; manifest xóa tại private work/metadata/cleanup-2026-12-02.json.

VN.7 đã ghép tag v0.1.0 chính thức (0e61adb3bab735c5ed9d681fd988d513d57b839a). Binary build c2885ff, label 0.1.0-VN.7. Đọc docs/VN7.vi.md và localization/metadata/vn7-validation.json. Giữ nền cố định VN.5 sharp; patch cộng dồn thay CIA/3DSX, dùng được cả VN.6. Không đổi Title ID/root/save; upstream thêm dpad.bin cho bộ D-pad ở chế độ phụ, không ghi đè file này khi cài. 30 tests và 16 màn CPU UI 320x240 qua sanitizer; build local WSL/Docker exit0, chưa kiểm máy thật. Gói patch và log TXT ở DELIVERY, private script work/vn7/package_patch.py. Bộ Windows gốc giữ nguyên.

## Bàn giao VN.6 — 2026-12-01

Người dùng đã xác nhận bản phát hành đầu tiên bằng file Downloads/RE4-WINDOWS-1-CLICK-TXT.zip: SHA effd83e971ccdd42cd526909e8bf0d959dd8b94bbbfecb9127d45bc2221b3194, thực chất VN.5 sharp. Đây là nền cố định cho mọi patch cộng dồn về sau; không lấy VN.6 làm nền mới. Gói PATCH-TU-VN5 hiện tại đúng nền này. Đã dừng nâng bộ Windows; các thử nghiệm thay kit được revert. Xem localization/metadata/fixed-release-base.json.

Dọn theo yêu cầu người dùng ngày 2026-12-01: đã xóa 47 mục build/test/gói cũ (~50,88 GB), gồm các SD VN.1/3/4/5 và test Windows trùng. Giữ SD VN.6, hai ZIP full/patch VN.6, bộ Windows một nút, baseline, ROM gốc và code. Metadata SD cũ ở private work/metadata/retired-builds; danh sách xóa ở work/metadata/cleanup-2026-12-01.json. Các đường dẫn cũ trong lịch sử bên dưới có thể không còn; không chạy lại script đóng gói cũ nếu chưa thích nghi.

Đã ghép upstream beta7.1 `4e41ac9`; binary VN.6 từ `e29d562`, label `B7.1-VN.6-TEST`. Đọc docs/VN6.vi.md và localization/metadata/vn6-validation.json. Đã build local WSL/Docker exit0; 30 tests và 16 màn host UI qua sanitizer, chưa test máy thật. Gói full và patch từ VN.5 tại DELIVERY; hướng dẫn/log TXT. Chỉ CIA/3DSX thay đổi, dữ liệu VN.5 được giữ nguyên, patch khớp full theo SHA. Không đưa dữ liệu full lên public. Giữ Title ID/root/save; cài đè CIA, không gỡ game. Bộ Windows một nút cũ vẫn tạo VN.5, chưa nâng trong yêu cầu hai gói lần này.

## Bàn giao VN.5 — 2026-11-30

Bản cuối: tag vn-beta6-menu-movie-fix-5-sharp, game commit 1fbfee9bc99d72e298cab54ab33c868a31d29724; CI 46293004067 success. Native sampler nearest chỉ cho ID nhãn menu ở STA_TITLE; French runtime=4 khác MDT block=2. Menu chính và độ khó Sans Bold, stroke, 1,5×, trục giữa chung, viền đen; thẻ phim “6 năm sau…” giữ 2.278 frame. 30 tests CI qua; Windows pipeline native đã hoàn tất. Review/hardware playthrough chưa nghiệm thu.

Gói Windows sạch để cộng đồng; SD làm sẵn và update từ VN.4 chứa dữ liệu game, chỉ lưu riêng. Ba gói có hướng dẫn TXT. Đường dẫn mới: DELIVERY/SD-VN5-MENU-NET-PHIM-VIET; công cụ/QA riêng work/vn5. Không đổi Title ID/root/save format. Đọc localization/metadata/vn5-validation.json và work/vn5/packages.json cho hash. Các tag layout trước là thử nghiệm hoặc đã lỗi, không dùng thay tag sharp.

## Lịch sử VN.4

# Bàn giao — VN.4, 2026-11-29

Bổ sung bộ Windows một nút: tools/windows/README.vi.md và build_prep.sh/package_kit.py. Runtime Python embedded kèm riêng; FFmpeg tải lần đầu từ URL/SHA cố định. Bỏ 2 ROM vào ROMS, bấm TAO-SD-VIET-HOA.cmd, kết quả CHEP_VAO_THE. Không sửa ROM/ghi thẻ/ghi đè kết quả cũ. Không phát hành ROMS/work/_cache/logs. Binary game vẫn là tag vn-beta6-full-test-4; bộ Windows chỉ đổi công cụ chuẩn bị SD.

Đích công khai ronvotri/port3ds, nhánh vn; main giữ upstream. Người dùng cho phép dùng bản Switch mình/team dịch và yêu cầu credit **Việt hóa bởi Votri Valley**.

VN.4 phủ 3.229/3.229 bản ghi trong 284 bảng MDT có nội dung (291 bảng kể cả rỗng), 180 UI, 133 spec texture/menu/ảnh hướng dẫn, 394 binding/37 biến thể tệp. Alias 43 cảnh/323 câu có bằng chứng kiểm source/control/event. Chi tiết và cách tạo SD: docs/VN4.vi.md. Không còn unresolved/rejected trong kiểm kê. Tên riêng/placeholder nguồn giữ nguyên, reviewed=0; chưa console/playthrough/save-load. Không gọi đã chơi thử 100% hoặc sửa Verdugo.

Giữ Title ID 000400000F565600, /3ds/pueblo-vn và save format. Runtime dùng fra khi có pack; override cấu hình vẫn ưu tiên. Dữ liệu game/source extraction/ảnh atlas riêng ngoài Git. Public chỉ bản dịch, code, font và texel delta. CI không có ROM, chỉ tạo draft release.

Windows checkout E:/ROM/3DS/RE 4/PuebloCTR-VN quản lý Git. Build WSL case-sensitive /root/puebloctr/PuebloCTR-VN; baseline /root/puebloctr/baseline. Không build submodule Windows Tools/tools. Lock upstream trong localization/metadata/upstream-lock.json.

Baseline SD work/SD-BASELINE; stage mới DELIVERY/SD-VN4-MENU-ITEMS-FILES-TEST. Giữ DELIVERY/SD-VN3-STORY-TEST và gói VN.3 LAYOUT1. Dữ liệu riêng work/full-game, source-active.json/working.json; manual.tsv là các unit bổ sung. Không đưa source/ROM/save vào public ZIP. Bản cũ VN.3: tag vn-beta6-story-test-3-layout1, binary commit 6a9b1c57df58c39650b783bb622a9731f3ee22e3.

26 tests Linux và native 284 bảng nguồn thật/3.229 câu qua ASan/UBSan; audit layout tối đa 600 đơn vị và 8 dòng/trang. Xác định binary cuối bằng COMMIT.txt/artifact-report.json trong artifact, không suy từ HEAD tài liệu. Xem docs/VALIDATION.md để lấy CI/hash cuối.

Tiếp theo trên máy thật: checklist docs/HARDWARE_QA.vi.md, tập trung mọi menu, tài liệu dài, tiêu đề vật phẩm động, cảnh trang phục khác, chế độ phụ, phụ đề mở đầu, save bản sao, Disc 2 và Verdugo. Update phải kiểm source/context/font hash và alias mapping; không force push/reset hoặc tự nâng reviewed.
