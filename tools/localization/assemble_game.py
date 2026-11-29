#!/usr/bin/env python3
"""Assemble a public Vietnamese-only catalog from the private extracted source and translations."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata

import re4_text as text

REVERSE={v:k+0x80 for k,v in text.GLYPHS.items()}
ROOT=Path(__file__).resolve().parents[2]


def encode(value):
    value=unicodedata.normalize('NFC',value).replace('-','−').replace('\r','')
    result=[]
    for char in value:
        if char=='\n':result.append(3)
        elif char in REVERSE:result.append(REVERSE[char])
        else:raise ValueError(f'Unsupported character {char!r} U+{ord(char):04X}')
    return result


def assemble(source):
    units={u['id']:u for u in source['units']};rows=[];tables=[];issues=[];identities=Counter()
    overrides=json.loads((ROOT/'localization/vi/item-names.json').read_text(encoding='utf-8'))
    for t in source['tables']:
        made=0
        for r in t['rows']:
            missing=[s for s in r['segments'] if isinstance(s,str) and not units[s].get('translation')]
            if missing:
                issues.append(dict(context=t['context'],table=t['table'],message=r['message_index'],reason='source not decoded',units=missing));continue
            words=[]
            for s in r['segments']:
                if isinstance(s,list):words.extend(s)
                else:
                    value=units[s]['translation']
                    if t['context']=='etc/core.das' and t['table']==1:
                        value=overrides.get(f"{r['message_index']:04x}",value)
                    # Keep source owner's terminology across newly translated descriptions and names.
                    value=value.replace('Thảo dược xanh','Cỏ xanh').replace('thảo dược xanh','cỏ xanh')
                    value=value.replace('Bia Rượu','Ca Bia').replace('Mũ Đầu Thanh Lịch','Băng Trán Quý Phái')
                    if value and value[0] in '.,!?;:':
                        while words and words[-1]==0x80:words.pop()
                    words.extend(encode(value))
            identity=r['previous_id'] or f"{t['resource']}.mdt{t['table']}.{r['message_index']:04x}"
            identities[identity]+=1
            if identities[identity]>1:identity+='.'+t['hash'][:8]
            single_line=t['context']=='etc/core.das' and t['table']==1
            row=dict(id=identity,resource=t['resource'],table=t['table'],message_index=r['message_index'],
                     table_hash=t['hash'],source_sha256=r['source_sha256'],source_controls=r['source_controls'],
                     translation=text.decode(words),target_words=words,status='translated',
                     context=t['context'],translation_author='Votri Valley',review_notes='Draft; source/control/layout checks, console/context review pending',
                     layout='single_line' if single_line else 'prose')
            rows.append(row);made+=1
        if made:tables.append({k:v for k,v in t.items() if k not in ('rows','context','resource','table')})
    catalog=dict(schema_version=1,translation_author='Votri Valley',game_language='fra',
                 permission='Owner authorized reuse of team Switch translation and completion of missing text',strings=rows,tables=tables)
    return catalog,dict(tables=len(tables),messages=len(rows),source_tables=len(source['tables']),source_messages=sum(t['source_message_count'] for t in source['tables']),
                        unresolved=issues,reviewed=0,hardware_tested=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('private_source',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();catalog,report=assemble(json.loads(a.private_source.read_text(encoding='utf-8')))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='unresolved'},indent=2));print('Undecoded legacy messages:',len(report['unresolved']))


if __name__=='__main__':main()
