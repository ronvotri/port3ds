# Cài bản thử VN.3

Chỉ dùng New 3DS, New 3DS XL hoặc New 2DS XL có homebrew phù hợp. Bản thử một phần story, chưa đầy đủ và chưa kiểm máy thật.

1. Sao lưu save. Bản gốc dùng `/3ds/pueblo/saves/memcard.bin`; VN dùng `/3ds/pueblo-vn/saves/memcard.bin`. Không thử trên save duy nhất.
2. Máy chủ dự án có dữ liệu riêng tại `DELIVERY/SD-VN3-STORY-TEST/3ds/pueblo-vn`. Người tải gói cộng đồng phải tự tạo baseline từ hai đĩa **Europe G4BP08 revision 0**, chạy installer và Prep VN theo [hướng dẫn](SWITCH_IMPORT.vi.md). Chỉ chép gói chữ vào font gốc sẽ không bật được tiếng Việt.
3. Gộp thư mục `3ds` của SD-VN3 vào gốc thẻ; không thay toàn bộ thư mục `3ds` có sẵn. Khi cập nhật VN.2, giữ save/settings đã sao lưu. Font hai đĩa, FST, textures.pak/pre và vn_text.bin phải cùng phiên bản.
4. Cài `PuebloCTR-VN.cia` qua FBI hoặc đặt `PuebloCTR-VN.3dsx` vào `/3ds/pueblo-vn/` để chạy Homebrew Launcher dạng title takeover. CIA thuận tiện hơn cho bộ nhớ. Title ID `000400000F565600` giữ nguyên; cài song song với upstream cần kiểm máy thật.
5. UI mặc định tiếng Việt. Gói chữ chọn slot Pháp cho story vì có phụ đề event. `RE4_GAME_LANGUAGE` trong pueblo.cfg vẫn ưu tiên: xóa override cũ hoặc đặt `fra`. Bật phụ đề trong game. Câu chưa ghép vẫn có thể là tiếng Pháp/tiếng gốc; chọn ngôn ngữ màn dưới chỉ đổi UI port.
6. Tại tiêu đề, chân Settings có **Việt hóa bởi Votri Valley**. Kiểm phim mở đầu, cảnh ông già, vật thể đầu làng, font và save/load bản sao theo [checklist](HARDWARE_QA.vi.md). Ghi phiên bản, SHA và log khi báo lỗi.

Sau khi truyền qua ftpd, khởi động lại console trước khi chơi. Không tắt Defender để chạy gói Prep bị cảnh báo; dùng CLI tự build từ nguồn. Giữ baseline trên PC để đối chiếu.
