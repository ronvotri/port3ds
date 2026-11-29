# Tiến độ có bằng chứng — VN.3

| Phần | Đã nhập/dịch | Reviewed | Kiểm offline | Máy thật |
|---|---:|---:|---|---|
| UI màn dưới | 180/180 bản ghi upstream | 0 | Validate, 11 màn CPU renderer | Chưa |
| Event EVD | 541 câu riêng | 0 | Source/control/native reader | Chưa |
| Core/phim (`etc`) | 329 câu, gồm 10 câu phim mở đầu | 0 | Source/control/native reader | Chưa |
| Room st1/st2/st3/st4 | 126 / 114 / 122 / 47 | 0 | Source/control/native reader | Chưa |
| Menu/vật phẩm/tài liệu/chế độ phụ | Chưa đầy đủ, chưa có mẫu số toàn game | 0 | Nhiều bảng Switch lệch cấu trúc hoặc còn tiếng Anh | Chưa |
| Font màn trên | 361 glyph | — | Delta/font hash, mẫu 400×240; build được | Chưa |

Tổng game catalog **1.279 bản ghi riêng / 208 bảng**, không phải 100% game. Nguồn Switch của chủ dự án cùng team; credit Votri Valley. 1.624 lần ghép trên hai đĩa có lặp; không cộng thành số câu dịch. [Chi tiết](SWITCH_IMPORT.vi.md).

18 unit/integration tests đạt; native C++ kiểm đủ 208 bảng nguồn thật/1.279 câu với ASan/UBSan. CIA/3DSX build thành công. Các kiểm tra này không thay gameplay, console, review ngữ cảnh hoặc playthrough. `translated` là bản nhập có cấu trúc hợp lệ, không tự nâng thành `reviewed`.
