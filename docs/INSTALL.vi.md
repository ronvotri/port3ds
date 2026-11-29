# Cài bản thử UI

Chỉ dùng New 3DS, New 3DS XL hoặc New 2DS XL có môi trường homebrew phù hợp. Bản UI TEST chưa dịch cốt truyện.

1. Sao lưu save trước. Bản gốc dùng /3ds/pueblo/saves/memcard.bin; bản VN dùng /3ds/pueblo-vn/saves/memcard.bin.
2. Dữ liệu baseline gốc phải giữ tại máy tính để đối chiếu. Bản SD-VN có cùng dữ liệu game gốc ở thư mục 3ds/pueblo-vn. Chép thư mục 3ds vào gốc SD bằng cách gộp thư mục; không thay toàn bộ thư mục 3ds có sẵn.
3. Cài PuebloCTR-VN.cia bằng FBI hoặc đặt PuebloCTR-VN.3dsx vào /3ds/pueblo-vn/ để chạy qua Homebrew Launcher dạng title takeover. CIA thuận tiện hơn cho giới hạn bộ nhớ.
4. Bản VN có Title ID khác upstream và có thể thử cài song song; cần kiểm máy thật. Dữ liệu hai bản nằm riêng nên cần thêm dung lượng nếu giữ cả hai.
5. UI mặc định tiếng Việt; có thể chọn lại ở mục ngôn ngữ màn hình dưới. Tiếng Việt chưa đổi ngôn ngữ cốt truyện gốc.
6. Nếu chép qua ftpd, khởi động lại console trước khi chơi theo lưu ý upstream. Ghi phiên bản, lỗi, crash.txt và log khi test.

Không tắt Defender hoặc chạy gói PuebloPrep bị cảnh báo. Bộ CLI tự build Linux chạy qua WSL, không phải file Windows phát hành từng bị báo.
