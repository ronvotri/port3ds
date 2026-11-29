# Kiến trúc Việt hóa

Catalog UI: localization/vi/ui.json, UTF-8 NFC. Mỗi chuỗi có ID ui.<tên enum upstream>, resource/key, source_language/source, SHA256 nguồn, translation, status, context, font/size/spacing và review_notes. Trạng thái: untranslated, translated, reviewed, needs_review, obsolete. Hash nhận diện nội dung; ID tên enum không phụ thuộc dòng hoặc offset. Công cụ chỉ phân tích AST whitelist các bảng của ui_assets.py, không chạy generator khi trích xuất.

catalog.py extract/sync/validate/report: trích 180 chuỗi/template upstream. Sync giữ bản dịch, lưu nguồn cũ và bản dịch trong history khi nguồn đổi, giữ mục bị xóa dưới dạng obsolete. Kiểm placeholder theo multiset để giữ cả số lần xuất hiện; kiểm source hash, trạng thái, NFC và ký tự lỗi. Báo cáo mới/đổi/xóa/giữ tại localization/metadata/ui-update-report.json.

generate_ui.py dùng renderer upstream với catalog tách riêng, nối vi sau bảy ngôn ngữ cũ. Không đổi các chỉ số en/fr/de/es/it/ja/chs. Chữ S_L_VI là tài nguyên riêng của lớp VN. Font JP/SC upstream đã có dấu Việt; không thu hẹp toàn bộ font. Có kiểm khung ngang đã biết và contact sheet ở build/qa; đây không phải ảnh chụp gameplay. Cần QA dấu dọc, vị trí và chuyển màn thật.

apply_variant.py áp thay đổi có anchor kiểm tra sau make_tree vào bản dựng: ngôn ngữ thứ 8, lựa chọn default 8 (0 Auto), bước chọn 9; thay data root trong 16 file port; startup dùng vi; Title ID khác. Tất cả được lưu thành mã nguồn công cụ, không chỉ sửa build tạm.

Màn hình trên dùng font GameCube FNT/TPL, MDT với word big-endian: <0x80 là mã điều khiển, >=0x80 là chỉ số glyph + 0x80; không phải Unicode. Có bảng một ngôn ngữ và sáu ngôn ngữ; các archive DAS/DRS/EVD/DAT có thể nén yz2. Không đưa UTF-8 thẳng vào MDT. Bảng glyph, parser control-code, font atlas và công cụ đóng gói archive đầy đủ chưa được nghiệm thu. Không dùng bản PC/PS2/Wii/Remake trực tiếp.

Nghiên cứu tái sử dụng: đã tìm thấy bản dịch RE4 Remake 2023 của Ace Localizer trên Nexus, không phải bản GameCube 2005. Chưa tìm được nguồn Việt hóa GameCube có định dạng và quyền tái sử dụng được xác minh. Không nhập bản dịch bên thứ ba khi chưa có giấy phép/cho phép tương ứng. Không gửi tin nhắn xin quyền nếu chưa được người dùng yêu cầu.
