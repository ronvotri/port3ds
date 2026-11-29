# VN.4 hiện tại

Quy trình đầy đủ: [docs/VN4.vi.md](docs/VN4.vi.md). Catalog hiện tại 3.229/3.229 bản ghi, 284 bảng, 133 spec menu/ảnh hướng dẫn; runtime khóa source/context/font, alias cảnh khóa bằng chứng. Khi nguồn đổi phải giải lại dữ liệu cục bộ, kiểm hash/control và tạo lại delta/menu cache. Không tái dùng alias nếu bằng chứng không khớp. Các mục VN.3 bên dưới là lịch sử.

# Kiến trúc Việt hóa

Catalog UI: localization/vi/ui.json, UTF-8 NFC. Mỗi chuỗi có ID ui.<tên enum upstream>, resource/key, source_language/source, SHA256 nguồn, translation, status, context, font/size/spacing và review_notes. Trạng thái: untranslated, translated, reviewed, needs_review, obsolete. Hash nhận diện nội dung; ID tên enum không phụ thuộc dòng hoặc offset. Công cụ chỉ phân tích AST whitelist các bảng của ui_assets.py, không chạy generator khi trích xuất.

catalog.py extract/sync/validate/report: trích 180 chuỗi/template upstream. Sync giữ bản dịch, lưu nguồn cũ và bản dịch trong history khi nguồn đổi, giữ mục bị xóa dưới dạng obsolete. Kiểm placeholder theo multiset để giữ cả số lần xuất hiện; kiểm source hash, trạng thái, NFC và ký tự lỗi. Báo cáo mới/đổi/xóa/giữ tại localization/metadata/ui-update-report.json.

generate_ui.py dùng renderer upstream với catalog tách riêng, nối vi sau bảy ngôn ngữ cũ. Không đổi các chỉ số en/fr/de/es/it/ja/chs. Chữ S_L_VI là tài nguyên riêng của lớp VN. Font JP/SC upstream đã có dấu Việt; không thu hẹp toàn bộ font. Có kiểm khung ngang đã biết và contact sheet ở build/qa; đây không phải ảnh chụp gameplay. Cần QA dấu dọc, vị trí và chuyển màn thật.

apply_variant.py áp thay đổi có anchor kiểm tra sau make_tree vào bản dựng: ngôn ngữ thứ 8, lựa chọn default 8 (0 Auto), bước chọn 9; thay data root trong 17 file port; startup dùng vi; Title ID khác. Tất cả được lưu thành mã nguồn công cụ, không chỉ sửa build tạm.

Màn hình trên dùng font GameCube FNT/TPL, MDT với word big-endian: <0x80 là mã điều khiển, >=0x80 là chỉ số glyph + 0x80; không phải Unicode. Có bảng một ngôn ngữ và sáu ngôn ngữ; các archive DAS/DRS/EVD/DAT có thể nén yz2. Không đưa UTF-8 thẳng vào MDT. VN.3 có parser control-code/glyph, importer Switch, font delta và gói runtime riêng; không đóng gói lại archive gameplay. Native integration đã qua, máy thật chưa nghiệm thu. Xem docs/SWITCH_IMPORT.vi.md. Không dùng bản PC/PS2/Wii/Remake trực tiếp.

Nguồn hiện dùng: bản dịch Switch cũ do chủ dự án và team thực hiện, cho phép tái sử dụng và ghi công Votri Valley. Catalog game và quy trình ở docs/SWITCH_IMPORT.vi.md.

Nghiên cứu trước khi nhận nguồn Switch: đã tìm thấy bản dịch RE4 Remake 2023 của Ace Localizer trên Nexus, không phải bản GameCube 2005. Lúc khảo sát chưa tìm được nguồn Việt hóa GameCube có định dạng và quyền tái sử dụng được xác minh. Không nhập bản dịch bên thứ ba khi chưa có giấy phép/cho phép tương ứng. Không gửi tin nhắn xin quyền nếu chưa được người dùng yêu cầu.

## Công cụ kiểm kê game cục bộ

`inventory_game.py PRIVATE/data PRIVATE/catalog --prep SOURCE_BUILT_PREP` dùng archive parser upstream, chọn block tiếng Anh, giữ nguyên word/control/padding và đối chiếu tái tạo block byte-identical. Có thể tăng tốc yz2 bằng CLI tự build. Output chứa dữ liệu game, công cụ từ chối lưu trong checkout công khai. Kiểm kê hiện tại: 781 archive parse được, 352 MDT, 4.462 vị trí message, 2.668 bản ghi riêng theo resource/table/source hash; 46 mục bỏ qua/chưa đọc được (gồm stub MDT ngắn và DAT không phải archive). Đây không phải tổng chuỗi hiển thị đã xác nhận. ID game hiện là định danh kiểm kê theo nội dung và bảng, **chưa là registry đồng bộ bản dịch game hoàn chỉnh**; thay nguồn phải đối chiếu lại, không tự di chuyển bản dịch.

`render_ui_host.py TREE --out PRIVATE/screens` biên dịch renderer CPU thật với stub kiểu nền tảng/biến ngôn ngữ/trạng thái icon; xuất 11 màn Settings, Controls và startup ở 320×240, chạy AddressSanitizer và UndefinedBehaviorSanitizer. Không mô phỏng gameplay, timing hay thiết bị. `verify_movies.py PRIVATE/movie --out PRIVATE/report.json` kiểm container, số NAL/frame và giải mã toàn bộ H.264 qua ffmpeg; không kiểm MVD thật. `prepare_sd.py` tạo bản sao SD riêng và kiểm SHA256, từ chối đích đã tồn tại. `copy_save.py` dùng chế độ tạo file độc quyền, không ghi đè save có sẵn.
