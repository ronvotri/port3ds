#!/usr/bin/env python3
"""Build a portable Windows kit from trusted runtime ZIP and source-built Prep tools; never include ROMs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def package(output, downloads, game):
    if output.exists():raise ValueError('Use a fresh kit folder')
    config=json.loads((ROOT/'tools/windows/dependencies.json').read_text())
    validation=json.loads((ROOT/'localization/metadata/vn6-validation.json').read_text())
    if (game/'COMMIT.txt').read_text().strip()!=validation['build_commit']:
        raise ValueError('Game build does not match the current VN release')
    for entry in validation['artifacts']:
        if sha(game/entry['file'])!=entry['sha256']:raise ValueError('Game artifact SHA mismatch: '+entry['file'])
    runtime=downloads/'python-3.12.10-embed-amd64.zip'
    if sha(runtime)!=config['python']['sha256']:raise ValueError('Python archive SHA mismatch')
    output.mkdir(parents=True)
    def copy(source,relative):
        dest=output/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
    with zipfile.ZipFile(runtime) as z:
        for member in z.infolist():
            target=(output/'_internal/python'/member.filename).resolve()
            if not target.is_relative_to((output/'_internal/python').resolve()):raise ValueError('Runtime ZIP path')
            z.extract(member,output/'_internal/python')
    (output/'_internal/python/python312._pth').write_text('python312.zip\n.\n../../tools/localization\n../../tools/windows\n',encoding='utf-8')
    for name in ['compile_game.py','copy_save.py','import_switch.py','install_game_data.py','prepare_sd.py','re4_text.py','verify_artifacts.py']:
        copy(ROOT/'tools/localization'/name,'tools/localization/'+name)
    for name in ['one_click.py','dependencies.json']:copy(ROOT/'tools/windows'/name,'tools/windows/'+name)
    (output/'TAO-SD-VIET-HOA.cmd').write_bytes((ROOT/'tools/windows/TAO-SD-VIET-HOA.cmd').read_text().replace('\n','\r\n').encode('utf-8'))
    for name in ['puebloprep-baseline-cli.exe','puebloprep-vn-cli.exe']:copy(downloads/name,'tools/windows/'+name)
    for name in ['PuebloCTR-VN.cia','PuebloCTR-VN.3dsx','COMMIT.txt','artifact-report.json','SHA256SUMS.txt']:copy(game/name,'game/'+name)
    for name in ['vi/game.json','fonts/common-p-vn.patch.json','textures/menu-vn.patch.json','movies/opening-card-vn.png','metadata/upstream-lock.json','metadata/vn4-coverage.json','metadata/vn4-validation.json','metadata/vn6-validation.json']:copy(ROOT/'localization'/name,'localization/'+name)
    for name in ['LICENSE','THIRD-PARTY.md']:copy(ROOT/name,name)
    for f in (ROOT/'licenses').rglob('*'):
        if f.is_file():copy(f,Path('licenses')/f.relative_to(ROOT/'licenses'))
    (output/'HUONG-DAN.txt').write_text((ROOT/'tools/windows/HUONG-DAN.txt').read_text(encoding='utf-8'),encoding='utf-8-sig')
    (output/'LOG-CAP-NHAT.txt').write_text((ROOT/'tools/windows/LOG-CAP-NHAT.txt').read_text(encoding='utf-8'),encoding='utf-8-sig')
    (output/'ROMS').mkdir();(output/'ROMS/BO-HAI-ROM-VAO-DAY.txt').write_text('Bỏ đúng 2 ROM Resident Evil 4 GameCube Europe G4BP08 revision 0 vào đây.\nĐủ Disc 1 + Disc 2; nhận .rvz (Zstd/None), .iso, .gcm. Không cần đổi tên.\nQuay ra ngoài và bấm TAO-SD-VIET-HOA.cmd.\n',encoding='utf-8-sig')
    files=[dict(file=f.relative_to(output).as_posix(),size=f.stat().st_size,sha256=sha(f)) for f in sorted(output.rglob('*')) if f.is_file()]
    manifest=dict(game_version=validation['version'],upstream_release=validation['upstream_release'],build_commit=(game/'COMMIT.txt').read_text().strip(),kit_source_commit=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),platform='Windows 10 1903+ / 11 x64',first_run_internet_for_ffmpeg=True,files=files)
    (output/'KIT-MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--downloads',type=Path,required=True);p.add_argument('--game',type=Path,required=True)
    a=p.parse_args();m=package(a.output,a.downloads,a.game);print(f'Created kit: {len(m["files"])} verified files, no ROM/game archives, first-run FFmpeg download.')


if __name__=='__main__':main()
