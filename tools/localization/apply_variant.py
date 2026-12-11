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
    # Hide the build/status row in every bottom-screen view; diagnostics retain build identity.
    ui_source = ui.read_text(encoding='utf-8')
    start = ui_source.index('void versionText(u16* fb, int right, int base, u16 c)\n{')
    end = ui_source.index('\n}\n', start) + 3
    original_version = ui_source[start:end]
    if 'RE4_3DS_VERSION' not in original_version:
        raise SystemExit('Version renderer changed upstream; inspect before hiding it')
    replace_once(ui, original_version,
                 'void versionText(u16*, int, int, u16)\n{\n    // No game status/version label in player-facing UI.\n}\n')
    replace_once(ui, '"it", "ja", "chs"}', '"it", "ja", "chs", "vi"}')
    replace_once(ui, 'kLangName[8]', 'kLangName[9]')
    replace_once(ui, 'UI_S_L_JA, UI_S_L_CHS}', 'UI_S_L_JA, UI_S_L_CHS, UI_S_L_VI}')
    replace_once(ui, 'v[12] > 7', 'v[12] > 8')
    replace_once(ui, 'extern "C" void re4_ui_check(unsigned short* fb, int title, const int* lines, int n, int foot)\n{\n    gradient(fb);\n    re4_ui_clip(0, 0, 320, 240);\n    const int lg = UI_LANG_EN;', 'extern "C" void re4_ui_check(unsigned short* fb, int title, const int* lines, int n, int foot)\n{\n    gradient(fb);\n    re4_ui_clip(0, 0, 320, 240);\n    const int lg = UI_LANG_VI;')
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
    const float vnOriginalWidth = u->size_W;
    // Actual ID slots are animation IDs (e.g. 164), not TPL indices or texture owner 7.
    // The draw callback increases row spacing from 20 to 30 units.
    if (pSys && pSys->language == 4 && u->classNo == IDC_TITLE_MENU &&
        u->size_H > 0 && u->size_H <= 14.01f) {u->size_H *= 1.5f;u->size_W *= 1.5f;}
#endif''')
    replace_once(ids, '\n}\n\n// Mover 1: scale from curve 1', '''
#if defined(__3DS__) && defined(RE4_VN_TEXT)
    u->size_H = vnOriginalHeight;
    u->size_W = vnOriginalWidth;
#endif
}

// Mover 1: scale from curve 1''')
    replace_once(ids, 'void IdGeneralTrans(ID_UNIT* u)\n{', '''void IdGeneralTrans(ID_UNIT* u)
{
#if defined(__3DS__) && defined(RE4_VN_TEXT)
    if (pSys && pSys->language == 4 && u->classNo == IDC_TITLE_MENU &&
        u->type != 1 && u->size_H > 0 && u->size_H <= 14.01f) {
        u->be_flag &= ~0x10;
        // The layout has one always-visible normal label and one selected label per row.
        // Draw exactly one, retaining the real cursor through the original visible flag.
        if ((u->markNo & 1) == 0) {
            ID_UNIT* selected = IdSys.unitPtr((u8)(u->markNo - 1), IDC_TITLE_MENU);
            if (selected && (selected->be_flag & 8)) return;
        }
        GXColor noFog = {0,0,0,0};
        GXSetFog(0, 0.0f, 0.0f, ZNEAR, ZFAR, noFog);
        ID_UNIT label = *u;
        label.mat[1][3] = -78.0f + (u->mat[1][3] + 78.0f) * 1.5f;
        if ((u->vtxType & 15) == 1) label.mat[0][3] = -u->size_W * 0.75f;
        const float vnX=label.mat[0][3], vnY=label.mat[1][3];
        label.blend_type = 0;
        label.tex_flag &= ~1;
        label.col[0] = label.col[1] = label.col[2] = 0;
        label.col[3] = 255;
        const float offsets[4][2] = {{-1.6f,0},{1.6f,0},{0,-1.6f},{0,1.6f}};
        for (int i=0;i<4;i++) {
            label.mat[0][3] = vnX + offsets[i][0];
            label.mat[1][3] = vnY + offsets[i][1];
            IdCommonTrans(&label);
        }
        label.mat[0][3] = vnX;label.mat[1][3] = vnY;
        label.col[0] = 255;
        label.col[1] = (u->markNo & 1) ? 220 : 255;
        label.col[2] = (u->markNo & 1) ? 100 : 255;
        IdCommonTrans(&label);
        LightMgr.setFog();
        return;
    }
#endif''')
    prep = tree / 'port/puebloprep/puebloprep.cpp'
    idtex = tree / 'src/game/id_tex.cpp'
    replace_once(idtex, '#include "gx.h"', '#include "gx.h"\n#include "global.h"\n#include "main.h"')
    replace_once(idtex, '    GXLoadTexObj(tex, 0);', '''#if defined(__3DS__) && defined(RE4_VN_TEXT)
    const bool vnTitleLabel = pSys && pSys->language == 4 && StaFlagChk(pG, STA_TITLE) &&
        (id == 164 || id == 165 || id == 189 || id == 223 || id == 161 ||
         id == 162 || id == 170 || id == 187 || id == 188);
    if (vnTitleLabel) {
        // Keep the original texture object intact: only this title-label draw uses point sampling.
        GXTexObj sharp = *tex;
        GXInitTexObjLOD(&sharp, 0, 0, 0.0f, 0.0f, 0.0f, 0, 0, 0);
        GXLoadTexObj(&sharp, 0);
    } else
#endif
    GXLoadTexObj(tex, 0);''')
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
    replace_once(setup, 'const int kDefaults[kRows] = {0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 20, 20}',
                 'const int kDefaults[kRows] = {0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 8, 0, 0, 0, 0, 20, 20}')
    rsf = tree / 'port/whole/3ds/cia/PuebloCTR.rsf'
    replace_once(rsf, '0xF5043', '0xF5656')
    replace_once(rsf, '"CTR-H-PBLO"', '"CTR-H-PBVN"')
    replace_once(rsf, '"PuebloCTR"', '"PuebloVN"')
    (tree / 'vn-overlay-report.json').write_text(json.dumps({'data_root': '/3ds/pueblo-vn', 'path_files': changed}, indent=2) + '\n')
    print(f'VN overlay: {len(changed)} path files; Vietnamese language; fixed unique ID 0xF5656')


if __name__ == '__main__': main()
