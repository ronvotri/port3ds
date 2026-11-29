# Bàn giao — VN.3, 2026-11-29

Đích công khai: ronvotri/port3ds, nhánh vn; main giữ upstream. Người dùng cung cấp bản Switch cũ do mình/team dịch, cho phép dùng lại và yêu cầu credit **Việt hóa bởi Votri Valley**. Yêu cầu đầy đủ giữ riêng trong work/PROJECT_REQUEST.vi.txt.

## Trạng thái

- Upstream beta6 c649886a4af6395e7f96264f04f4910d11be04e0, CubeEvil4 0fd100af076c6806c06ef17016f4dc98e211597f. Baseline CIA/3DSX build bằng Docker chính thức; 3DSX khớp release.
- Hai RVZ Europe G4BP08 revision 0 giữ nguyên. Prep CLI tự build giải đủ hai đĩa, texture pack/pre và 9 phim; baseline check đạt.
- VN.2 là UI: tag vn-beta6-ui-test-2, binary commit b642e04abe635f1c8d311256281843e2493c05bd. Giữ gói cũ đối chiếu.
- VN.3 thêm 1.279 câu/208 bảng từ Switch + font màn trên, giữ 180 UI draft. Không viết lại archive gameplay. Runtime khóa nguồn/context/font; importer giữ control và không đoán bảng lệch ID. Xem docs/SWITCH_IMPORT.vi.md.
- Credit thấy tại chân Settings ở tiêu đề trong CPU renderer. Font 361 glyph/197.504 byte; public chỉ delta, không FNT gốc.
- Build local VN.3 và 18 tests đạt; native integration đủ 208 bảng thật/1.279 câu qua ASan/UBSan. Đọc COMMIT.txt/artifact-report trong artifact để xác định binary, không suy ra từ HEAD tài liệu.

VN.3 cuối: tag vn-beta6-story-test-3-layout1, build commit 6a9b1c57df58c39650b783bb622a9731f3ee22e3. CI 46275095311 build/draft-release success. Bản tag vn-beta6-story-test-3 trước sửa wrap đã bị dừng, không dùng. Xem localization/metadata/vn3-validation.json.

## Đường dẫn

Windows checkout E:/ROM/3DS/RE 4/PuebloCTR-VN. WSL chuẩn /root/puebloctr/PuebloCTR-VN; baseline /root/puebloctr/baseline. Windows submodule có thể dirty vì case collision; không dùng build engine.

Baseline SD: E:/ROM/3DS/RE 4/work/SD-BASELINE. Bàn giao: E:/ROM/3DS/RE 4/DELIVERY. SD mới: DELIVERY/SD-VN3-STORY-TEST; giữ SD-VN cũ. Nghiên cứu Switch riêng ở work/switch-study, không đẩy public. Ảnh font/check native là QA offline.

## Tiếp tục

Chưa đủ menu, vật phẩm, tài liệu, texture chữ và chế độ phụ; nhiều ss/Fra Switch cũ còn tiếng Anh/khác số câu. Chưa review ngữ cảnh, console, playthrough hoặc save migration. Không gọi full/100%. Dùng docs/HARDWARE_QA.vi.md: phim mở đầu, ông già, font/wrap, save bản sao, Disc 2 và Verdugo. Không tự nhận sửa lỗi upstream.

Title ID 000400000F565600, /3ds/pueblo-vn và save format giữ nguyên. Engine chọn fra khi có gói; override pueblo.cfg vẫn ưu tiên. Câu chưa dịch giữ slot Pháp. Update upstream phải kiểm anchor, source/context hash và font; không force push/reset công việc. CI tạo draft theo tag vn-*, không tự công bố release.
