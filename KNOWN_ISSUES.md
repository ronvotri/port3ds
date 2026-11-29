# Lỗi và giới hạn đã biết

Kiểm tra ngày 2026-11-29; https://github.com/lonelyversemaker/PuebloCTR/issues .

- Upstream #4 (open): báo cáo bản USA G4BE08 màn hình đen sau trận Verdugo, ở khu vực sau thương nhân. Tác giả thử save trên New 3DS cùng bản nhưng chưa tái hiện; đang xin log. Không kết luận Europe miễn lỗi hay VN đã sửa. https://github.com/lonelyversemaker/PuebloCTR/issues/4
- Upstream #5 (open): GUI không cho để trống Disc 1/2 khi tạo lại danh sách texture theo hướng dẫn cập nhật. Dùng CLI từ nguồn nếu cần; chưa tuyên bố sửa GUI. https://github.com/lonelyversemaker/PuebloCTR/issues/5
- README upstream chỉ báo thử khoảng một phần ba game; phần còn lại và chế độ phụ chưa kiểm đầy đủ. Hiệu ứng đọc lại framebuffer còn thiếu; đèn có thể xuyên tường, cảnh nặng giảm FPS, đổi khu có ảnh đứng ngắn. HOME Menu sau FTP vẫn cần khởi động lại máy trước khi chơi. https://github.com/lonelyversemaker/PuebloCTR/tree/v0.1.0-beta6
- VN.4 đã ghép đủ 3.229 bản ghi hợp lệ trong bộ trích xuất, kèm ảnh menu/hướng dẫn. Đã kiểm 34 MDT bị bỏ qua đều là stub rỗng 32 byte, 12 tệp khác là âm thanh/bảng kích thước/dummy. Đây là độ phủ dữ liệu, không phải chứng nhận chơi hết game. Font/wrap, vị trí menu, âm thanh/phụ đề và các nhánh chơi vẫn cần kiểm console; xem docs/VN4.vi.md.
- Icon/banner VN được sinh từ renderer trung tính upstream: monogram V và dòng CTR VN, giữ ghi công tác giả. Cần xem trực tiếp trên HOME Menu để kiểm độ rõ thực tế.
- Chưa thử New 3DS, MVD thật, save/load, cài song song và cập nhật qua FBI. Kiểm header/build không thay cho kiểm máy thật.
- Homebrew Title ID đã chọn khác upstream, chưa có chứng nhận không trùng mọi homebrew khác.
