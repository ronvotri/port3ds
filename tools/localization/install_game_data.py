#!/usr/bin/env python3
"""Prepare a fresh private SD test folder, apply the font delta and compile Vietnamese messages."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

from compile_game import compile_pack

ROOT=Path(__file__).resolve().parents[2]


def apply_texture(source,patch):
    if len(source)!=patch['size'] or hashlib.sha256(source).hexdigest()!=patch['source_sha256']:
        raise ValueError('Texture source archive differs; refusing to patch')
    output=bytearray(source);end=0
    for offset,encoded in patch['operations']:
        data=base64.b64decode(encoded,validate=True)
        if offset<end or offset+len(data)>len(output):raise ValueError('Invalid texture delta bounds/order')
        output[offset:offset+len(data)]=data;end=offset+len(data)
    if hashlib.sha256(output).hexdigest()!=patch['target_sha256']:raise ValueError('Texture target verification failed')
    return bytes(output)


def apply_font(source,patch):
    if hashlib.sha256(source).hexdigest()!=patch['source_sha256']:raise ValueError('Baseline font hash differs; do not mix versions')
    size=patch['target_size']
    if not 0<size<=230688:raise ValueError('Font exceeds baseline allocation')
    output=bytearray(size);output[:min(size,len(source))]=source[:size]
    end=0
    for offset,encoded in patch['operations']:
        data=base64.b64decode(encoded,validate=True)
        if offset<end or offset+len(data)>size:raise ValueError('Invalid font patch bounds/order')
        output[offset:offset+len(data)]=data;end=offset+len(data)
    if hashlib.sha256(output).hexdigest()!=patch['target_sha256']:raise ValueError('Patched font verification failed')
    return bytes(output)


def update_fst(fst,path,size):
    output=bytearray(fst)
    count=struct.unpack_from('>I',fst,8)[0]
    if not count or count*12>len(fst):raise ValueError('Bad FST')
    strings=fst[count*12:];stack=[('',count)];hits=[]
    for index in range(1,count):
        while index>=stack[-1][1]:stack.pop()
        word,offset,length=struct.unpack_from('>3I',fst,index*12)
        at=word&0xffffff
        if at>=len(strings):raise ValueError('Bad FST name')
        name=strings[at:].split(b'\0',1)[0].decode('ascii')
        relative='/'.join(x[0] for x in stack[1:])+('/' if len(stack)>1 else '')+name
        if word>>24:stack.append((name,length))
        elif relative.casefold()==path.casefold():
            struct.pack_into('>I',output,index*12+8,size);hits.append(index)
    if len(hits)!=1:raise ValueError(f'Expected one FST entry for {path}, found {hits}')
    # Only the four-byte file length changes. DVD runtime resolves the exact (start,length) pair.
    at=hits[0]*12+8
    assert output[:at]==fst[:at] and output[at+4:]==fst[at+4:]
    return bytes(output),hits[0]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--catalog',type=Path,required=True);p.add_argument('--font-patch',type=Path,required=True)
    p.add_argument('--texture-patch',type=Path,default=ROOT/'localization/textures/menu-vn.patch.json')
    a=p.parse_args()
    if a.output.exists():raise SystemExit('Output exists; refusing to overwrite data or saves')
    patch=json.loads(a.font_patch.read_text());catalog=json.loads(a.catalog.read_text(encoding='utf-8'))
    textures=json.loads(a.texture_patch.read_text())
    if textures.get('format')!='VNTEX1':raise SystemExit('Unsupported menu texture patch')
    texture_targets=[]
    for item in textures['files']:
        relative=Path(item['resource'])
        if relative.is_absolute() or '..' in relative.parts:raise SystemExit('Unsafe texture resource path')
        for disc in item['discs']:
            if disc not in ('disc0','disc1'):raise SystemExit('Unknown disc in texture patch')
            target=Path('data')/disc/'files'/relative
            apply_texture((a.baseline/'3ds/pueblo'/target).read_bytes(),item)
            texture_targets.append((target,item))
    for disc in ('disc0','disc1'):
        boot=(a.baseline/'3ds/pueblo/data'/disc/'sys/boot.bin').read_bytes()
        if boot[:6]!=b'G4BP08' or boot[7]!=0:raise SystemExit('This test is pinned to Europe G4BP08 revision 0')
        apply_font((a.baseline/'3ds/pueblo/data'/disc/'files/font/common_p.fnt').read_bytes(),patch)
    # Embedded Python runs isolated on Windows; -X is not inherited by child interpreters.
    subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('prepare_sd.py')),str(a.baseline),str(a.output)],check=True)
    root=a.output/'3ds/pueblo-vn';changes=[]
    texture_changes=[]
    for relative,item in texture_targets:
        path=root/relative;path.write_bytes(apply_texture(path.read_bytes(),item))
        texture_changes.append(dict(file=relative.as_posix(),sha256=item['target_sha256'],size=item['size']))
    for disc in ('disc0','disc1'):
        font=root/'data'/disc/'files/font/common_p.fnt';source=font.read_bytes();target=apply_font(source,patch);font.write_bytes(target)
        fst=root/'data'/disc/'sys/fst.bin';before=fst.read_bytes();after,index=update_fst(before,'font/common_p.fnt',len(target));fst.write_bytes(after)
        changes.append(dict(disc=disc,font_sha256=hashlib.sha256(target).hexdigest(),font_size=len(target),fst_entry=index,
                            fst_original_sha256=hashlib.sha256(before).hexdigest(),fst_patched_sha256=hashlib.sha256(after).hexdigest()))
    pack,report=compile_pack(catalog,patch['target_fnv64'],patch.get('advances'))
    (root/'vn_text.bin').write_bytes(pack)
    manifest_path=a.output/'LOCAL-DATA-MANIFEST.json'
    manifest=json.loads(manifest_path.read_text())
    modified={'data/'+d+'/'+p for d in ('disc0','disc1') for p in ('files/font/common_p.fnt','sys/fst.bin')}
    modified.update(str(path).replace('\\','/') for path,item in texture_targets)
    for entry in manifest['files']:
        if entry['file'] in modified:
            data=(root/entry['file']).read_bytes();entry.update(size=len(data),sha256=hashlib.sha256(data).hexdigest())
    manifest['files'].append(dict(file='vn_text.bin',size=len(pack),sha256=hashlib.sha256(pack).hexdigest()))
    manifest['localization']='Votri Valley Vietnamese test data; font/FST and menu texels modified; archive sizes/MDT/offsets preserved'
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
    (a.output/'VN-DATA-REPORT.json').write_text(json.dumps(dict(game_id='G4BP08',revision=0,font_changes=changes,menu_texture_changes=texture_changes,text=report,
                                                               save_format_changed=False,hardware_tested=False),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Prepared VN test data: {report["messages"]} messages / {report["tables"]} tables. Regenerate textures.pak/pre with the VN Prep CLI.')


if __name__=='__main__':main()
