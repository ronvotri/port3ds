#!/usr/bin/env python3
"""Check binary structure and title identity; this does not prove the game runs."""
import argparse
import hashlib
import json
from pathlib import Path
import struct


def aligned(n): return (n + 63) & ~63


def inspect(path, expected):
    d = path.read_bytes()
    result = dict(file=path.name, size=len(d), sha256=hashlib.sha256(d).hexdigest())
    if path.suffix == '.3dsx':
        if d[:4] != b'3DSX' or len(d) < 32: raise ValueError('Invalid 3DSX header')
        header = struct.unpack_from('<H', d, 4)[0]
        if header < 32 or header >= len(d): raise ValueError('Invalid 3DSX header size')
        result.update(format='3DSX', header_size=header)
    elif path.suffix == '.cia':
        if len(d) < 0x2020: raise ValueError('Truncated CIA')
        header, = struct.unpack_from('<I', d)
        cert, ticket, tmd, meta = struct.unpack_from('<4I', d, 8)
        content_size, = struct.unpack_from('<Q', d, 24)
        content = aligned(aligned(aligned(aligned(header) + cert) + ticket) + tmd)
        if content + content_size > len(d): raise ValueError('Truncated CIA content')
        if d[content+0x100:content+0x104] != b'NCCH': raise ValueError('Missing NCCH header')
        program, = struct.unpack_from('<Q', d, content + 0x118)
        if expected and program != int(expected, 16): raise ValueError(f'Wrong title ID {program:016X}')
        result.update(format='CIA/NCCH', title_id=f'{program:016X}', content_size=content_size)
    else: raise ValueError('Expected .cia or .3dsx')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('files', type=Path, nargs='+')
    p.add_argument('--title-id', default='000400000F565600')
    p.add_argument('--out', type=Path)
    a = p.parse_args()
    results = [inspect(f, a.title_id) for f in a.files]
    text = json.dumps({'artifacts': results, 'runtime_tested': False}, indent=2) + '\n'
    print(text)
    if a.out: a.out.write_text(text, encoding='utf-8')


if __name__ == '__main__': main()
