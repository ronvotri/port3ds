# PuebloCTR VN — Votri Valley

Port Resident Evil 4 cho **New 3DS / New 2DS XL**, dựa trên [PuebloCTR](https://github.com/lonelyversemaker/PuebloCTR) và [CubeEvil4](https://github.com/Andiweli/CubeEvil4-Android).

**0.2.1-VN.8 dựa trên bản chính thức PuebloCTR 0.2.1**, giữ 3.229/3.229 bản ghi Việt hóa, 116 nhãn ảnh, 17 hình hướng dẫn và có 201 chuỗi UI màn dưới. Patch cộng dồn từ bộ gốc VN.5, dùng được cả trên VN.6/VN.7. Chưa kiểm bản Việt hóa mới trên máy thật hoặc playthrough. Số liệu gồm bản ghi dùng chung, tên riêng và placeholder gốc; không lấy số bản ghi làm tỷ lệ trải nghiệm đã nghiệm thu. Xem [nhật ký VN.8](docs/VN8.vi.md).

Repository công khai: https://github.com/ronvotri/port3ds — nhánh `main` giữ upstream, nhánh `vn` phát triển tiếng Việt. Không chứa ROM hoặc dữ liệu game. Bạn cần hai đĩa GameCube cùng khu vực/revision. Bộ dữ liệu cục bộ hiện có: Europe G4BP08, revision 0, đĩa 1 và 2.

Tài liệu: [BUILD](BUILD.md), [INSTALL](docs/INSTALL.vi.md), [UPDATE](UPDATE.md), [LOCALIZATION](LOCALIZATION.md), [HANDOVER](HANDOVER.md), [KNOWN_ISSUES](KNOWN_ISSUES.md), [tiến độ](docs/PROGRESS.md).

**Windows một nút:** giữ bộ gốc `RE4-WINDOWS-1-CLICK-TXT.zip` (VN.5), bỏ đủ hai ROM vào `ROMS`, bấm `TAO-SD-VIET-HOA.cmd`, chờ thư mục `CHEP_VAO_THE`, rồi cài patch cộng dồn mới nhất. Không cần tự cài Python/WSL; lần đầu tự tải FFmpeg và kiểm SHA256. [Hướng dẫn](tools/windows/README.vi.md). Không phải chạy lại bộ từ ROM khi đã cài game.

Chi tiết bản đầy đủ theo kiểm kê và cách tạo SD: [VN.4](docs/VN4.vi.md). Nguồn nhập giai đoạn đầu: [Switch → 3DS](docs/SWITCH_IMPORT.vi.md). **Việt hóa bởi Votri Valley**; bản dịch Switch cũ do chủ dự án cùng team thực hiện, được cho phép dùng lại.

VN.5 sửa menu chính/chọn độ khó: phông đậm đồng cỡ, phóng 1,5×, canh giữa, viền đen và lấy mẫu điểm để chữ sắc nét. Thẻ chữ cuối phim mở đầu là “6 năm sau…”. Tag cuối `vn-beta6-menu-movie-fix-5-sharp`; xem [kiểm chứng](docs/VALIDATION.md).

Bản hiện hành bỏ dòng trạng thái/phiên bản khỏi giao diện. Giữ nhận diện build trong log để đối chiếu.

## Ghi công và giấy phép

PuebloCTR: lonelyversemaker (MIT cho phần việc riêng, xem LICENSE). CubeEvil4: Andiweli; decompilation: adonis-singh/re4; dolsdk2004 và cộng đồng doldecomp. Game, nhân vật, nội dung và dữ liệu thuộc Capcom/các chủ sở hữu. Không có sự bảo trợ của Capcom hay Nintendo. Giữ nguyên THIRD-PARTY.md và licenses/. Font Noto Serif JP/SC theo SIL OFL 1.1. Lớp công cụ và bản dịch tự viết của Votri Valley trong repository này dùng MIT như LICENSE; điều đó không cấp lại quyền cho tài nguyên game hoặc bản dịch bên thứ ba.

Xem hướng dẫn upstream tại https://github.com/lonelyversemaker/PuebloCTR/tree/v0.1.0 .

Ảnh dưới do mã renderer CPU thực tế dựng offline ở 320×240 mỗi màn, **không phải gameplay hoặc kiểm thử console**.

![UI tiếng Việt dựng offline](docs/previews/vi-tabs-native.png)
