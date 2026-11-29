#!/usr/bin/env python3
"""Build consistent OFL Noto Latin/Vietnamese glyphs while retaining GameCube symbol slots."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from re4_text import GLYPHS


def palette_rgba(word):
    if word & 0x8000: return (((word>>10)&31)*255//31,((word>>5)&31)*255//31,(word&31)*255//31,255)
    return (((word>>8)&15)*17,((word>>4)&15)*17,(word&15)*17,((word>>12)&7)*255//7)


def decode_font(data):
    tpl, widths = struct.unpack_from('>II',data)
    count, table = struct.unpack_from('>II',data,tpl+4)
    if count!=1: raise ValueError('Expected one common-font texture')
    tex, clut = struct.unpack_from('>II',data,tpl+table)
    height,width,fmt,pixels = struct.unpack_from('>HHII',data,tpl+tex)
    entries = struct.unpack_from('>H',data,tpl+clut)[0]
    pf,po=struct.unpack_from('>II',data,tpl+clut+4)
    if fmt!=8 or pf!=2 or entries!=16 or width!=1024 or height!=192: raise ValueError('Unsupported baseline font layout')
    palette=np.array([palette_rgba(x) for x in struct.unpack_from('>16H',data,tpl+po)],dtype=np.uint8)
    indices=np.zeros((height,width),dtype=np.uint8);at=tpl+pixels
    for by in range(0,height,8):
        for bx in range(0,width,8):
            block=np.frombuffer(data[at:at+32],dtype=np.uint8);at+=32
            unpack=np.empty(64,dtype=np.uint8);unpack[::2]=block>>4;unpack[1::2]=block&15
            indices[by:by+8,bx:bx+8]=unpack.reshape(8,8)
    return dict(tpl=tpl,widths=widths,tex=tex,pixels=tpl+pixels,palette=palette,image=Image.fromarray(palette[indices]))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--noto',type=Path,required=True)
    p.add_argument('--qa',type=Path,required=True)
    a=p.parse_args()
    if a.baseline.resolve()==a.output.resolve():raise SystemExit('Never overwrite the baseline font')
    raw=a.baseline.read_bytes();info=decode_font(raw)
    if hashlib.sha256(a.noto.read_bytes()).hexdigest()!='116d06c2b11ceba33ccb3f8c9eb1c86aba3d5761a1199fd37f74e83365e7a53d':
        raise ValueError('Use the pinned Noto Serif JP SemiBold from tools/fetch_fonts.sh')
    new=Image.new('RGBA',(1024,384));new.paste(info['image'],(0,0));draw=ImageDraw.Draw(new)
    metrics=bytearray(raw[info['widths']:info['widths']+192*2])+bytearray((361-192)*2)
    face=ImageFont.truetype(str(a.noto),23)
    measured=[]
    for glyph,char in sorted(GLYPHS.items()):
        if glyph<3:continue
        # These four codepoints are absent from the pinned JP face. Preserve their original glyphs,
        # including PTAS (172); all 101 added Vietnamese characters were checked in its cmap.
        if glyph in (134,149,150,172):continue
        if glyph>360 or len(char)!=1:raise ValueError('Unexpected Vietnamese glyph map')
        x,y=glyph%32*32,glyph//32*32
        draw.rectangle((x,y,x+31,y+31),fill=(0,0,0,0))
        canvas=Image.new('RGBA',(64,64))
        ImageDraw.Draw(canvas).text((16,40),char,font=face,anchor='ls',fill=(255,255,255,255),stroke_width=1,stroke_fill=(0,0,0,255))
        bbox=canvas.getbbox()
        if not bbox:continue
        sprite=canvas.crop(bbox)
        if sprite.width>32:raise ValueError(f'Glyph too wide: {char}')
        fit=sprite.height>32
        if fit:sprite=sprite.resize((sprite.width,32),Image.Resampling.LANCZOS)
        left=(32-sprite.width)//2;right=left+sprite.width
        top=max(0,min(32-sprite.height,bbox[1]-40+24))
        new.paste(sprite,(x+left,y+top))
        struct.pack_into('bb',metrics,glyph*2,left,right)
        measured.append(dict(glyph=glyph,character=char,left=left,right=right,vertical_fit=fit))
    pixels=np.asarray(new,dtype=np.int32).reshape(-1,4)
    pal=info['palette'].astype(np.int32)
    indices=np.argmin(((pixels[:,None,:]-pal[None,:,:])**2).sum(axis=2),axis=1).astype(np.uint8).reshape(384,1024)
    extra=bytearray()
    for by in range(0,384,8):
        for bx in range(0,1024,8):
            tile=indices[by:by+8,bx:bx+8].reshape(-1)
            extra.extend(((tile[::2]<<4)|tile[1::2]).tobytes())
    header=bytearray(raw[:info['pixels']])
    new_width_offset=len(header)+len(extra)
    struct.pack_into('>I',header,4,new_width_offset)
    struct.pack_into('>H',header,info['tpl']+info['tex'],384)
    result=bytes(header)+extra+metrics
    result+=bytes((-len(result))%32)
    # common_j.fnt's original 230688-byte allocation is the measured baseline upper bound.
    if len(result)>230688:raise ValueError('Font exceeds the baseline common-font allocation')
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_bytes(result)
    a.qa.mkdir(parents=True,exist_ok=True)
    Image.fromarray(info['palette'][indices]).save(a.qa/'gc-vn-font.png')
    report=dict(glyphs=361,original_symbol_indices_preserved=True,regenerated_latin_and_vietnamese_glyphs=len(measured),height=384,width=1024,
                size=len(result),sha256=hashlib.sha256(result).hexdigest(),font='Noto Serif JP SemiBold; SIL OFL 1.1',
                original_font_asset_in_public_repository=False,preserved_missing_unicode_glyphs=[134,149,150,172],metrics=measured,hardware_tested=False)
    (a.qa/'font-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Sparse literal changes only; original symbol artwork is recovered from the owner's baseline.
    operations=[];i=0
    while i<len(result):
        if i<len(raw) and result[i]==raw[i]:i+=1;continue
        start=i
        while i<len(result) and (i>=len(raw) or result[i]!=raw[i]):i+=1
        operations.append([start,base64.b64encode(result[start:i]).decode('ascii')])
    patch=dict(format='VNFONT1',source_sha256=hashlib.sha256(raw).hexdigest(),target_sha256=report['sha256'],
               target_fnv64=font_fnv(result),target_size=len(result),license='SIL OFL 1.1 for newly rendered Noto glyph data; original symbols copied from local ROM',operations=operations)
    patch['advances']=[8 if i==0 else max(0,metrics[i*2+1]-metrics[i*2]) for i in range(361)]
    (a.qa/'common-p-vn.patch.json').write_text(json.dumps(patch,separators=(',',':'))+'\n',encoding='utf-8')
    print(f'Game font: {len(result)} bytes; original symbol indices retained; {len(measured)} Latin/Vietnamese glyphs rendered without clipping')


def font_fnv(data):
    h=14695981039346656037
    for b in data:h=((h^b)*1099511628211)&0xffffffffffffffff
    return f'{h:016x}'


if __name__=='__main__':main()
