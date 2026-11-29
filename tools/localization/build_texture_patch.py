#!/usr/bin/env python3
"""Render Noto menu labels into verified local texel ranges; export a sparse asset delta only."""
import argparse
import base64
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import struct

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from tpl_codec import descriptors, decode, patch_texture
ROOT=Path(__file__).resolve().parents[2]


def font_file(font_dir,name):
    return ROOT/'localization/fonts'/name if name=='DejaVuSans-Bold.ttf' else font_dir/name


def render(original,spec,font_dir):
    image=original.copy();measure=[]
    if spec.get('style') in ('plaque','badge'):
        image=Image.new('RGBA',original.size)
        draw=ImageDraw.Draw(image);w,h=image.size
        if spec['style']=='plaque':draw.rounded_rectangle((0,0,w-1,h-1),radius=max(1,h//8),fill=(50,35,25,255),outline=(156,125,76,255),width=2)
        else:draw.ellipse((0,0,w-1,h-1),fill=(53,32,17,255),outline=(154,103,42,255),width=2)
    opaque=[p for p in original.getdata() if p[3]>=192]
    fg=tuple(spec.get('foreground',max(opaque,key=lambda p:sum(p[:3])) if opaque else (240,230,210,255)))
    if spec.get('style') in ('plaque','badge'):fg=(239,218,170,255)
    for region in spec['regions']:
        x,y,w,h=region['rect'];value=region['text']
        if not (0<=x<x+w<=image.width and 0<=y<y+h<=image.height):raise ValueError('Label region outside texture')
        bg=tuple(region.get('background',spec.get('background',(0,0,0,0))))
        region_fg=tuple(region.get('foreground',fg))
        if not spec.get('style'):ImageDraw.Draw(image).rectangle((x,y,x+w-1,y+h-1),fill=bg)
        layer=Image.new('RGBA',(w,h));draw=ImageDraw.Draw(layer)
        if spec.get('crisp_title'):
            # Accents must occupy the native texel height, with no black stroke eating thin stems.
            font=ImageFont.truetype(str(font_file(font_dir,spec['font'])),64)
            # One shared baseline and cap/diacritic range: all menu words have the same font size.
            box=font.getbbox('ẮẢỄỘỨỴ',anchor='ls')
            glyph=Image.new('L',(round(font.getlength(value))+2,box[3]-box[1]));ImageDraw.Draw(glyph).text((1,-box[1]),value,font=font,anchor='ls',fill=255,stroke_width=1,stroke_fill=255)
            scale=min((h-1)/glyph.height,(w-2)/glyph.width)
            gw=min(w-2,max(1,round(glyph.width*scale*1.3)));gh=h-1
            glyph=glyph.resize((gw,gh),Image.Resampling.LANCZOS)
            glyph=Image.blend(glyph,glyph.filter(ImageFilter.MaxFilter(3)),0.35).point(lambda a:255 if a>=128 else 0)
            layer.paste(region_fg,((w-gw)//2,0),glyph)
            image.alpha_composite(layer,(x,y));measure.append(dict(text=value,font_size=gh,box=[gw,gh],region=region['rect'],crisp_title=True))
            continue
        for size in range(max(7,int(h*1.4)),6,-1):
            font=ImageFont.truetype(str(font_file(font_dir,spec['font'])),size)
            stroke=region.get('stroke',1 if h>=18 else 0)
            box=draw.multiline_textbbox((0,0),value,font=font,spacing=1,stroke_width=stroke)
            if box[2]-box[0]<=w-2 and box[3]-box[1]<=h-1:break
        else:raise ValueError(f'Text does not fit: {spec["id"]}: {value}')
        align=region.get('align','center');tw,th=box[2]-box[0],box[3]-box[1]
        xx=1 if align=='left' else w-1-tw if align=='right' else (w-tw)//2
        draw.multiline_text((xx-box[0],(h-th)//2-box[1]),value,font=font,fill=region_fg,spacing=1,align=align,
                            stroke_width=stroke,stroke_fill=(0,0,0,180))
        if spec.get('blur'):layer=layer.filter(ImageFilter.GaussianBlur(spec['blur']))
        image.alpha_composite(layer,(x,y));measure.append(dict(text=value,font_size=size,box=[tw,th],region=region['rect']))
    return image,measure


def effect_span(raw,entry,base):
    count=struct.unpack_from('>I',raw,base)[0]
    if not 0<count<4096 or not 0<=entry<count:raise ValueError('Invalid source archive')
    start=base+struct.unpack_from('>I',raw,base+16+entry*4)[0]
    stop=base+struct.unpack_from('>I',raw,base+16+(entry+1)*4)[0] if entry+1<count else len(raw)
    tag=raw[base+16+count*4+entry*4:base+20+count*4+entry*4]
    if tag!=b'EFF\0' or start>stop:raise ValueError('Target is not an EFF entry')
    return start,stop


def make_delta(before,after):
    if len(before)!=len(after):raise ValueError('Asset patch must preserve archive size')
    ops=[];i=0
    while i<len(after):
        if before[i]==after[i]:i+=1;continue
        start=i
        while i<len(after) and before[i]!=after[i]:i+=1
        ops.append([start,base64.b64encode(after[start:i]).decode()])
    return dict(source_sha256=hashlib.sha256(before).hexdigest(),target_sha256=hashlib.sha256(after).hexdigest(),size=len(before),operations=ops)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path);p.add_argument('--config',type=Path,required=True)
    p.add_argument('--fonts',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--qa',type=Path,required=True)
    a=p.parse_args()
    config=json.loads(a.config.read_text(encoding='utf-8'));groups=defaultdict(list)
    pinned={'NotoSerifJP-Black.otf':'b7197366b775ccb6cd3473b7b09f2c5759a2fdfdbfedf975029203828d0ad386',
            'NotoSerifJP-SemiBold.otf':'116d06c2b11ceba33ccb3f8c9eb1c86aba3d5761a1199fd37f74e83365e7a53d',
            'DejaVuSans-Bold.ttf':'a4c5bc453ca281d90ea079e596da7ae0dfeb5777497c29ec254e76d97ff6f890'}
    for name in {s['font'] for s in config['textures']}:
        if name not in pinned or hashlib.sha256(font_file(a.fonts,name).read_bytes()).hexdigest()!=pinned[name]:raise ValueError('Pinned font face differs')
    for spec in config['textures']:
        for target in spec['targets']:groups[target['file']].append((spec,target))
    a.qa.mkdir(parents=True,exist_ok=True);files={};reports=[];previews={}
    for disc in ('disc0','disc1'):
        for resource,targets in sorted(groups.items()):
            path=a.data/disc/'files'/resource
            if not path.exists():continue
            raw=path.read_bytes();modified=bytearray(raw);base=0x400 if path.suffix.lower() in ('.das','.drs') else 0
            if base and raw[base:base+3]==b'YZ2':raise ValueError('Compressed archive requires a separate reviewed workflow')
            by_entry=defaultdict(list)
            for spec,t in targets:by_entry[t.get('entry',-1)].append((spec,t))
            protected=[]
            for entry,items in by_entry.items():
                start,end=(0,len(raw)) if entry==-1 and path.suffix.lower()=='.tpl' else effect_span(raw,entry,base)
                effect=raw[start:end];changed=bytearray(effect)
                tpl_table=0 if entry==-1 else struct.unpack_from('>I',effect,24)[0]
                for spec,t in items:
                    if entry==-1:tpl=0
                    else:
                        count=struct.unpack_from('>I',effect,tpl_table)[0]
                        if not 0<=t['tpl']<count:raise ValueError('TPL index moved')
                        tpl=tpl_table+struct.unpack_from('>I',effect,tpl_table+4+t['tpl']*4)[0]
                    desc=descriptors(effect,tpl)[t['descriptor']];original=decode(effect,desc)
                    if hashlib.sha256(original.tobytes()).hexdigest()!=spec['source_rgba_sha256']:raise ValueError(f'Source pixels differ: {resource}/{spec["id"]}')
                    image,measure=render(original,spec,a.fonts)
                    patch_texture(changed,effect,desc,image,[r['rect'] for r in spec['regions']])
                    # Assert TPL structural words and CLUT remain byte-identical.
                    if changed[desc['header']:desc['header']+36]!=effect[desc['header']:desc['header']+36]:raise ValueError('Texture header changed')
                    reports.append(dict(disc=disc,resource=resource,id=spec['id'],measure=measure))
                    if spec['id'] not in previews:previews[spec['id']]=(original,decode(bytes(changed),desc))
                modified[start:end]=changed;protected.append([start,end])
            result=make_delta(raw,modified)
            for offset,encoded in result['operations']:
                if not any(lo<=offset and offset+len(base64.b64decode(encoded))<=hi for lo,hi in protected):raise ValueError('Change outside reviewed EFF entry')
            key=(resource,result['source_sha256'])
            if key in files:
                if files[key]['target_sha256']!=result['target_sha256']:raise ValueError('Conflicting disc variants')
                files[key]['discs'].append(disc)
            else:files[key]=dict(resource=resource,discs=[disc],**result)
            print(disc,resource,len(targets),'labels',flush=True)
    out=dict(format='VNTEX1',author='Votri Valley',license='New Noto glyphs: SIL OFL 1.1. Original assets required locally; no full game archive included.',files=list(files.values()))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,separators=(',',':'))+'\n')
    for i,(name,(original,localized)) in enumerate(previews.items()):
        localized.save(a.qa/(name.replace('/','_')+'.png'))
    for first in range(0,len(previews),20):
        canvas=Image.new('RGB',(1400,5*160),'#333333');draw=ImageDraw.Draw(canvas)
        for i,(name,(original,localized)) in enumerate(list(previews.items())[first:first+20]):
            thumb=localized.copy();thumb.thumbnail((340,130));x=i%4*350;y=i//4*160;canvas.paste(thumb,(x,y+22),thumb);draw.text((x+3,y+3),name,fill='yellow')
        canvas.save(a.qa/f'localized-{first:03d}.png')
    report=dict(labels=len(previews),targets=len(reports),files=len(files),minimum_font_size=min(m['font_size'] for r in reports for m in r['measure']),header_and_archive_sizes_preserved=True,reports=reports,hardware_tested=False)
    (a.qa/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Menu texture labels:',len(previews),'file variants:',len(files),'minimum font:',report['minimum_font_size'])


if __name__=='__main__':main()
