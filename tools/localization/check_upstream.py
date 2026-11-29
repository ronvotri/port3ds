#!/usr/bin/env python3
"""Check the newest published upstream release, including beta/prereleases, without changing the lock."""
import argparse
import json
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
API = 'https://api.github.com/repos/lonelyversemaker/PuebloCTR'


def get(path):
    req = urllib.request.Request(API + path, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'PuebloCTR-VN-update-check'})
    with urllib.request.urlopen(req, timeout=30) as response: return json.load(response)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path)
    a = p.parse_args()
    releases = [r for r in get('/releases?per_page=100') if not r['draft'] and r['published_at']]
    if not releases: raise SystemExit('No published upstream release')
    release = max(releases, key=lambda r: r['published_at'])
    ref = get('/git/ref/tags/' + urllib.parse.quote(release['tag_name'], safe=''))['object']
    while ref['type'] == 'tag': ref = get('/git/tags/' + ref['sha'])['object']
    if ref['type'] != 'commit': raise SystemExit('Release tag does not resolve to a commit')
    commit = ref['sha']
    root = get('/git/trees/' + commit)['tree']
    external = next(x for x in root if x['path'] == 'external')
    link = next(x for x in get('/git/trees/' + external['sha'])['tree'] if x['path'] == 'CubeEvil4')
    if link['mode'] != '160000': raise SystemExit('CubeEvil4 is no longer a submodule; inspect architecture')
    lock = json.loads((ROOT / 'localization/metadata/upstream-lock.json').read_text(encoding='utf-8'))
    result = dict(release=release['tag_name'], published_at=release['published_at'], prerelease=release['prerelease'],
                  commit=commit, submodules={'external/CubeEvil4': link['sha']}, url=release['html_url'],
                  changes={'release': release['tag_name'] != lock['release'], 'commit': commit != lock['commit'],
                           'submodule': link['sha'] != lock['submodules']['external/CubeEvil4']}, lock_modified=False)
    text = json.dumps(result, indent=2) + '\n'
    print(text)
    if a.out: a.out.write_text(text, encoding='utf-8')


if __name__ == '__main__': main()
