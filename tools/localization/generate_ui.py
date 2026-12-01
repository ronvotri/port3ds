#!/usr/bin/env python3
"""Use upstream's bitmap renderer with an external Vietnamese catalog."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from catalog import validate


def main():
    rows = json.loads((ROOT / 'localization/vi/ui.json').read_text(encoding='utf-8'))['strings']
    errors = validate(rows)
    if errors: raise SystemExit('\n'.join(errors))
    trans = {r['key']: r['translation'] or r['source'] for r in rows if r['status'] != 'obsolete'}
    source = ROOT / 'tools/ui_assets.py'
    code = source.read_text(encoding='utf-8')
    out = ROOT / 'build/vn-ui_assets.h'
    out.parent.mkdir(parents=True, exist_ok=True)
    out_anchor = "OUT = os.path.join(ROOT, 'overlay/port/whole/3ds/ui_assets.h')"
    if code.count(out_anchor) != 1: raise SystemExit('Upstream output path changed')
    code = code.replace(out_anchor, 'OUT = VN_OUT')
    anchor = '# --- the pieces of coverage '
    if code.count(anchor) != 1: raise SystemExit('Upstream renderer changed: inspect the injection point')
    injection = '''
LANGS.append('vi')
STRINGS = [(name, fname, size, spacing,
            ([texts] * (len(LANGS) - 1) if isinstance(texts, str) else texts[:len(LANGS)-1]) + [VN_TEXT[name]])
           for name, fname, size, spacing, texts in STRINGS]
STRINGS.append(('S_L_VI', SERIF, 10, 0, ['Tiếng Việt'] * len(LANGS)))
STRINGS.append(('VN_CREDIT', SERIF_R, 10, 0, ['Việt hóa bởi Votri Valley'] * len(LANGS)))
TEMPLATES = [(name, texts[:len(LANGS)-1] + [VN_TEXT[name]]) for name, texts in TEMPLATES]
'''
    code = code.replace(anchor, injection + '\n' + anchor)
    # The original generator's checks still run. All existing language indices stay unchanged.
    scope = {'__file__': str(source), '__name__': '__main__', 'VN_TEXT': trans, 'VN_OUT': str(out)}
    exec(compile(code, str(source), 'exec'), scope)
    from PIL import Image, ImageDraw, ImageFont
    qa = ROOT / 'build/qa'
    qa.mkdir(parents=True, exist_ok=True)
    idx = scope['LANGS'].index('vi')
    entries = list(scope['str_idx'].items())
    problems = []
    row_labels = {'S_HEALTH', 'S_AMMO', 'S_ONEHIT', 'S_QTE', 'S_MONEY', 'S_SHOPWEP',
                  'S_GYRO', 'S_GYRO_H', 'S_GYRO_V', 'S_LEONHP', 'S_ASHLEYHP',
                  'S_FPS', 'S_STICK', 'S_BUTTONS', 'S_DEADZONE', 'S_TOPHUD', 'S_UILANG'}
    for page in range((len(entries) + 49) // 50):
        sample = entries[page * 50:(page + 1) * 50]
        canvas = Image.new('RGB', (460, 32 + len(sample) * 24), '#171315')
        draw = ImageDraw.Draw(canvas)
        draw.text((5, 5), 'Offline glyph samples - native size - not gameplay', fill='white')
        for i, (name, indices) in enumerate(sample):
            w, h, ox, oy, adv, data = scope['pieces'][indices[idx]]
            y = 45 + i * 24
            draw.text((5, y - 10), name, fill='#a0a0a0')
            if w and h:
                mask = Image.frombytes('L', (w, h), data)
                canvas.paste('#e2dacc', (145 + ox, y + oy), mask)
            limit = 204 if name in row_labels else 50 if name.startswith('WN_') else 288 if name.startswith('C_') else 304
            if name.startswith('S_TAB_'): limit = 96
            if adv > limit: problems.append({'key': name, 'advance': adv, 'limit': limit})
        canvas.save(qa / f'ui-vi-{page + 1}.png')
    (qa / 'layout-report.json').write_text(json.dumps({'overflows': problems, 'scope': 'Known horizontal boxes; vertical placement and live screens require hardware QA'}, indent=2) + '\n')
    if problems: raise SystemExit('Vietnamese strings exceed known boxes: ' + repr(problems))


if __name__ == '__main__': main()
