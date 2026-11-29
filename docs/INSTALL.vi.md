# Cài bản thử VN.5

Để tự tạo dữ liệu từ ROM trên Windows, ưu tiên [bộ Windows một nút](../tools/windows/README.vi.md): bỏ hai ROM vào ROMS → bấm TAO-SD-VIET-HOA.cmd → chép 3ds và cia trong CHEP_VAO_THE. Công cụ tự tải FFmpeg lần đầu, không yêu cầu tự cài Python/WSL.

Dùng New 3DS, New 3DS XL hoặc New 2DS XL. VN.5 đã phủ toàn bộ chữ được kiểm kê, menu/vật phẩm/tài liệu và ảnh hướng dẫn; gameplay trên máy thật chưa được xác minh.

1. Sao lưu save: upstream `/3ds/pueblo/saves/memcard.bin`, bản VN `/3ds/pueblo-vn/saves/memcard.bin`. Không thử trên save duy nhất.
2. Tạo dữ liệu từ hai đĩa Europe G4BP08 revision 0 theo [VN4.vi.md](VN4.vi.md). Chủ dự án có SD sẵn tại `DELIVERY/SD-VN5-MENU-NET-PHIM-VIET`. ZIP cộng đồng không chứa ROM hay SD game.
3. Gộp thư mục `3ds` của SD-VN4 vào gốc thẻ. Giữ save/settings đã sao lưu. Font hai đĩa, FST, menu, textures.pak/pre và vn_text.bin phải cùng phiên bản.
4. Cài `cia/PuebloCTR-VN.cia` bằng FBI hoặc chạy `/3ds/pueblo-vn/PuebloCTR-VN.3dsx` qua Homebrew Launcher dạng title takeover. Title ID giữ `000400000F565600`.
5. Bật phụ đề; xóa override `RE4_GAME_LANGUAGE` cũ hoặc đặt `fra`. Ngôn ngữ màn dưới chỉ đổi UI của port. Nếu hash nguồn không khớp, runtime dùng chữ gốc: báo phiên bản đĩa và log thay vì ghép bảng tùy ý.
6. Kiểm credit **Việt hóa bởi Votri Valley** tại Settings tiêu đề, font/canh dòng, menu, vật phẩm, tài liệu, save/load bản sao và Disc 2 theo [checklist](HARDWARE_QA.vi.md).

Sau khi truyền qua ftpd, khởi động lại console. Giữ baseline trên PC để đối chiếu. Không tắt Defender để chạy gói Prep bị cảnh báo; dùng CLI tự build từ nguồn.

Cập nhật VN.4 → VN.5: chép thư mục 3ds và cia của gói update vào gốc thẻ, giữ saves/settings, cài lại CIA bằng FBI. Không gỡ game trước. Chỉ cài CIA khi bản sau chỉ đổi chương trình; bản đổi font/menu/chữ/phim cần dữ liệu đi kèm. Hướng dẫn ngắn trong từng ZIP là HUONG-DAN.txt.
