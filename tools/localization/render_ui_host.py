#!/usr/bin/env python3
"""Render the actual CPU UI on a Linux host with stub platform types; this is not a console test."""
import argparse
from pathlib import Path
import subprocess
import tempfile

DRIVER = r'''
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include "ui_assets.h"
extern "C" {
volatile int re4_hud_lang = 1;
int re4_3ds_icons_progress() { return -1; } // No icon preparation running in the host sample.
extern volatile int re4_ui_lang_choice;
extern volatile int re4_ui_cheat_page;
void re4_ui_setup(unsigned short*, const int*, int, int);
void re4_ui_buttons(unsigned short*, int, int, int, const unsigned char (*)[2]);
void re4_ui_check(unsigned short*, int, const int*, int, int);
void re4_ui_disc(unsigned short*, int, int, const char*);
}
void save(const std::string& path, const std::vector<unsigned short>& fb) {
  FILE* f = fopen(path.c_str(), "wb"); if (!f) std::abort();
  fprintf(f, "P6\n320 240\n255\n");
  for (int y=0; y<240; ++y) for (int x=0; x<320; ++x) {
    unsigned short p = fb[x*240+239-y];
    unsigned char rgb[3] = {static_cast<unsigned char>(((p>>11)&31)*255/31),
                            static_cast<unsigned char>(((p>>5)&63)*255/63),
                            static_cast<unsigned char>((p&31)*255/31)};
    fwrite(rgb,1,3,f);
  }
  fclose(f);
}
int main(int argc, char** argv) {
  if(argc != 2) return 2;
  std::string root=argv[1];
  std::vector<unsigned short> fb(320*240);
  int v[19] = {0,0,0,0,0,1,0,0,0,0,0,0,8,0,0,0,0,20,20};
  for(int language: {1,8}) {
    re4_ui_lang_choice=language;
    v[12]=language;
    for(int tab=0;tab<3;++tab) {
      re4_ui_setup(fb.data(),v,-1,tab);
      save(root+"/lang"+std::to_string(language)+"-tab"+std::to_string(tab)+".ppm",fb);
    }
  }
  re4_ui_lang_choice=8;
  for(int page=0;page<3;++page) {
    re4_ui_cheat_page=page;
    re4_ui_setup(fb.data(),v,-1,0);
    save(root+"/vi-cheats"+std::to_string(page)+".ppm",fb);
  }
  for(int missing=0;missing<2;++missing) {
    re4_ui_disc(fb.data(),missing,0,"font/common_p.fnt");
    save(root+"/vi-file-error"+std::to_string(missing)+".ppm",fb);
  }
  unsigned char keys[24][2] = {};
  for(int page=0;page<4;++page) {
    re4_ui_buttons(fb.data(),page,-1,0,keys);
    save(root+"/vi-buttons"+std::to_string(page)+".ppm",fb);
  }
  int lines[] = {UI_C_H_NODATA | 0x10000,UI_C_NODATA1,UI_C_NODATA2,UI_C_PREP};
  re4_ui_check(fb.data(),UI_C_T_STOP,lines,4,UI_C_F_STOP);
  save(root+"/vi-start-check.ppm",fb);
}
'''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tree', type=Path, help='A generated VN build tree')
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    source = a.tree.resolve() / 'port/whole/3ds'
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='pueblo-ui-host-') as td:
        temp = Path(td)
        (temp / '3ds.h').write_text('#pragma once\n#include <cstdint>\nusing u8=uint8_t; using u16=uint16_t; using u32=uint32_t; using u64=uint64_t; using s8=int8_t; using s16=int16_t; using s32=int32_t;\nconstexpr u64 SYSCLOCK_ARM11=268123480; inline u64 svcGetSystemTick(){return 0;}\n')
        (temp / 're4_version.h').write_text('#pragma once\n#define RE4_3DS_VERSION "B7.1-VN.6-TEST"\n')
        (temp / 'driver.cpp').write_text(DRIVER)
        exe = temp / 'render'
        subprocess.run(['g++', '-std=c++17', '-O1', '-ffunction-sections', '-fdata-sections',
                        '-fsanitize=address,undefined', '-Wl,--gc-sections', '-I'+str(temp), '-I'+str(source),
                        str(temp / 'driver.cpp'), str(source / 'ui_bottom_3ds.cpp'), '-o', str(exe)], check=True)
        subprocess.run([str(exe), str(out)], check=True)
    from PIL import Image
    for path in out.glob('*.ppm'):
        with Image.open(path) as img: img.save(path.with_suffix('.png'))
        path.unlink()
    screens = [Image.open(out / f'lang8-tab{i}.png') for i in range(3)]
    montage = Image.new('RGB', (320*3, 240))
    for i, img in enumerate(screens): montage.paste(img, (320*i, 0))
    montage.save(out / 'vi-tabs-native.png')
    print('Rendered 16 real UI screens at 320x240; ASan/UBSan passed. Stub platform types; no gameplay, timing or hardware validation.')


if __name__ == '__main__': main()
