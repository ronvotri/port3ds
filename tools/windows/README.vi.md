# Resident Evil 4 New 3DS — bộ tạo Việt hóa một nút trên Windows

**Việt hóa bởi Votri Valley — B7.1-VN.6-TEST / PuebloCTR beta7.1**

1. Giải nén ZIP ra ổ cứng PC. Không chạy bên trong WinRAR hoặc trực tiếp trên thẻ nhớ. Cần Windows 10 phiên bản 1903 trở lên / Windows 11 x64, còn ít nhất 12 GB trống.
2. Bỏ **đúng hai ROM Resident Evil 4 GameCube Europe G4BP08 revision 0, Disc 1 và Disc 2** vào thư mục **ROMS**. Nhận RVZ nén Zstd/None, ISO hoặc GCM; không cần đổi tên. Không dùng bản Wii, Switch, USA hoặc Nhật. Bộ này không kèm ROM.
3. Bấm đúp **TAO-SD-VIET-HOA.cmd**. Lần đầu cần Internet: công cụ tự tải FFmpeg từ Gyan (nhà cung cấp bản Windows được trang FFmpeg dẫn tới), kiểm SHA256 rồi xử lý phim. Không phải tự cài Python, WSL hay gõ lệnh.
4. Chờ hiện **HOAN TAT**. Thư mục **CHEP_VAO_THE** tự mở. Sao lưu save trên thẻ trước, rồi chép **hai thư mục 3ds và cia bên trong** vào **gốc thẻ**. Không chép cả CHEP_VAO_THE bao ngoài. Thẻ cần trống khoảng 4 GB.
5. Lắp thẻ vào **New 3DS / New 3DS XL / New 2DS XL** đã có Luma và FBI. Vào **FBI → SD → cia → PuebloCTR-VN.cia → Install CIA**. Về HOME mở game và bật phụ đề. Nếu cấu hình cũ có `RE4_GAME_LANGUAGE`, đặt `fra` hoặc bỏ override cũ.

Công cụ không sửa ROM gốc, không tự ghi vào thẻ và từ chối ghi đè CHEP_VAO_THE đang có. Muốn tạo lại, đổi tên thư mục kết quả cũ trước. Khi lỗi, dừng và gửi file trong **logs** để được hỗ trợ. Nếu tải FFmpeg bị ngắt, bấm chạy lại để tải lại. Các lần chạy có workspace riêng; **work**, **ROMS**, **_cache** và **logs** không phải dữ liệu chép vào thẻ.

Bản dịch bao gồm 3.229 bản ghi theo kiểm kê, menu, vật phẩm, tài liệu, phụ đề và các ảnh hướng dẫn. Tên riêng/placeholder nguồn giữ có chủ đích. Bản TEST, chưa xác nhận mọi nhánh gameplay trên máy thật. Không tắt Defender để chạy nếu có cảnh báo; báo lại tên tệp và cảnh báo để kiểm tra.

Nguồn: https://github.com/ronvotri/port3ds/tree/vn/tools/windows . Binary game giữ build commit trong game/COMMIT.txt. Python embedded giữ giấy phép đi kèm; FFmpeg được tải trực tiếp khi chạy, không phân phối lại trong ZIP này. Chi tiết dependency/SHA: tools/windows/dependencies.json và KIT-MANIFEST.json.
