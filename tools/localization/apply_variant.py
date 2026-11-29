#!/usr/bin/env python3
"""Deterministic VN engine overlay, called after upstream make_tree. Never touches the submodule."""
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]


def replace_once(path, old, new):
    text = path.read_text(encoding='utf-8')
    if text.count(old) != 1:
        raise SystemExit(f'{path}: expected one anchor {old!r}; upstream needs review')
    path.write_text(text.replace(old, new), encoding='utf-8')


def main():
    tree = Path(sys.argv[1]).resolve()
    if not (tree / 'port/whole/3ds/ui_bottom_3ds.cpp').is_file(): raise SystemExit('Not a PuebloCTR build tree')
    generated = ROOT / 'build/vn-ui_assets.h'
    if not generated.is_file(): raise SystemExit('Run tools/localization/generate_ui.py first')
    shutil.copy2(generated, tree / 'port/whole/3ds/ui_assets.h')
    for name in ('icon.png', 'banner.png', 'banner.wav'):
        branding = ROOT / 'build/vn-branding' / name
        if not branding.is_file(): raise SystemExit('Run tools/localization/generate_branding.py first')
        shutil.copy2(branding, tree / 'port/whole/3ds/cia' / name)
    changed = []
    # Data, saves, settings, logs, caches, preflight and Prep all share the same isolated root.
    for p in (tree / 'port').rglob('*'):
        if p.suffix not in ('.cpp', '.c', '.h', '.py', '.rsf', '.cmake', '.txt'): continue
        if not p.is_file(): continue
        try: text = p.read_text(encoding='utf-8')
        except UnicodeDecodeError: continue
        if '3ds/pueblo' in text:
            p.write_text(text.replace('3ds/pueblo', '3ds/pueblo-vn'), encoding='utf-8')
            changed.append(str(p.relative_to(tree)))
    ui = tree / 'port/whole/3ds/ui_bottom_3ds.cpp'
    replace_once(ui, '"it", "ja", "chs"}', '"it", "ja", "chs", "vi"}')
    replace_once(ui, 'kLangName[8]', 'kLangName[9]')
    replace_once(ui, 'UI_S_L_JA, UI_S_L_CHS}', 'UI_S_L_JA, UI_S_L_CHS, UI_S_L_VI}')
    replace_once(ui, 'v[12] > 7', 'v[12] > 8')
    replace_once(ui, 'const int lg = UI_LANG_EN;', 'const int lg = UI_LANG_VI;')
    setup = tree / 'port/whole/3ds/setup_3ds.cpp'
    replace_once(setup, 'kUiLangSteps = 8', 'kUiLangSteps = 9')
    # Default Vietnamese only for this separate application; existing language values keep their meaning.
    replace_once(setup, 'const int kDefaults[kRows] = {0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0}',
                 'const int kDefaults[kRows] = {0, 0, 0, 0, 0, 20, 0, 0, 0, 0, 0, 0, 8, 0, 0}')
    rsf = tree / 'port/whole/3ds/cia/PuebloCTR.rsf'
    replace_once(rsf, '0xF5043', '0xF5656')
    replace_once(rsf, '"CTR-H-PBLO"', '"CTR-H-PBVN"')
    replace_once(rsf, '"PuebloCTR"', '"PuebloVN"')
    (tree / 'vn-overlay-report.json').write_text(json.dumps({'data_root': '/3ds/pueblo-vn', 'path_files': changed}, indent=2) + '\n')
    print(f'VN overlay: {len(changed)} path files; Vietnamese language; fixed unique ID 0xF5656')


if __name__ == '__main__': main()
