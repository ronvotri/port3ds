#!/usr/bin/env python3
"""Stable-ID catalogs for PuebloCTR UI. No asset-generator execution during extraction."""
import argparse
import ast
from collections import Counter
import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / 'localization/vi/ui.json'
TOKENS = re.compile(r'\{\d+\}|%(?:\d+\$)?[-+0 #]*\d*(?:\.\d+)?[diuoxXfFeEgGcs]|<[^>]+>|\\[nrt]')


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def source_rows(root=ROOT):
    tree = ast.parse((root / 'tools/ui_assets.py').read_text(encoding='utf-8'))
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            name = node.targets[0]
            if isinstance(name, ast.Name) and name.id in ('SERIF', 'SERIF_B', 'SERIF_R', 'SC', 'STRINGS', 'TEMPLATES'):
                # Only constants, lists, addition and repetition used by upstream's tables.
                def read(n):
                    if isinstance(n, ast.Constant): return n.value
                    if isinstance(n, ast.Name): return values[n.id]
                    if isinstance(n, ast.Dict): return {read(k): read(v) for k, v in zip(n.keys, n.values)}
                    if isinstance(n, ast.Subscript): return read(n.value)[read(n.slice)]
                    if isinstance(n, (ast.List, ast.Tuple)): return [read(x) for x in n.elts]
                    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add): return read(n.left) + read(n.right)
                    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult): return read(n.left) * read(n.right)
                    raise ValueError(f'Unsupported upstream catalog expression: {ast.dump(n)}')
                values[name.id] = read(node.value)
    rows = []
    for kind, table in (('string', values['STRINGS']), ('template', values['TEMPLATES'])):
        for row in table:
            key, texts = row[0], row[-1]
            text = texts if isinstance(texts, str) else texts[0]
            rows.append(dict(id=f'ui.{key}', resource='tools/ui_assets.py', key=key, kind=kind,
                             source_language='en', source=text, source_sha256=digest(text),
                             translation='', status='untranslated', context='bottom screen; ' + key,
                             font=row[1] if kind == 'string' else values['SERIF_R'],
                             font_size=row[2] if kind == 'string' else 10,
                             spacing=row[3] if kind == 'string' else 0))
    if len({r['id'] for r in rows}) != len(rows): raise ValueError('Duplicate upstream UI IDs')
    return rows


def merge(old, new):
    previous = {r['id']: r for r in old}
    merged, report = [], dict(new=[], changed=[], removed=[], retained=[])
    for fresh in new:
        row = copy.deepcopy(fresh)
        before = previous.pop(row['id'], None)
        if before is None:
            report['new'].append(row['id'])
        else:
            for key in ('translation', 'status', 'review_notes', 'reviewer', 'history'):
                if key in before: row[key] = copy.deepcopy(before[key])
            if row['status'] == 'obsolete':
                row['status'] = before.get('previous_status', 'needs_review')
            if before['source_sha256'] != row['source_sha256']:
                row.setdefault('history', []).append(before)
                row['status'] = 'needs_review'
                report['changed'].append(row['id'])
            else:
                report['retained'].append(row['id'])
        merged.append(row)
    # Keep removed entries and their translations; never discard reviewed work.
    for row in previous.values():
        row = copy.deepcopy(row)
        row.setdefault('previous_status', row['status'])
        row['status'] = 'obsolete'
        merged.append(row)
        report['removed'].append(row['id'])
    return merged, report


def validate(rows):
    errors, ids = [], set()
    for r in rows:
        key = r['id']
        if key in ids: errors.append(f'{key}: duplicate ID')
        ids.add(key)
        if digest(r['source']) != r['source_sha256']: errors.append(f'{key}: source hash mismatch')
        if r['status'] not in ('untranslated', 'translated', 'reviewed', 'needs_review', 'obsolete'):
            errors.append(f'{key}: unknown status')
        t = r['translation']
        if t:
            if unicodedata.normalize('NFC', t) != t: errors.append(f'{key}: translation must be NFC')
            if '\ufffd' in t or '\x00' in t: errors.append(f'{key}: invalid character')
            if Counter(TOKENS.findall(r['source'])) != Counter(TOKENS.findall(t)):
                errors.append(f'{key}: placeholder/tag mismatch')
        elif r['status'] in ('translated', 'reviewed'): errors.append(f'{key}: empty translation')
    active = {r['id']: r for r in rows if r['status'] != 'obsolete'}
    for r in source_rows():
        if r['id'] not in active: errors.append(f"{r['id']}: missing from catalog")
        elif active[r['id']]['source_sha256'] != r['source_sha256']: errors.append(f"{r['id']}: upstream changed; sync first")
    return errors


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['extract', 'sync', 'validate', 'report'])
    parser.add_argument('--catalog', type=Path, default=CATALOG)
    args = parser.parse_args()
    if args.command in ('extract', 'sync'):
        old = json.loads(args.catalog.read_text(encoding='utf-8'))['strings'] if args.catalog.exists() else []
        rows, report = merge(old, source_rows())
        lock = ROOT / 'localization/metadata/upstream-lock.json'
        sha = json.loads(lock.read_text(encoding='utf-8'))['commit'] if lock.exists() else subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        write(args.catalog, dict(schema_version=1, upstream_commit=sha, strings=rows))
        write(ROOT / 'localization/metadata/ui-update-report.json', report)
        print(json.dumps({k: len(v) for k, v in report.items()}))
    else:
        rows = json.loads(args.catalog.read_text(encoding='utf-8'))['strings']
        errors = validate(rows)
        counts = Counter(r['status'] for r in rows)
        print(json.dumps(dict(total=len(rows), status=counts, errors=errors), ensure_ascii=False, indent=2))
        if errors: raise SystemExit(1)


if __name__ == '__main__': main()
