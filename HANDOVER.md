# Bàn giao — 2026-11-29

Yêu cầu đầy đủ của người dùng được giữ riêng tại E:/ROM/3DS/RE 4/work/PROJECT_REQUEST.vi.txt. Repo phát hành công khai đã được người dùng đổi sang ronvotri/port3ds; repository PuebloCTR-VN tạo lúc đầu không còn là đích dự án.

## Đã xác minh

- ROM Europe G4BP08 revision 0, đủ đĩa 1/2; SHA256 ở work/metadata/rom-inventory.json, không chỉnh ROM.
- Upstream beta6 c649886a4af6395e7f96264f04f4910d11be04e0, CubeEvil4 0fd100af076c6806c06ef17016f4dc98e211597f.
- Đã cài Debian WSL và Docker; build image chính thức. Baseline CIA và 3DSX đã build; baseline 3DSX khớp release chính thức.
- Tự build PuebloPrep CLI Linux từ nguồn; giải hai RVZ, texture pack/list và 9 phim; --check báo 1327 file disc0, 1277 file disc1, 0 problems, folder matches discs.
- Catalog 180 UI draft; 0 reviewed. Công cụ update có unit tests. CIA/3DSX UI TEST đã build; cần dùng bản cuối cùng theo commit/artifact report thay vì đoán từ tên.

## Chưa hoàn thành

Việt hóa cốt truyện, font và menu màn hình trên, phụ đề phim, toàn bộ nội dung game, importer/exporter game hoàn chỉnh; review bản dịch theo bối cảnh; kiểm console, playthrough, update/save migration trên console. Icon V/banner CTR VN có quy trình tái tạo riêng dựa trên renderer upstream, chưa xem trên console. Đọc docs/PROGRESS.md để phân biệt số lượng UI và tổng game chưa biết. Không trình bày nền tảng này là dự án hoàn thành.

## Đường dẫn và tiếp tục

Windows checkout quản lý: E:/ROM/3DS/RE 4/PuebloCTR-VN (submodule có thể dirty do Windows case collision, không dùng để build).
Linux baseline: /root/puebloctr/baseline. Linux VN: /root/puebloctr/PuebloCTR-VN. Dữ liệu SD baseline cục bộ: E:/ROM/3DS/RE 4/work/SD-BASELINE. Thư mục bàn giao: E:/ROM/3DS/RE 4/DELIVERY. Logs/metadata riêng tại work/. Có thể tái tạo mọi bước từ BUILD.md. Commit các thay đổi rồi fetch Windows checkout vào Linux bằng remote local; không dùng git reset --hard lên công việc mới.

Ưu tiên tiếp: kiểm UI TEST trên New 3DS, khảo sát atlas common_p.fnt và bảng glyph bằng dữ liệu gốc; trích MDT kèm control words nguyên vẹn; xây roundtrip archive/font trước khi dịch hàng loạt. Ghi rõ nguồn và ngữ cảnh từng câu. Lỗi Verdugo thuộc upstream, cần thử có log và save bản sao.

Bản UI cuối của giai đoạn nền tảng: tag vn-beta6-ui-test-1 / 65243b1f4350bd4dc4a84197a14a0ab43566b83a. CI và draft release đã thành công. Xem docs/VALIDATION.md để biết checksum, giới hạn và các phần còn lại. Công cụ kiểm kê/host-render bổ sung ở nhánh vn có thể mới hơn commit của binary; không nhầm HEAD tài liệu với COMMIT.txt của artifact.
