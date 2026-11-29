# Build từ đầu

## Bộ Windows một nút

Từ checkout Linux phân biệt hoa/thường và baseline beta6 đã có build/prep-tree, chạy `bash tools/windows/build_prep.sh /PATH/baseline /PRIVATE/windows-downloads`. Cần mingw-w64 GCC POSIX và windres. Script build hai CLI tĩnh, nhúng manifest UTF-8 để nhận đường dẫn có dấu trên Windows 10 1903+; không tải lại gói EXE từng bị cảnh báo.

Tải Python embedded x64 theo URL và SHA256 trong tools/windows/dependencies.json vào thư mục downloads, rồi dùng `python3 tools/windows/package_kit.py --output /PRIVATE/windows-kit --downloads /PRIVATE/windows-downloads --game /PRIVATE/verified-vn4-dist`. Đích phải chưa tồn tại. Artifact game phải giữ COMMIT.txt, CIA/3DSX và checksum của build VN.4 đã xác minh. Kit chứa Python cùng giấy phép, code/delta và CLI; không chứa ROM, dữ liệu SD hay FFmpeg. Launcher tự tải đúng FFmpeg ZIP đã khóa SHA256, không tự đổi phiên bản khi nhà cung cấp cập nhật. Không đưa ROMS/work/_cache/logs vào ZIP phát hành. Xem tools/windows/README.vi.md.

## Môi trường

Dùng Linux/WSL với filesystem Linux cho checkout, Git, Docker, Python 3, Pillow, numpy, FFmpeg libx264. Không clone engine lên filesystem Windows để build vì đường dẫn Tools/tools bị trùng. Dockerfile chính thức dùng devkitARM r68, libctru 2.7.0, citro3d 1.7.1, LLVM 22.1.8, makerom 0.19.0 và bannertool 1.2.3. Lock: localization/metadata/upstream-lock.json.

```bash
git clone --recursive --branch vn https://github.com/ronvotri/port3ds.git
cd port3ds
python3 tools/localization/catalog.py validate
python3 -m venv build/assets-venv
build/assets-venv/bin/pip install -r tools/requirements-assets.txt
build/assets-venv/bin/python -m unittest discover -s tests -v
bash tools/fetch_fonts.sh
build/assets-venv/bin/python tools/localization/generate_ui.py
build/assets-venv/bin/python tools/localization/generate_branding.py
docker build -t puebloctr-build docker
docker run --rm -v "$PWD":/work/repo -w /work/repo puebloctr-build bash -c 'git config --global --add safe.directory "*"; bash tools/localization/build.sh Beta6-VN.4-TEST'
python3 tools/localization/verify_artifacts.py dist/*.cia dist/*.3dsx --out dist/artifact-report.json
```

Kết quả: dist/PuebloCTR-VN.cia, PuebloCTR-VN.3dsx, vn_text.bin, common-p-vn.patch.json, menu-vn.patch.json, game-text-report.json và SHA256SUMS.txt. Gói chữ không chạy với font gốc: tạo SD mới theo docs/VN4.vi.md và tạo lại texture pack/pre. Build entry bật RE4_VN_TEXT cho hook runtime. generate_ui tạo build/vn-ui_assets.h; make_tree chỉ áp overlay VN khi PUEBLO_VARIANT=vi. Font tải từ tag cố định và kiểm SHA256 theo công cụ upstream. CI thực hiện cùng quy trình, không có dữ liệu game.

## Baseline

Checkout upstream v0.1.0-beta6 trong thư mục riêng, clone recursive. Build bằng Dockerfile chính thức rồi chạy tools/build.sh --release --version v0.1.0-beta6 và tools/build_cia.sh v0.1.0-beta6 trong container. Không đặt PUEBLO_VARIANT. Bản local 3DSX khớp SHA256 của release chính thức; CIA có thể khác do metadata tạo lúc đóng gói. Kiểm cấu trúc và Title ID bằng verify_artifacts.py --title-id 000400000F504300.

## PuebloPrep và dữ liệu riêng

PuebloPrep CLI không cần SDL/ImGui. Từ checkout baseline:

```bash
python3 tools/make_tree.py external/CubeEvil4 . build/prep-tree
cmake -S build/prep-tree/port/puebloprep -B build/prep-cli -G Ninja -DCMAKE_BUILD_TYPE=Release -DPUEBLOPREP_VERSION=v0.1.0-beta6
cmake --build build/prep-cli -j 6
build/prep-cli/puebloprep-cli --in DISC1.rvz --in DISC2.rvz --out /PRIVATE/SD-BASELINE --textures --movies
build/prep-cli/puebloprep-cli --in DISC1.rvz --in DISC2.rvz --check /PRIVATE/SD-BASELINE
```

GUI: dùng tools/build_puebloprep.sh linux|windows VERSION trên Linux theo upstream; SDL release-3.4.16, ImGui v1.92.9b. Đây là bước khác với CLI đã tự build và kiểm tra. Không chạy file bị cảnh báo.

CLI VN (chạy sau generate_ui/generate_branding ở trên) dùng root `/3ds/pueblo-vn`. Không dùng `--in` khi chỉ tái tạo texture sau khi installer đã áp font, vì đọc lại ROM sẽ phục hồi font gốc:

```bash
PUEBLO_VARIANT=vi python3 tools/make_tree.py external/CubeEvil4 . build/prep-vn-tree
cmake -S build/prep-vn-tree/port/puebloprep -B build/prep-vn4-cli -G Ninja -DCMAKE_BUILD_TYPE=Release -DPUEBLOPREP_VERSION=Beta6-VN.4
cmake --build build/prep-vn4-cli -j 6
# Tạo SD bằng install_game_data.py trước; xem docs/VN4.vi.md.
build/prep-vn4-cli/puebloprep-cli --out /PRIVATE/SD-VN4 --textures
```
