#!/usr/bin/env python3
"""Import the owner's Switch translation into a portable catalog, without copying game archives."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import unicodedata

import re4_text as text

ROOT = Path(__file__).resolve().parents[2]


def fnv(data):
    h = 14695981039346656037
    for b in data: h = ((h ^ b) * 1099511628211) & 0xffffffffffffffff
    return h


def resource(path):
    name = path.name.removesuffix('.fen')
    if name.endswith('.evd'): return 'evd/' + name.lower()
    if name.endswith(('.udas', '.das')): return path.parent.name.lower() + '/' + name.rsplit('.',1)[0].lower()
    if name.endswith('.dat') and path.parent.name.lower() in ('fra','eng','ger'): return 'ss/' + name.lower()
    return ''


def canonical(codes):
    return tuple(t for t in text.tokens(codes) if (t[0] == 'g' and t[1] != 0) or (t[0] == 'c' and t[1] in (2,7,10,13,15,16,17,18)))


def controls(codes):
    return [t for t in text.tokens(codes) if t[0] == 'c' and t[1] != 3]


def vietnamese(value):
    unique = 'đĐăĂơƠưƯáÁíÍóÓúÚýÝ' + ''.join(chr(c) for c in range(0x1ea0,0x1efa))
    return any(c in unique for c in value) or bool(re.search(r'\b(không|có|và|là|vâng|bán|mua|cho|tôi|bạn)\b', value.casefold()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--switch', type=Path, required=True)
    p.add_argument('--data', type=Path, required=True)
    p.add_argument('--prep', type=Path, required=True)
    p.add_argument('--catalog', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    a = p.parse_args()
    sys.path[:0] = [str(ROOT/'external/CubeEvil4/tools/motion'),str(ROOT/'external/CubeEvil4/tools')]
    import archive
    source = {}
    for path in sorted(a.switch.rglob('*')):
        if not path.is_file() or path.suffix not in ('.udas','.dat','.fen'): continue
        key = resource(path)
        if key: source.setdefault(key, path)
    rows, targets, issues = [], {}, []
    counts = Counter()
    for disc in ('disc0','disc1'):
        base = a.data/disc/'files'
        for path in sorted(base.rglob('*')):
            if not path.is_file(): continue
            key = resource(path)
            if key not in source: continue
            if path.suffix == '.dat' and path.parent.name.casefold() != 'fra': continue
            try:
                switch = [(d,l) for t,d,l in text.switch_entries(source[key]) if t=='MDT']
                if not switch: continue
                raw = path.read_bytes()
                arc = archive.Archive(str(path))
                if path.suffix.lower()=='.das' and archive.yz2.is_yz2(raw,0x400):
                    with tempfile.TemporaryDirectory(prefix='pueblo-import-') as td:
                        out=Path(td)/'body';subprocess.run([str(a.prep),'--yz2',str(path),str(out)],check=True,capture_output=True)
                        entries=archive.parse_body(out.read_bytes())
                        gc=[(d,None) for t,d in entries if t=='MDT']
                else: gc=[(d,l) for t,d,l in arc._load() if t=='MDT']
                for table_no,(data,label) in enumerate(gc):
                    if table_no>=len(switch): issues.append(dict(resource=key,table=table_no,reason='no Switch MDT'));continue
                    sw=switch[table_no][0]
                    try:
                        target=text.mdt(data,'>',4,2)
                        translated=text.mdt(sw,'<',8,2)
                        multi=struct.unpack_from('>II',data)==(6,28)
                        if multi:
                            gc_ref=text.mdt(data,'>',4,3); sw_ref=text.mdt(sw,'<',8,3)
                            index=defaultdict(list)
                            for n,code in enumerate(sw_ref):
                                try:index[canonical(code)].append(n)
                                except ValueError:pass
                        else: gc_ref=sw_ref=None;index={}
                    except ValueError as e:
                        issues.append(dict(resource=key,table=table_no,reason=str(e)));continue
                    counts['target_message_instances']+=len(target)
                    context=path.relative_to(base).as_posix().lower()
                    normalized=data.rstrip(b'\0\xcd')
                    table_id=fnv(context.encode()+b'\0'+normalized); source_sha=hashlib.sha256(normalized).hexdigest()
                    table=targets.setdefault(table_id,dict(hash=f'{table_id:016x}',sha256=source_sha,source_message_count=len(target),messages={},origins=[]))
                    if table['sha256']!=source_sha:raise ValueError('FNV table collision')
                    table['origins'].append(f'{disc}/{path.relative_to(base).as_posix()}#{table_no}')
                    for number,original in enumerate(target):
                        try:
                            if multi:
                                sig=canonical(gc_ref[number]); candidates=index.get(sig,[])
                                if number<len(sw_ref) and canonical(sw_ref[number])==sig: match=number
                                elif len(candidates)==1:match=candidates[0]
                                else:counts['reference_unmatched']+=1;continue
                                method='German reference verified'
                            elif len(target)==len(translated):match=number;method='same count + exact control signature'
                            else:counts['single_table_count_mismatch']+=1;continue
                            if match>=len(translated):counts['translation_index_missing']+=1;continue
                            candidate=translated[match]
                            value=text.decode(candidate)
                            if not vietnamese(value):counts['not_identified_as_Vietnamese']+=1;continue
                            if any(t[0]=='g' and t[1] not in text.GLYPHS for t in text.tokens(candidate)):
                                counts['unmapped_glyph']+=1;continue
                            if controls(original)!=controls(candidate):counts['control_mismatch']+=1;continue
                            trimmed=[]
                            for token in text.tokens(candidate):
                                trimmed.extend([token[1]+0x80] if token[0]=='g' else token[1:])
                            item=dict(id=f'{key}.mdt{table_no}.{number:04x}',resource=key,table=table_no,message_index=number,
                                      source_sha256=hashlib.sha256(struct.pack('>'+str(len(original))+'H',*original)).hexdigest(),
                                      source_controls=controls(original),
                                      translation=unicodedata.normalize('NFC',value),target_words=trimmed,status='translated',
                                      context='GameCube French slot; owner-provided Switch Vietnamese',mapping_method=method,
                                      translation_author='Votri Valley',review_notes='Imported; structural checks only; hardware review pending')
                            previous=table['messages'].get(str(number))
                            if previous and previous['target_words']!=trimmed:raise ValueError('Conflicting duplicate target translation')
                            table['messages'][str(number)]=item
                            counts['mapped_instances']+=1
                        except (ValueError,IndexError) as e:
                            counts['message_parse_error']+=1
                            if len(issues)<100:issues.append(dict(resource=key,table=table_no,message=number,reason=str(e)))
            except (ValueError,AssertionError,struct.error) as e:
                issues.append(dict(resource=key,reason=str(e)))
    for table in targets.values():
        for item in table['messages'].values():
            item['table_hash']=table['hash'];rows.append(item)
    # Stable semantic IDs: repeated disc resources share one editable translation.
    unique={}
    for row in rows:
        old=unique.get(row['id'])
        if old:
            old.setdefault('table_hashes',[old['table_hash']])
            if row['table_hash'] not in old['table_hashes']:old['table_hashes'].append(row['table_hash'])
        else:unique[row['id']]=row
    if a.catalog.exists():
        previous=json.loads(a.catalog.read_text(encoding='utf-8'))
        for old in previous.get('strings',[]):
            current=unique.get(old['id'])
            if old.get('status')=='reviewed' and current:
                for field in ('translation','target_words','review_notes','reviewer'): 
                    if field in old:current[field]=old[field]
                current['status']='reviewed' if old['source_sha256']==current['source_sha256'] else 'needs_review'
                if current['status']=='needs_review':current['previous_source_sha256']=old['source_sha256']
            elif old.get('status')=='reviewed' and not current:
                old['status']='obsolete';unique[old['id']]=old
    catalog=dict(schema_version=1,translation_author='Votri Valley',permission='Owner explicitly authorized reuse and community credit in this chat on 2026-11-29',
                 game_language='fra',strings=list(unique.values()),tables=[{k:v for k,v in t.items() if k!='messages'} for t in targets.values() if t['messages']])
    a.catalog.parent.mkdir(parents=True,exist_ok=True);a.catalog.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    report=dict(counts=counts,unique_translations=len(unique),mapped_tables=len(catalog['tables']),issues=issues,
                switch_source_files=len(source),whole_game_complete=False,reviewed=0,hardware_tested=False)
    a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='issues'},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
