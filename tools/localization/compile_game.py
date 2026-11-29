#!/usr/bin/env python3
"""Compile owner-authorized Vietnamese text into a bounds-checked optional runtime pack."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import struct

import re4_text as text
from import_switch import controls, fnv


def _greedy_wrap(codes,advances,limit):
    out=[];width=0;space=-1;line_start=0
    for token in text.tokens(codes):
        if token[0]=='g':
            g=token[1];out.append(g+0x80)
            if g==0:space=len(out)-1
            width+=8 if g==0 else max(0,advances[g]-1)
        else:
            out.extend(token[1:])
            if token[1] in (0,3,4):width=0;space=-1;line_start=len(out)
            elif token[1] in (2,15,16,17):width+=160
        if width>limit and space>=line_start:
            out[space]=3;line_start=space+1;space=-1
            width=sum((8 if t[1]==0 else max(0,advances[t[1]]-1)) if t[0]=='g' else
                      160 if t[1] in (2,15,16,17) else 0 for t in text.tokens(out[line_start:]))
    return out


def _balanced_line(tokens, advances, limit):
    """Reflow a prose paragraph; include the last line in the raggedness cost."""
    words=[];current=[]
    for token in tokens:
        if token==('g',0):
            if current:words.append(current);current=[]
        else:current.append(token)
    if current:words.append(current)
    if not words:return []
    def width(word):
        return sum(max(0,advances[t[1]]-1) if t[0]=='g' else
                   160 if t[1] in (2,15,16,17) else 120 if t[1]==10 else 0 for t in word)
    widths=[width(w) for w in words];n=len(words)
    # Minimize line count first, then balance all lines. This prevents a stranded final word.
    best=[None]*(n+1);best[n]=(0,0,[])
    for start in range(n-1,-1,-1):
        used=0;choices=[]
        for end in range(start,n):
            used+=widths[end]+(8 if end>start else 0)
            if used>limit and end>start:break
            tail=best[end+1]
            if tail:
                choices.append((1+tail[0],(limit-used)**2+tail[1],[end+1]+tail[2]))
        best[start]=min(choices,key=lambda x:(x[0],x[1]))
    result=[];start=0
    for end in best[0][2]:
        if result:result.append(3)
        for i in range(start,end):
            if i>start:result.append(0x80)
            for t in words[i]:result.extend([t[1]+0x80] if t[0]=='g' else t[1:])
        start=end
    return result


def wrap(codes,advances,limit=600):
    """Treat imported single newlines as soft prose breaks, retaining pages and choice layouts."""
    parsed=text.tokens(codes);out=[];page=[]
    def flush():
        if not page:return
        if any(t[0]=='c' and t[1]==7 for t in page):
            # Cursor positions depend on these rows; do not merge selectable menu lines.
            original=[]
            for t in page:original.extend([t[1]+0x80] if t[0]=='g' else t[1:])
            out.extend(_greedy_wrap(original,advances,limit));page.clear();return
        paragraph=[]
        for i,t in enumerate(page):
            if t==('c',3):
                # Blank/leading/trailing lines retain explicit paragraph/layout meaning.
                previous=next((x for x in reversed(page[:i]) if x!=('g',0)),None)
                heading=previous is not None and previous[0]=='c' and previous[1] in (17,)
                hard=i==0 or i==len(page)-1 or page[i-1]==('c',3) or page[i+1]==('c',3) or heading
                if hard:
                    out.extend(_balanced_line(paragraph,advances,limit));paragraph=[];out.append(3)
                else:paragraph.append(('g',0))
            else:paragraph.append(t)
        out.extend(_balanced_line(paragraph,advances,limit));page.clear()
    for t in parsed:
        if t[0]=='c' and t[1] in (0,1,4,14):
            flush();out.extend(t[1:])
        else:page.append(t)
    flush()
    return out


def safe_message(row,advances=None):
    codes=row['target_words']
    if controls(codes)!=[tuple(x) for x in row['source_controls']]:raise ValueError('functional/control signature changed')
    if text.decode(codes)!=row['translation']:raise ValueError('translation and encoded words disagree')
    if len(codes)>4096:raise ValueError('message too large')
    if advances:
        if row.get('layout')=='single_line':
            if any(t==('c',3) for t in text.tokens(codes)):raise ValueError('single-line label contains a newline')
            width=sum(8 if t[1]==0 else max(0,advances[t[1]]-1) for t in text.tokens(codes) if t[0]=='g')
            if width>600:raise ValueError('single-line label exceeds measured width budget')
        else:codes=wrap(codes,advances)
    page,line=0,0
    for token in text.tokens(codes):
        if token[0]=='g':
            if token[1]>=361 or token[1] not in text.GLYPHS:raise ValueError('unmapped glyph')
            if token[1]:page+=1
        elif token[1] in (0,4):page,line=0,0
        elif token[1]==3:line+=1
        elif token[1] in (2,15,16,17):page+=32
        elif token[1]==10:page+=12
        if page>240:raise ValueError('page exceeds conservative 240-glyph queue budget')
        if line>=15:raise ValueError('page exceeds 16-line engine capacity')
    return codes


def compile_pack(catalog,font_hash,advances=None):
    tables={t['hash']:t for t in catalog['tables']}
    grouped=defaultdict(dict); rejected=[]
    for row in catalog['strings']:
        if row['status'] not in ('translated','reviewed'):continue
        try:codes=safe_message(row,advances)
        except ValueError as e:rejected.append(dict(id=row['id'],reason=str(e)));continue
        for h in row.get('table_hashes',[row['table_hash']]):
            if h not in tables:raise ValueError('Missing source table descriptor')
            grouped[h][row['message_index']]=codes
    entries=bytearray();records=bytearray();words=[];nr=0
    for h,messages in sorted(grouped.items(),key=lambda kv:int(kv[0],16)):
        entries.extend(struct.pack('<QIIII',int(h,16),nr,len(messages),tables[h]['source_message_count'],0))
        for number,codes in sorted(messages.items()):
            if not 0<=number<tables[h]['source_message_count']:raise ValueError('message ID out of bounds')
            records.extend(struct.pack('<III',number,len(words),len(codes)));words.extend(codes);nr+=1
    payload=entries+records+struct.pack('<'+str(len(words))+'H',*words)
    header=bytearray(64);header[:8]=b'PVNTXT01'
    struct.pack_into('<4IQ4IQ2I',header,8,1,len(grouped),nr,64+len(payload),int(font_hash,16),64,64+len(entries),64+len(entries)+len(records),len(words),fnv(payload),361,0)
    return bytes(header+payload),dict(tables=len(grouped),messages=nr,size=64+len(payload),rejected=rejected,
                                      reviewed=sum(r['status']=='reviewed' for r in catalog['strings']),hardware_tested=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalog',type=Path);p.add_argument('--font-patch',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();catalog=json.loads(a.catalog.read_text(encoding='utf-8'));patch=json.loads(a.font_patch.read_text())
    pack,report=compile_pack(catalog,patch['target_fnv64'],patch.get('advances'))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_bytes(pack)
    a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='rejected'},indent=2));print('Rejected unsafe entries:',len(report['rejected']))


if __name__=='__main__':main()
