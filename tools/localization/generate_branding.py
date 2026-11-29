#!/usr/bin/env python3
"""Extend upstream's neutral, code-generated identity: V monogram and CTR VN banner."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    source = ROOT / 'tools/cia_assets.py'
    code = source.read_text(encoding='utf-8')
    replacements = [("'P', font=f", "'V', font=f", 2), ("'CTR', f2", "'CTR VN', f2", 1)]
    for old, new, count in replacements:
        if code.count(old) != count: raise SystemExit('Upstream identity renderer changed; inspect anchors')
        code = code.replace(old, new)
    anchor = 'def dark(w, h, scale=4):'
    if code.count(anchor) != 1: raise SystemExit('Upstream identity renderer changed')
    code = code.replace(anchor, 'OUT = VN_BRANDING_OUT\nSHOTS = VN_BRANDING_QA\n\n' + anchor)
    scope = dict(__file__=str(source), __name__='__main__',
                 VN_BRANDING_OUT=str(ROOT / 'build/vn-branding'), VN_BRANDING_QA=str(ROOT / 'build/qa/branding'))
    exec(compile(code, str(source), 'exec'), scope)


if __name__ == '__main__': main()
