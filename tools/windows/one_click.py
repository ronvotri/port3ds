#!/usr/bin/env python3
"""Native Windows one-click SD preparation. Never modifies input ROMs or an existing output."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import time
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/localization'))


class PreparationError(Exception):
    pass


def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read_disc(path):
    """RVZ embeds the original 0x80-byte GC boot header at 0x48+0x10."""
    with Path(path).open('rb') as stream:
        header = stream.read(0x100)
        if header[:4] == b'RVZ\x01':
            if len(header) < 0x48 + 0x90:
                raise PreparationError(f'ROM RVZ bi cat: {path.name}')
            h2size = struct.unpack_from('>I', header, 12)[0]
            disc_type, compression = struct.unpack_from('>II', header, 0x48)
            if not 0xDC <= h2size <= 0x10000 or disc_type != 1 or compression not in (0, 5):
                raise PreparationError('RVZ phai la GameCube, nen None hoac Zstandard (Zstd).')
            header = header[0x58:0xD8]
        if len(header) < 0x20 or header[0x1C:0x20] != bytes.fromhex('c2339f3d'):
            raise PreparationError(f'Khong phai ROM GameCube hop le: {path.name}')
        if header[:6] != b'G4BP08' or header[7] != 0 or header[6] not in (0, 1):
            raise PreparationError('Can Resident Evil 4 GameCube Europe G4BP08 revision 0, du Disc 1 va Disc 2.')
        return header[6]


def find_pair(root):
    folders = [root / 'ROMS', root]
    paths = [p for folder in folders if folder.is_dir() for p in folder.iterdir()
             if p.is_file() and p.suffix.casefold() in ('.rvz', '.iso', '.gcm')]
    if len(paths) != 2:
        raise PreparationError(f'Tim thay {len(paths)} ROM. Hay bo dung 2 ROM vao thu muc ROMS (khong can doi ten).')
    discs = {}
    for path in paths:
        number = read_disc(path)
        if number in discs:
            raise PreparationError(f'Ca hai tep deu la Disc {number + 1}; can 1 tep moi dia.')
        discs[number] = path
    return [discs[0], discs[1]]


def verify_kit(root):
    manifest = json.loads((root / 'KIT-MANIFEST.json').read_text(encoding='utf-8'))
    for entry in manifest['files']:
        relative = Path(entry['file'])
        if relative.is_absolute() or '..' in relative.parts:
            raise PreparationError('KIT-MANIFEST khong hop le.')
        path = root / relative
        if not path.is_file() or sha256(path) != entry['sha256']:
            raise PreparationError(f'Goi bi thieu hoac thay doi tep {relative}. Hay giai nen lai ZIP day du.')
    return manifest


def run(command, cwd, log):
    # Arguments stay separate; ROM names never become shell commands here.
    log.write('\nCOMMAND: ' + subprocess.list2cmdline([str(x) for x in command]) + '\n')
    log.flush()
    with subprocess.Popen([str(x) for x in command], cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding='utf-8', errors='replace') as process:
        for line in process.stdout:
            print(line.rstrip(), flush=True)
            log.write(line)
            log.flush()
        if process.wait():
            raise PreparationError('Cong cu bao loi; da dung. Xem log, khong chep du lieu dang tao vao the.')


def ensure_ffmpeg(root, log):
    config = json.loads((root / 'tools/windows/dependencies.json').read_text())['ffmpeg']
    cache = root / '_cache/ffmpeg'
    executable = cache / 'ffmpeg.exe'
    stamp = cache / 'VERIFIED.json'
    if executable.is_file() and stamp.is_file():
        data = json.loads(stamp.read_text())
        if data.get('archive_sha256') == config['sha256'] and data.get('exe_sha256') == sha256(executable):
            return executable
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / 'ffmpeg-download.zip'
    if not archive.exists() or sha256(archive) != config['sha256']:
        print('Lan dau: tu tai cong cu xu ly phim FFmpeg (~110 MB). Can Internet.', flush=True)
        request = urllib.request.Request(config['url'], headers={'User-Agent': 'VotriValley-RE4-Windows/1'})
        with urllib.request.urlopen(request, timeout=90) as response, archive.open('wb') as output:
            length = int(response.headers.get('Content-Length', 0));done = 0;shown = -1
            while block := response.read(1024 * 1024):
                output.write(block);done += len(block)
                progress = done * 100 // length if length else done // (1024 * 1024)
                if progress // 10 != shown // 10:
                    print(f'Tai FFmpeg: {progress}' + ('%' if length else ' MB'), flush=True);shown = progress
        if sha256(archive) != config['sha256']:
            raise PreparationError('SHA256 FFmpeg khong khop. Da dung, chua chay tep vua tai.')
    with zipfile.ZipFile(archive) as bundle:
        members = [i for i in bundle.infolist() if i.filename.endswith('/bin/ffmpeg.exe')]
        if len(members) != 1 or members[0].file_size > 200 * 1024 * 1024:
            raise PreparationError('Goi FFmpeg khong dung cau truc.')
        with bundle.open(members[0]) as source, executable.open('wb') as output:
            shutil.copyfileobj(source, output)
        for name in bundle.namelist():
            if Path(name).name.lower() in ('license', 'license.txt', 'readme.txt'):
                (cache / Path(name).name).write_bytes(bundle.read(name))
    stamp.write_text(json.dumps(dict(archive_sha256=config['sha256'], exe_sha256=sha256(executable)), indent=2))
    log.write('FFmpeg verified archive: ' + config['sha256'] + '\n')
    return executable


def finalize_manifest(output, build):
    path = output / 'LOCAL-DATA-MANIFEST.json'
    data = json.loads(path.read_text())
    root = output / '3ds/pueblo-vn'
    for entry in data['files']:
        actual = root / entry['file']
        if entry['file'] in ('textures.pak', 'textures.pre', 'movie/opening.mvd', 'movie/opening.pcm'):
            entry.update(size=actual.stat().st_size, sha256=sha256(actual))
        elif actual.stat().st_size != entry['size'] or sha256(actual) != entry['sha256']:
            raise PreparationError(f'Du lieu khong khop manifest: {entry["file"]}')
    data['texture_cache_regenerated'] = True
    data['windows_kit_build'] = build
    path.write_text(json.dumps(data, indent=2) + '\n')


def main():
    os.chdir(ROOT)
    print('RESIDENT EVIL 4 - NEW 3DS | Viet hoa boi Votri Valley\n', flush=True)
    logs = ROOT / 'logs';logs.mkdir(exist_ok=True)
    log_path = logs / ('tao-sd-' + time.strftime('%Y%m%d-%H%M%S') + '.log')
    lock = (logs / 'running.lock').open('a+b')
    try:
        import msvcrt
        lock.seek(0);lock.write(b'\0');lock.flush();lock.seek(0)
        try:msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:raise PreparationError('Dang co mot cua so tao SD khac. Hay cho cua so do hoan tat.')
        if ROOT.drive and ctypes.windll.kernel32.GetDriveTypeW(ROOT.anchor) != 3:
            raise PreparationError('Hay giai nen bo nay tren o cung PC, khong chay truc tiep tren the nho.')
        output = ROOT / 'CHEP_VAO_THE'
        if output.exists():
            raise PreparationError('CHEP_VAO_THE da ton tai, khong ghi de du lieu/save. Dung bo da tao, hoac doi ten thu muc cu truoc khi lam lai.')
        print('[1/6] Kiem tra goi cong cu va hai ROM...', flush=True)
        build = verify_kit(ROOT)
        print('Phien ban: ' + build['game_version'] + ' | Port ' + build['upstream_release'], flush=True)
        pair = find_pair(ROOT)
        for number, path in enumerate(pair, 1):print(f'Disc {number}: {path.name}', flush=True)
        if shutil.disk_usage(ROOT).free < 12 * 1024 ** 3:
            raise PreparationError('Can it nhat 12 GB trong tren o chua bo cong cu de tao du lieu.')
        # One private temporary folder per invocation also isolates Prep RVZ temp names.
        work = ROOT / 'work' / time.strftime('%Y%m%d-%H%M%S')
        work.mkdir(parents=True, exist_ok=False)
        os.environ['TMP'] = os.environ['TEMP'] = str(work)
        with log_path.open('w', encoding='utf-8') as log:
            inputs = [dict(disc=i, file=p.name, sha256=sha256(p)) for i,p in enumerate(pair)]
            print('[2/6] Chuan bi cong cu phim...', flush=True)
            ffmpeg = ensure_ffmpeg(ROOT, log)
            baseline = work / 'SD-BASELINE';vn = work / 'SD-VN'
            print('[3/6] Tao du lieu hai dia, texture va phim. Vui long cho...', flush=True)
            run([ROOT/'tools/windows/puebloprep-baseline-cli.exe','--in',pair[0],'--in',pair[1],
                 '--out',baseline,'--textures','--movies','--ffmpeg',ffmpeg],work,log)
            print('[4/6] Ap font, menu va toan bo ban dich...', flush=True)
            run([sys.executable,'-X','utf8',ROOT/'tools/localization/install_game_data.py',baseline,vn,
                 '--catalog',ROOT/'localization/vi/game.json','--font-patch',ROOT/'localization/fonts/common-p-vn.patch.json',
                 '--texture-patch',ROOT/'localization/textures/menu-vn.patch.json'],work,log)
            print('[5/6] Cap nhat menu va phim Viet hoa...', flush=True)
            run([ROOT/'tools/windows/puebloprep-vn-cli.exe','--out',vn,'--textures','--movies',
                 '--opening-card',ROOT/'localization/movies/opening-card-vn.png','--ffmpeg',ffmpeg],work,log)
            print('[6/6] Kiem tra va chuan bi thu muc chep vao the...', flush=True)
            finalize_manifest(vn, build.get('build_commit'))
            (vn/'cia').mkdir(exist_ok=True)
            shutil.copy2(ROOT/'game/PuebloCTR-VN.cia',vn/'cia/PuebloCTR-VN.cia')
            shutil.copy2(ROOT/'game/PuebloCTR-VN.3dsx',vn/'3ds/pueblo-vn/PuebloCTR-VN.3dsx')
            for record in inputs:
                if sha256(pair[record['disc']]) != record['sha256']:
                    raise PreparationError('ROM da thay doi trong luc tao du lieu. Da dung.')
            (vn/'BUILD-INFO.json').write_text(json.dumps(dict(inputs=inputs,build=build.get('build_commit'),version=build['game_version'],upstream_release=build['upstream_release'],
                title_id='000400000F565600',hardware_tested=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            (vn/'DOC-TRUOC-KHI-CHEP.txt').write_text('Chép hai thư mục 3ds và cia vào GỐC thẻ nhớ. Sao lưu save cũ trước.\n'
                'Lắp thẻ, mở FBI > SD > cia > PuebloCTR-VN.cia > Install CIA. Về HOME mở game, bật phụ đề.\n'
                'Chỉ dùng New 3DS / New 3DS XL / New 2DS XL. Không chép cả thư mục CHEP_VAO_THE bao ngoài.\n'
                'B7.1-VN.6-TEST: Việt hóa bởi Votri Valley. Không gỡ game khi cài đè.\n',encoding='utf-8-sig')
            shutil.copy2(ROOT/'LOG-CAP-NHAT.txt',vn/'LOG-CAP-NHAT.txt')
            vn.rename(output)
        print('\nHOAN TAT! Mo thu muc CHEP_VAO_THE.\nChep 3ds va cia ben trong vao GOC the nho.\n'
              'Cai cia/PuebloCTR-VN.cia bang FBI, ve HOME mo game va bat phu de.\n'
              'ROM goc giu nguyen. Khong chep thu muc ROMS, work hay _cache vao the.',flush=True)
        os.startfile(output)
        return 0
    except (PreparationError, OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        print('\nCHUA HOAN TAT: ' + str(error) + '\nLog: ' + str(log_path),flush=True)
        with log_path.open('a',encoding='utf-8') as log:log.write('\nERROR: '+str(error)+'\n')
        return 1
    except KeyboardInterrupt:
        print('\nDa dung theo yeu cau. ROM goc khong doi.',flush=True)
        return 1
    finally:
        lock.close()


if __name__ == '__main__':
    raise SystemExit(main())
