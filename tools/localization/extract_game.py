#!/usr/bin/env python3
"""Read-only full French-slot extraction with English hints; game source stays private."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

import re4_text as text
from import_switch import controls, fnv, resource

ROOT=Path(__file__).resolve().parents[2]


def segments(codes):
    result=[];run=[]
    def flush():
        value=''.join(run)
        value=re.sub(r'[^\S\n]+',' ',value)
        value=re.sub(r'(?<!\n)\n(?!\n)',' ',value).strip()
        if value:result.append(value)
        run.clear()
    for token in text.tokens(codes):
        if token[0]=='g':run.append(text.GLYPHS.get(token[1],f'⟦g{token[1]}⟧'))
        elif token[1]==3:run.append('\n')
        else:flush();result.append(list(token[1:]))
    flush();return result


def layout_template(codes,unit_ids):
    """Retain whitespace around functional codes, especially dynamic item-name calls."""
    result=[];run=[];ids=iter(unit_ids)
    def flush():
        if not run:return
        first=0;last=len(run)
        while first<last and run[first] in (3,0x80):first+=1
        while last>first and run[last-1] in (3,0x80):last-=1
        if first==len(run):result.append(list(run))
        else:
            if first:result.append(run[:first])
            result.append(next(ids))
            if last<len(run):result.append(run[last:])
        run.clear()
    for t in text.tokens(codes):
        if t[0]=='g':run.append(t[1]+0x80)
        elif t[1]==3:run.append(3)
        else:flush();result.append(list(t[1:]))
    flush()
    return result


def event_signatures(data):
    if data[:5]!=b'event':raise ValueError('Not an EVD event')
    at,size=struct.unpack_from('>II',data,0x40);stop=at+size
    if stop>len(data):raise ValueError('EVD packet bounds')
    voices=[];subtitles=[]
    while at+16<=stop:
        kind,flags,cut,frame,length=struct.unpack_from('>IIhhh',data,at)
        if length<16 or at+length>stop:raise ValueError('EVD packet size')
        if kind in (15,17):
            if length<28:raise ValueError('Short EVD voice/message packet')
            no,arg,timer=struct.unpack_from('>iii',data,at+16)
            if kind==15:voices.append([flags,no,arg,timer])
            else:subtitles.append(no)
        at+=length
        if kind==27:break
    digest=lambda value:hashlib.sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()
    return dict(archive_sha256=hashlib.sha256(data).hexdigest(),voice_signature_sha256=digest(voices),
                subtitle_ids_sha256=digest(subtitles),voice_packets=len(voices),subtitle_packets=len(subtitles))


def source_entries(path,archive,prep):
    raw=path.read_bytes()
    if path.suffix.lower()=='.das' and archive.yz2.is_yz2(raw,0x400):
        with tempfile.TemporaryDirectory(prefix='vn-extract-') as td:
            out=Path(td)/'body'
            subprocess.run([str(prep),'--yz2',str(path),str(out)],check=True,capture_output=True)
            return [(t,d,None) for t,d in archive.parse_body(out.read_bytes())]
    return archive.Archive(str(path))._load()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--prep',type=Path,required=True);p.add_argument('--existing',type=Path,required=True)
    a=p.parse_args();output=a.output.resolve()
    if output.is_relative_to(ROOT):raise SystemExit('Source text/MDT must stay outside public checkout')
    output.mkdir(parents=True,exist_ok=True);(output/'mdt').mkdir(exist_ok=True)
    sys.path[:0]=[str(ROOT/'external/CubeEvil4/tools/motion'),str(ROOT/'external/CubeEvil4/tools')]
    import archive
    old=json.loads(a.existing.read_text(encoding='utf-8'));previous={}
    for row in old['strings']:
        for h in row.get('table_hashes',[row['table_hash']]):previous[(h,row['message_index'])]=row
    tables={};units={};issues=[];scanned=0
    for disc in ('disc0','disc1'):
        base=a.data/disc/'files'
        for path in sorted(base.rglob('*')):
            if path.suffix.lower() not in ('.das','.drs','.dat','.evd'):continue
            relative=path.relative_to(base).as_posix();parts=relative.lower().split('/')
            if len(parts)>2 and parts[1] in ('eng','ger','ita','spa','esp','jpn','kor','chs','zht'):continue
            try:
                entries=[d for t,d,l in source_entries(path,archive,a.prep) if t=='MDT']
                hints=None
                if len(parts)>2 and parts[1]=='fra':
                    hint=base/relative.replace('/Fra/','/Eng/').replace('/fra/','/Eng/')
                    if hint.exists():hints=[d for t,d,l in source_entries(hint,archive,a.prep) if t=='MDT']
                for number,data in enumerate(entries):
                    context=relative.lower();normalized=data.rstrip(b'\0\xcd');key=f'{fnv(context.encode()+bytes(1)+normalized):016x}'
                    origin=f'{disc}/{relative}#{number}'
                    if key in tables:tables[key]['origins'].append(origin);continue
                    try:target=text.mdt(data,'>',4,2)
                    except ValueError as e:issues.append(dict(origin=origin,reason=str(e)));continue
                    try:english=text.mdt(hints[number] if hints and number<len(hints) else data,'>',4,1)
                    except ValueError:english=[]
                    rows=[]
                    for index,codes in enumerate(target):
                        try:
                            source=segments(codes);hint=segments(english[index]) if len(english)==len(target) and controls(english[index])==controls(codes) else None
                            hint_words=[x for x in hint if isinstance(x,str)] if hint else []
                            oldrow=previous.get((key,index));vn_parts=[x for x in segments(oldrow['target_words']) if isinstance(x,str)] if oldrow else []
                            count_text=sum(isinstance(x,str) for x in source)
                            if len(hint_words)!=count_text:hint_words=[]
                            if len(vn_parts)!=count_text:vn_parts=[]
                            formatted=[];text_no=0
                            for item in source:
                                if isinstance(item,list):formatted.append(item);continue
                                h=hint_words[text_no] if hint_words else ''
                                # English event blocks often contain resource labels rather than dialogue.
                                good_hint=h and not re.fullmatch(r'[\w/\\.\- ]*(?:r\d{3}|s\d{2}|mdt|MDT)[\w/\\.\- ]*',h)
                                source_text=h if good_hint else item;language='en' if good_hint else 'fr'
                                unit='u.'+hashlib.sha256((language+'\0'+source_text).encode()).hexdigest()[:20]
                                record=units.setdefault(unit,dict(id=unit,source=source_text,source_language=language,translation='',status='untranslated',contexts=[]))
                                record['contexts'].append(f'{origin}:{index}')
                                if vn_parts and not record['translation']:record.update(translation=vn_parts[text_no],status='translated',origin='owner Switch translation')
                                formatted.append(unit);text_no+=1
                            rows.append(dict(message_index=index,source_controls=controls(codes),source_sha256=hashlib.sha256(struct.pack('>'+str(len(codes))+'H',*codes)).hexdigest(),
                                             segments=layout_template(codes,[s for s in formatted if isinstance(s,str)]),previous_id=oldrow['id'] if oldrow else None))
                        except (ValueError,IndexError) as e:issues.append(dict(origin=origin,message=index,reason=str(e)))
                    table=dict(hash=key,sha256=hashlib.sha256(normalized).hexdigest(),context=context,resource=resource(path) or context,table=number,source_message_count=len(target),origins=[origin],rows=rows)
                    if path.suffix.lower()=='.evd':table.update(event_signatures(path.read_bytes()))
                    tables[key]=table;(output/'mdt'/f'{key}.bin').write_bytes(data)
                scanned+=1
                if scanned%100==0:print(f'{scanned} archives; {len(tables)} tables; {len(units)} units',flush=True)
            except Exception as e:issues.append(dict(origin=f'{disc}/{relative}',reason=f'{type(e).__name__}: {e}'))
    catalog=dict(tables=list(tables.values()),units=list(units.values()),issues=issues)
    (output/'source.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pending=[u for u in units.values() if not u['translation']]
    (output/'pending.json').write_text(json.dumps(pending,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(tables=len(tables),messages=sum(t['source_message_count'] for t in tables.values()),units=len(units),pending=len(pending),pending_characters=sum(len(u['source']) for u in pending),issues=len(issues)),indent=2))


if __name__=='__main__':main()
