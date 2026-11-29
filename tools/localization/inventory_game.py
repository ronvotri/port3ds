#!/usr/bin/env python3
"""Read-only local MDT inventory and lossless block roundtrip. Does not claim Unicode decoding."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def english_block(data):
    if len(data) < 12: raise ValueError('short MDT')
    a, b = struct.unpack_from('>2I', data)
    if a == 6 and b == 0x1c:
        offsets = struct.unpack_from('>6I', data, 4)
        start = offsets[1]
        end = min((o for o in offsets if o > start), default=len(data))
    else:
        start, end = 0, len(data)
    if start + 8 > end: raise ValueError('MDT has no complete language block')
    _, count = struct.unpack_from('>2I', data, start)
    if count >= 0x2000 or start + 8 + count * 4 > end: raise ValueError('bad MDT count')
    offsets = list(struct.unpack_from(f'>{count}I', data, start + 8))
    if offsets and (offsets[0] < 8 + count * 4 or offsets != sorted(offsets) or start + offsets[-1] > end):
        raise ValueError('bad MDT message offsets')
    parts = [data[start + o:start + offsets[i + 1] if i + 1 < count else end] for i, o in enumerate(offsets)]
    # Include alignment bytes in the last message. Rebuild without canonicalizing any byte.
    rebuilt = data[start:start + (offsets[0] if offsets else end - start)] + b''.join(parts)
    if rebuilt != data[start:end]: raise ValueError('MDT roundtrip mismatch')
    return parts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path, help='Prepared data folder containing disc0 and disc1')
    p.add_argument('output', type=Path, help='Private directory outside the Git checkout')
    p.add_argument('--prep', type=Path, help='Optional source-built native PuebloPrep for faster yz2 decompression')
    a = p.parse_args()
    output = a.output.resolve()
    if output.is_relative_to(ROOT): raise SystemExit('Game-derived catalogs must stay outside the public checkout')
    sys.path[:0] = [str(ROOT / 'external/CubeEvil4/tools/motion'), str(ROOT / 'external/CubeEvil4/tools')]
    import archive
    output.mkdir(parents=True, exist_ok=True)
    rows, tables, failures = {}, [], []
    scanned = 0
    for disc in ('disc0', 'disc1'):
        root = a.data / disc / 'files'
        for path in sorted(root.rglob('*')):
            if path.suffix.lower() not in ('.das', '.drs', '.dat', '.evd'): continue
            rel = path.relative_to(root).as_posix()
            # English and common subscreen resources only; multilingual MDT chooses English block 1.
            names = rel.casefold().split('/')
            if names[0] == 'ss' and len(names) > 2 and names[1] not in ('eng', 'cmn', 'item'): continue
            try:
                arc = archive.Archive(str(path))
                entries = None
                if a.prep and path.suffix.lower() == '.das':
                    raw = path.read_bytes()
                    if archive.yz2.is_yz2(raw, archive.drs.TABLE_SIZE):
                        with tempfile.TemporaryDirectory(prefix='pueblo-mdt-') as temp:
                            body = Path(temp) / 'body.bin'
                            subprocess.run([str(a.prep), '--yz2', str(path), str(body)], check=True, capture_output=True)
                            entries = [(tag, payload, None) for tag, payload in archive.parse_body(body.read_bytes())]
                mdt_no = 0
                for index, (tag, data, label) in enumerate(entries if entries is not None else arc._load()):
                    if tag != 'MDT': continue
                    identity = label.strip() if label else f'MDT:{mdt_no}'
                    mdt_no += 1
                    try: messages = english_block(data)
                    except ValueError as e:
                        failures.append(dict(resource=f'{disc}/{rel}', entry=index, error=str(e)))
                        continue
                    tables.append(dict(resource=f'{disc}/{rel}', table=identity, entry=index, messages=len(messages), roundtrip='byte-identical'))
                    occurrences = Counter()
                    for number, message in enumerate(messages):
                        sha = hashlib.sha256(message).hexdigest()
                        identity_key = rel.casefold() + '|' + identity + '|' + sha
                        occurrences[identity_key] += 1
                        stable = 'mdt.' + hashlib.sha256(identity_key.encode()).hexdigest()[:24] + f'.{occurrences[identity_key]}'
                        origin = dict(disc=disc, resource=rel, table=identity, archive_entry=index, message_index=number)
                        if stable in rows:
                            rows[stable]['origins'].append(origin)
                            continue
                        rows[stable] = dict(id=stable, source_sha256=sha, source_encoding='GameCube glyph/control words; Unicode mapping pending',
                                            source_words_hex=message.hex(), origins=[origin], translation='', status='needs_encoding_review')
                scanned += 1
                if scanned % 40 == 0: print(f'{scanned} archives; {len(tables)} MDT tables; {len(rows)} unique records', flush=True)
            except Exception as e:
                failures.append(dict(resource=f'{disc}/{rel}', error=f'{type(e).__name__}: {e}'))
    catalog = dict(schema_version=1, encoding_verified=False, translated=0, records=list(rows.values()))
    (output / 'game-glyph-catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    summary = dict(archives_parsed=scanned, mdt_tables=len(tables), unique_records=len(rows), encoding_verified=False,
                   translated=0, tables=tables, skipped_or_unparsed=failures)
    (output / 'inventory-report.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in summary.items() if k not in ('tables', 'skipped_or_unparsed')}), flush=True)
    print(f'{len(failures)} skipped/unparsed entries. Coverage is incomplete until these are reviewed.', flush=True)


if __name__ == '__main__': main()
