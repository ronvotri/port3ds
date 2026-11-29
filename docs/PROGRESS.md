# Tiến độ VN.4

| Phần | Độ phủ dữ liệu | Kiểm offline | Máy thật |
|---|---:|---|---|
| UI port | 180/180 | Validate, CPU renderer | Chưa |
| MDT menu/vật phẩm/tài liệu/phụ đề/chế độ phụ | 3.229/3.229, 284 bảng | Compiler, source/control/native ASan/UBSan | Chưa |
| Tên vật phẩm | 262 vị trí, thuộc tổng MDT | Một dòng, đo glyph | Chưa |
| Mô tả và tài liệu | 786 mô tả, 157 trang/đầu mục, thuộc tổng MDT | Trang/control/heading | Chưa |
| Menu/HUD texture và ảnh hướng dẫn | 116 + 17 spec | 394 binding, 37 biến thể tệp, delta/hash | Chưa |
| Font | 361 glyph | SHA, delta, mẫu 400×240 | Chưa |

Không có record unresolved/rejected trong kiểm kê hiện tại. 7 bảng rỗng, 34 stub không có message và 12 tệp không phải chữ được phân loại riêng. Tên riêng/placeholder giữ có chủ đích; không tính là câu dịch mới. Reviewed vẫn bằng 0. Xem [VN4](VN4.vi.md), [coverage](../localization/metadata/vn4-coverage.json), [validation](VALIDATION.md).
