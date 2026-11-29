#!/bin/bash
# Build only the native Windows console tools; no SDL or GUI dependencies.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../.." && pwd)
BASELINE=${1:?Give the clean case-sensitive beta6 baseline checkout}
DEST=${2:?Give an output directory}
mkdir -p "$DEST" "$REPO/build/windows-resources"
x86_64-w64-mingw32-windres -I "$REPO/tools/windows" "$REPO/tools/windows/utf8.rc" "$REPO/build/windows-resources/utf8.o"
for VARIANT in baseline vn; do
  if [ "$VARIANT" = baseline ]; then
    TREE=$BASELINE/build/prep-tree
    VERSION=v0.1.0-beta6
  else
    TREE=$REPO/build/prep-vn4-windows-tree
    PUEBLO_VARIANT=vi python3 "$REPO/tools/make_tree.py" "$REPO/external/CubeEvil4" "$REPO" "$TREE"
    VERSION=Beta6-VN.4
  fi
  BUILD=$REPO/build/windows-prep-$VARIANT
  cmake -S "$TREE/port/puebloprep" -B "$BUILD" -G Ninja \
    -DCMAKE_TOOLCHAIN_FILE="$REPO/tools/mingw-w64-x86_64.cmake" \
    -DCMAKE_BUILD_TYPE=Release -DPUEBLOPREP_VERSION="$VERSION" \
    -DCMAKE_EXE_LINKER_FLAGS="$REPO/build/windows-resources/utf8.o"
  cmake --build "$BUILD" -j 6
  cp "$BUILD/puebloprep-cli.exe" "$DEST/puebloprep-$VARIANT-cli.exe"
done
