# VN.4 hiện tại

Quy trình đầy đủ: [docs/VN4.vi.md](docs/VN4.vi.md). Catalog hiện tại 3.229/3.229 bản ghi, 284 bảng, 133 spec menu/ảnh hướng dẫn; runtime khóa source/context/font, alias cảnh khóa bằng chứng. Khi nguồn đổi phải giải lại dữ liệu cục bộ, kiểm hash/control và tạo lại delta/menu cache. Không tái dùng alias nếu bằng chứng không khớp. Các mục VN.3 bên dưới là lịch sử.

# Cập nhật upstream

1. Sao lưu memcard.bin, settings.bin và cấu hình từ /3ds/pueblo-vn. Lưu checksum; không ghi đè bản gốc.
2. git status phải được kiểm tra. Fetch upstream/tags; đọc release, issue chặn tiến trình và diff. Xác nhận commit tag thực, gitlink submodule và patches/BASE đồng nhất. Không chỉ tin nhãn latest.
3. Tạo update/<release> từ vn. Merge tag upstream vào nhánh này; không reset hoặc force push. Giữ main đồng bộ upstream bằng fast-forward khi có thể, không đưa thay đổi VN vào main.
4. Update submodule đúng gitlink, rà patches và overlay. Cập nhật upstream-lock.json sau khi kiểm tra thực tế. Nếu anchor overlay đổi, công cụ dừng để người tiếp quản rà soát.
5. Chạy python3 tools/localization/catalog.py sync. Giữ nguyên bản dịch không đổi; nguồn đổi được lưu history và needs_review; ID mất trở thành obsolete, không bị xóa. Xem localization/metadata/ui-update-report.json.
6. Rà chuỗi mới/đổi, placeholder/tag, NFC, font coverage và chiều rộng. Không tự chuyển reviewed. Catalog game VN.3 dùng mapping Switch/MDT theo source hash, context và German reference; import lại giữ reviewed, đổi nguồn thành needs_review. Không đoán ID di chuyển. Cần dữ liệu đĩa đúng để kiểm lại font và hash; xem docs/SWITCH_IMPORT.vi.md.
7. Chạy tests, generate_ui, baseline của bản mới và build VN; kiểm artifact, phim và data cục bộ. So sánh save bằng bản sao, không dùng save duy nhất để thử downgrade.
8. Thử máy thật theo docs/HARDWARE_QA.vi.md. Merge update/* vào vn khi đạt yêu cầu. Tag vn-* chỉ tạo draft release sau CI, không tự phát hành công khai.

Title ID và data root giữ cố định. Không đổi save format theo số phiên bản. CI chạy được không chứng minh chơi hết game. Nếu việc merge thay đổi dữ liệu/font gốc, phải tạo lại SD từ ROM trên máy cá nhân.

Kiểm release tự động (gồm prerelease): `python3 tools/localization/check_upstream.py --out /PRIVATE/upstream-check.json`. Công cụ resolve tag tới commit thực và gitlink CubeEvil4 qua GitHub, so với lock, không tự cập nhật lock.
