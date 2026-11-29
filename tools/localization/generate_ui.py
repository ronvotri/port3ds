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
    anchor = '# --- the pieces of coverage '
    if code.count(anchor) != 1: raise SystemExit('Upstream renderer changed: inspect the injection point')
    injection = '''
LANGS.append('vi')
STRINGS = [(name, fname, size, spacing,
            ([texts] * (len(LANGS) - 1) if isinstance(texts, str) else texts[:len(LANGS)-1]) + [VN_TEXT[name]])
           for name, fname, size, spacing, texts in STRINGS]
STRINGS.append(('S_L_VI', SERIF, 10, 0, ['Tiếng Việt'] * len(LANGS)))
TEMPLATES = [(name, texts[:len(LANGS)-1] + [VN_TEXT[name]]) for name, texts in TEMPLATES]
'''
    code = code.replace(anchor, injection + '\n' + anchor)
    # The original generator's checks still run. All existing language indices stay unchanged.
    scope = {'__file__': str(source), '__name__': '__main__', 'VN_TEXT': trans}
    exec(compile(code, str(source), 'exec'), scope)


if __name__ == '__main__': main()
