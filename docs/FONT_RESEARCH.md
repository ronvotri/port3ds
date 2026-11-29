# Font màn hình trên — khảo sát dữ liệu Europe revision 0

Đọc trực tiếp từ dữ liệu hai RVZ đã được PuebloPrep đối chiếu; chưa chỉnh font hoặc MDT gốc. Không đưa các file font này vào repository.

FNT có hai offset big-endian u32 ở đầu: TPL và bảng bearing. Các descriptor/pixel offset của TPL tương đối với đầu TPL. Bảng bearing có hai byte mỗi glyph; `MessageFont::getSize` đọc signed left/right và dùng entry 1 cho glyph 0.

| File trên Disc 1 | Byte | Offset TPL | Offset bearing | Số cặp bearing từ phần đuôi file | Texture đầu: H×W, format |
|---|---:|---:|---:|---:|---|
| font/common_p.fnt | 98.848 | 32 | 98.464 | 192 | 192×1024, 8 (CI4) |
| font/event1_p.fnt | 525.216 | 32 | 524.448 | 384 | 1024×1024, 8 (CI4) |
| font/sscrn_p.fnt | 525.792 | 32 | 524.448 | 672 | 1024×1024, 8 (CI4) |
| font/movie_j.fnt | 57.760 | 32 | 57.504 | 128 | 112×1024, 8 (CI4) |

Số cặp ở trên là phép đo phần đuôi file, chưa xác nhận tất cả đều là glyph được sử dụng. Font bảng phụ đề phim và font giao diện phụ phải kiểm riêng; không suy một bảng Unicode chung từ common_p.fnt.

Nguồn sở hữu logic: `external/CubeEvil4/src/game/mes.cpp`, các hàm `getCharCode`, `isCtrlCode`, `MessageFont::create/getSize`, `MessageControl::loadCommonFont/loadSystemFont/loadStageFont/loadEventFont`, `draw`; và các patch trong `port/whole/patches`, đặc biệt các bản sửa retail language/subtitle. Phải xem **build tree đã áp patch**, vì src/ gốc không đủ mô tả hành vi port sau biến đổi.

Các điểm cần chú ý trước khi làm font Việt:

- Word MDT `<0x80` là lệnh; nhiều word tiếp theo là tham số dù giá trị có thể lớn. Không quét mọi word lớn rồi coi tất cả là glyph.
- `getCharCode` trừ 0x80; mã glyph không phải Unicode. Công cụ upstream retail_messages.py chỉ in bản xem thô, còn ghi rõ chữ hoa bị lệch; không dùng kết quả đó làm bản dịch đã xác minh.
- `draw` hiện chọn `m_mTex[0]`. Chỉ thêm texture sheet thứ hai vào TPL không đủ để hiển thị glyph mới. Cần kiểm việc mở rộng sheet đầu hoặc thay logic chọn sheet, đồng thời giới hạn texture của renderer 3DS và kích thước bộ nhớ font.
- Common font không có sẵn đủ vị trí cho toàn bộ dấu Việt. Mọi phương án mở rộng phải kiểm đúng dung lượng buffer thực tế sau các patch retail, cách tải font theo ngôn ngữ và texture cache/read-ahead; không thay file lớn hơn rồi giả định an toàn.
- Thiết kế registry glyph phải lưu mã nguồn, font/ngữ cảnh, mã Việt và metric, giữ biểu tượng nút và tag. Cần test roundtrip FNT/TPL, bearing, mip/tile/CLUT và MDT/archive trước khi dịch toàn bộ.
- Bản UI VN hiện không thay những font hoặc bảng game này. Font Noto đã kiểm của màn hình dưới không chứng minh font màn hình trên đã hỗ trợ tiếng Việt.
