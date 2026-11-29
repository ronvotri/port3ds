# Sao lưu, phục hồi và chuyển save

Tắt game và console trước khi chép. Sao lưu toàn bộ saves/ và settings.bin trước mỗi update. Giữ bản gốc có ngày giờ và SHA256; không ghi đè bản sao duy nhất.

Bản gốc: /3ds/pueblo/saves/memcard.bin. Bản VN: /3ds/pueblo-vn/saves/memcard.bin. Hai file độc lập; bản VN không tự di chuyển hoặc ghi đè save gốc. Muốn thử tiếp save gốc, tạo bản sao memcard.bin sang đường dẫn VN khi game đóng; nếu đã có save VN, sao lưu file đó trước và dùng công cụ di chuyển có chế độ từ chối ghi đè. Không lấy save đang mở trong game.

Phục hồi: sao lưu file hiện tại trước, rồi chép bản đã sao lưu vào đúng thư mục của bản muốn chơi. Format save giữ nguyên upstream, nhưng tương thích load thực tế giữa phiên bản vẫn cần thử trên máy. Thử save ở máy chữ đầu game, thoát hẳn, mở lại, load, đi qua cửa và save lần nữa. Giữ baseline để đối chiếu.

PuebloPrep CLI hỗ trợ --list-card, --export-gci và --import-gci. Chỉ chạy trên bản sao khi thử nhập/xuất. Không đưa save lên GitHub.
