# VN.4 — menu, vật phẩm, tài liệu và hội thoại

Credit: **Việt hóa bởi Votri Valley**. Dựa trên bản Switch cũ của chủ dự án và team, bổ sung bản dịch cho các phần còn thiếu của bản GameCube Europe G4BP08 revision 0 dùng trong PuebloCTR beta6.

## Phạm vi kiểm kê

- 3.229/3.229 bản ghi trong 284 bảng MDT có nội dung; không còn bản ghi chưa ghép hoặc bị compiler loại. Có thêm 7 bảng rỗng; 34 stub 32 byte không chứa message và 12 tệp âm thanh/metadata/dummy không phải bảng chữ.
- 262 vị trí tên vật phẩm, 786 bản ghi mô tả trong ba bảng dùng chung vật phẩm và 157 trang/đầu mục tài liệu. Các số này nằm trong tổng 3.229, không cộng lại thành câu mới. Tên riêng và placeholder nguồn được giữ có chủ đích.
- Bao gồm phụ đề, radio, menu dạng chữ, chế độ phụ và 43 biến thể cảnh/323 bản ghi. Bản đồ alias chỉ dùng khi số câu, control và bằng chứng cảnh khớp; khóa hash nguồn, không đoán ID khi cập nhật.
- 180 chuỗi UI của port; 116 nhãn texture menu/HUD và 17 ảnh hướng dẫn: 133 spec, 394 liên kết texture, 37 biến thể tệp trên hai đĩa. Public chỉ có delta texel, không có archive/ảnh game gốc.

Đây là độ phủ của dữ liệu đã kiểm kê, chưa phải xác nhận mọi nhánh gameplay đã được chơi thử. Trạng thái reviewed vẫn bằng 0. Xem [coverage JSON](../localization/metadata/vn4-coverage.json).

## Canh chữ

Prose được dàn lại theo chiều rộng glyph thật, cân khoảng trống giữa các dòng và tránh dòng cuối một từ. Giữ ranh giới trang, đoạn trống, control, dòng lựa chọn và tiêu đề động của vật phẩm. Tên vật phẩm buộc một dòng; compiler từ chối nếu vượt 600 đơn vị font. Tài liệu dài chia theo trang nguồn. Audit toàn catalog: tối đa 600 đơn vị, 8 dòng/trang, không có mục vượt ngưỡng; các cờ một từ còn lại là placeholder `aaa` của nguồn.

Font 361 glyph, 197.504 byte; nguồn Noto Serif JP đã khóa SHA và giấy phép OFL. Texture được vẽ lại tại hình chữ nhật đã chọn và lượng tử hóa về đúng GX/palette nguồn. Không đổi kích thước archive, header, offset hay MDT. Mẫu 400×240 và kiểm native là QA offline.

## Tạo SD riêng từ đĩa của bạn

Build CLI baseline và CLI VN theo [BUILD.md](../BUILD.md). Chuẩn bị đủ hai đĩa Europe G4BP08 revision 0; giữ baseline và save riêng. Từ thư mục repo trên Linux:

```bash
/PATH/baseline/puebloprep-cli --in DISC1.rvz --in DISC2.rvz --out /PRIVATE/SD-BASELINE --textures --movies
python3 tools/localization/install_game_data.py /PRIVATE/SD-BASELINE /PRIVATE/SD-VN4 --catalog localization/vi/game.json --font-patch localization/fonts/common-p-vn.patch.json --texture-patch localization/textures/menu-vn.patch.json
build/prep-vn4-cli/puebloprep-cli --out /PRIVATE/SD-VN4 --textures
mkdir -p /PRIVATE/SD-VN4/cia
cp dist/PuebloCTR-VN.cia /PRIVATE/SD-VN4/cia/
cp dist/PuebloCTR-VN.3dsx /PRIVATE/SD-VN4/3ds/pueblo-vn/
```

Đích installer phải chưa tồn tại. Khi tái tạo texture VN, chỉ dùng `--out ... --textures`: đọc ROM bằng `--in` ở bước này sẽ ghi lại tài nguyên gốc. Bộ font/FST, menu texel, texture cache và vn_text.bin phải cùng phiên bản. Installer xác minh SHA trước khi sửa và không sửa baseline. Xem [cài lên máy](INSTALL.vi.md).

## Duy trì bản dịch

`extract_game.py` đọc nguồn cục bộ, xuất MDT và nguồn chữ vào thư mục riêng ngoài Git. `assemble_game.py` ghép các unit đã dịch, giữ whitespace/control và alias cảnh có bằng chứng trong `localization/mappings`. `compile_game.py` tạo PVNTXT01, kiểm glyph, layout, source/context và font hash. Sửa tên dài trong `localization/vi/item-names.json`. `build_texture_patch.py` đọc tài nguyên gốc cục bộ, `localization/vi/textures.json` và font đã khóa để sinh delta. Không commit source extraction hoặc ảnh atlas game.

Runtime chỉ dùng gói khi path/source/font/checksum khớp, giữ nguyên save format, Title ID `000400000F565600` và root `/3ds/pueblo-vn`. Slot nội bộ là `fra` để giữ phụ đề event. Override `RE4_GAME_LANGUAGE` vẫn ưu tiên, nên xóa override cũ hoặc đặt `fra`.

## Kiểm chứng và giới hạn

26 tests Linux, native C++ ASan/UBSan trên toàn bộ 284 bảng nguồn thật/3.229 bản ghi; exact words sau wrap, fallback ngôn ngữ, font sai và gói hỏng được kiểm. Font/FST/delta có kiểm source/hash/bounds. Prep đã tạo lại cache hai đĩa. Build CI và hash binary được ghi riêng trong [VALIDATION.md](VALIDATION.md).

Chưa kiểm máy thật, save/load thực tế, timing phụ đề hoặc playthrough mọi chế độ. Chưa xác nhận sửa lỗi Verdugo của upstream. Giữ bản VN.3 và save sao lưu để đối chiếu theo [HARDWARE_QA.vi.md](HARDWARE_QA.vi.md). CI chỉ tạo draft release cho bản TEST.
