#!/bin/bash
# Run in the official build image, after generate_ui.py on a Linux host with fonts/Pillow/numpy.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PUEBLO_VARIANT=vi
export PUEBLO_CLANG_EXTRA="${PUEBLO_CLANG_EXTRA:-} -DRE4_VN_TEXT=1"
VERSION=${1:-Beta6-VN.5-TEST}
if [ "${#VERSION}" -gt 17 ]; then echo 'Version label exceeds the 17-character screen field'; exit 2; fi
mkdir -p dist
python3 tools/localization/compile_game.py localization/vi/game.json --font-patch localization/fonts/common-p-vn.patch.json --out dist/vn_text.bin --report dist/game-text-report.json
python3 -c 'import json; assert not json.load(open("dist/game-text-report.json"))["rejected"], "Unsafe messages rejected; build stopped"'
cp localization/fonts/common-p-vn.patch.json dist/
cp localization/textures/menu-vn.patch.json dist/
bash tools/build.sh --release --version "$VERSION" --jobs "${JOBS:-8}"
O=build/tree/port/build/3ds-release
C=build/tree/port/whole/3ds/cia
bannertool makebanner -i "$C/banner.png" -a "$C/banner.wav" -o "$O/banner.bnr"
bannertool makesmdh -s "PuebloCTR VN" -l "Votri Valley - Vietnamese test, $VERSION" -p "PuebloCTR / Votri Valley" -i "$C/icon.png" -o "$O/icon.smdh"
CIA_STAGE=$(mktemp -d "$O/vn-cia.XXXXXX")
makerom -f cia -o "$CIA_STAGE/PuebloCTR-VN.cia" -elf "$O/re4.elf" -rsf "$C/PuebloCTR.rsf" -icon "$O/icon.smdh" -banner "$O/banner.bnr" -target t
mv "$CIA_STAGE/PuebloCTR-VN.cia" "$O/PuebloCTR-VN.cia"
rmdir "$CIA_STAGE"
/opt/devkitpro/tools/bin/3dsxtool "$O/re4.elf" "$O/PuebloCTR-VN.3dsx" --smdh="$O/icon.smdh"
mkdir -p dist
cp "$O/PuebloCTR-VN.cia" "$O/PuebloCTR-VN.3dsx" dist/
(cd dist && sha256sum PuebloCTR-VN.cia PuebloCTR-VN.3dsx vn_text.bin common-p-vn.patch.json menu-vn.patch.json > SHA256SUMS.txt)
