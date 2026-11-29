#!/usr/bin/env python3
"""Copy an upstream prepared SD folder into a fresh, isolated VN SD folder. Local only."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    source, target = a.baseline.resolve(), a.output.resolve()
    if target.exists(): raise SystemExit('Output already exists; refusing to overwrite data or saves')
    if target.is_relative_to(source) or source.is_relative_to(target): raise SystemExit('Source and output must be separate trees')
    root = source / '3ds/pueblo'
    pair = []
    for disc in range(2):
        boot = root / f'data/disc{disc}/sys/boot.bin'
        d = boot.read_bytes()
        if len(d) < 0x20 or d[6] != disc or d[0x1c:0x20] != bytes.fromhex('c2339f3d'):
            raise SystemExit(f'Invalid GameCube boot header: {boot}')
        pair.append((d[:6], d[7]))
    if pair[0] != pair[1]: raise SystemExit('Discs have different game IDs/revisions')
    for name in ['textures.pak', 'textures.pre']:
        if not (root / name).is_file(): raise SystemExit(f'Missing {name}')
    if any(x.is_symlink() for x in root.rglob('*')): raise SystemExit('Source must not contain symlinks')
    if (root / 'saves').exists(): raise SystemExit('Source includes saves; copy saves separately with copy_save.py')
    target.mkdir(parents=True)
    destination = target / '3ds/pueblo-vn'
    try:
        shutil.copytree(root, destination)
        records = []
        for path in sorted(root.rglob('*')):
            if not path.is_file(): continue
            rel = path.relative_to(root)
            with path.open('rb') as f: before = hashlib.file_digest(f, 'sha256').hexdigest()
            with (destination / rel).open('rb') as f: after = hashlib.file_digest(f, 'sha256').hexdigest()
            if before != after: raise ValueError(f'Copy mismatch: {rel}')
            records.append(dict(file=rel.as_posix(), size=path.stat().st_size, sha256=after))
        (target / 'LOCAL-DATA-MANIFEST.json').write_text(json.dumps(dict(game_id=pair[0][0].decode(), revision=pair[0][1], files=records), indent=2) + '\n')
        print(f'Copied and SHA256-verified {len(records)} files to {destination}; source untouched')
    except Exception:
        # Keep an incomplete output for diagnosis; never delete user data automatically.
        (target / 'INCOMPLETE.txt').write_text('Preparation failed. Do not install this folder. See command output.\n')
        raise


if __name__ == '__main__': main()
