#!/usr/bin/env python3
"""Copy a closed game's memory card to a new path, never overwrite an existing save."""
import argparse
import hashlib
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('destination', type=Path)
    a = p.parse_args()
    if a.source.resolve() == a.destination.resolve(): raise SystemExit('Source and destination must differ')
    data = a.source.read_bytes()
    if not data: raise SystemExit('Empty source memory card')
    a.destination.parent.mkdir(parents=True, exist_ok=True)
    with a.destination.open('xb') as out: out.write(data)
    if a.destination.read_bytes() != data: raise SystemExit('Copy verification failed; retain the source')
    print('Copied without overwriting. SHA256:', hashlib.sha256(data).hexdigest())


if __name__ == '__main__': main()
