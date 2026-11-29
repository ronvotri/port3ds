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
    replace_once(ui, 'kUiStr[lg][UI_S_FOOT], 160', 'kUiStr[lg][UI_VN_CREDIT], 160')
    mes = tree / 'port/whole/runtime/formats/formats_mes.cpp'
    replace_once(mes, 'using namespace re4fmt;', '''using namespace re4fmt;
#if defined(__3DS__) && defined(RE4_VN_TEXT)
extern "C" void re4_vn_mdt_register(void*, const unsigned char*, unsigned int, const char*);
#endif''')
    replace_once(mes, 'void convertMdt(Blob& b, const Part&)\n{', '''void convertMdt(Blob& b, const Part& part)
{
#if defined(__3DS__) && defined(RE4_VN_TEXT)
    re4_vn_mdt_register(b.data, b.data, b.size, part.name);
#endif''')
    main3ds = tree / 'port/whole/3ds/main_3ds.cpp'
    replace_once(main3ds, '    const char* v = lang == CFG_LANGUAGE_DE', '''    // French is the original European slot containing real event subtitles.
    // Keep an explicit pueblo.cfg language override; only select it when VN data is installed.
    if (FILE* vn = fopen("sdmc:/3ds/pueblo-vn/vn_text.bin", "rb")) {
        fclose(vn);
        setenv("RE4_GAME_LANGUAGE", "fra", 1);
        gLanguageFrom = "Vietnamese text data (French subtitle slot)";
        return;
    }
    const char* v = lang == CFG_LANGUAGE_DE''')
    setup = tree / 'port/whole/3ds/setup_3ds.cpp'
    ids = tree / 'src/game/id_sys.cpp'
    replace_once(ids, '#include "global.h"', '#include "global.h"\n#include "main.h"')
    replace_once(ids, 'void IdCalcVertex(ID_UNIT* u)\n{', '''void IdCalcVertex(ID_UNIT* u)
{
#if defined(__3DS__) && defined(RE4_VN_TEXT)
    // The original 14-line title textures shrink to unreadable ~7-pixel letters on a 3DS.
    // Enlarge only translated title labels; restore the source size after computing vertices.
    const float vnOriginalHeight = u->size_H;
    // Actual ID slots are animation IDs (e.g. 164), not TPL indices or texture owner 7.
    // The source menu rows are 20 units apart: 14 * 1.35 stays inside that spacing.
    if (pSys && pSys->language == 2 && u->classNo == IDC_TITLE_MENU &&
        u->size_H > 0 && u->size_H <= 14.01f) u->size_H *= 1.35f;
#endif''')
    replace_once(ids, '\n}\n\n// Mover 1: scale from curve 1', '''
#if defined(__3DS__) && defined(RE4_VN_TEXT)
    u->size_H = vnOriginalHeight;
#endif
}

// Mover 1: scale from curve 1''')
    prep = tree / 'port/puebloprep/puebloprep.cpp'
    replace_once(prep, 'void makeMovies(const std::string& data, const std::string& pueblo, const std::string& ffmpeg)',
                 'std::string gVnOpeningCard;\n\nvoid makeMovies(const std::string& data, const std::string& pueblo, const std::string& ffmpeg)')
    replace_once(prep, 'if (fileSize(mvd, &mvdBytes) && mvdBytes > 32 && fileSize(pcm, &pcmBytes) && pcmBytes > 0) {',
                 'if (!(std::string(name) == "opening" && !gVnOpeningCard.empty()) && fileSize(mvd, &mvdBytes) && mvdBytes > 32 && fileSize(pcm, &pcmBytes) && pcmBytes > 0) {')
    replace_once(prep, 'if (!run(shellQuoted(ffmpeg) + " -hide_banner -v error -y -i " + shellQuoted(src) + " -an -vf " + vf +', '''std::string vnInput = " -i " + shellQuoted(src), vnFilter = " -an -vf " + std::string(vf);
        if (std::string(name) == "opening" && !gVnOpeningCard.empty()) {
            vnInput += " -i " + shellQuoted(gVnOpeningCard);
            vnFilter = " -an -filter_complex " + shellQuoted(std::string("[0:v][1:v]overlay=0:0:enable='gte(t,70.0)',") + vf);
        }
        if (!run(shellQuoted(ffmpeg) + " -hide_banner -v error -y" + vnInput + vnFilter +''')
    replace_once(prep, '} else if (a == "--ffmpeg" && i + 1 < argc) {', '''} else if (a == "--opening-card" && i + 1 < argc) {
            gVnOpeningCard = argv[++i];
        } else if (a == "--ffmpeg" && i + 1 < argc) {''')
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
