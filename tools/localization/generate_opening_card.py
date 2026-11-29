#!/usr/bin/env python3
"""Generate only our translated black intertitle, never pixels from the original film."""
from pathlib import Path
import hashlib
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[2]
font=ROOT/'build/fonts/NotoSerifJP-Black.otf'
assert hashlib.sha256(font.read_bytes()).hexdigest()=='b7197366b775ccb6cd3473b7b09f2c5759a2fdfdbfedf975029203828d0ad386'
image=Image.new('RGB',(512,336),'black');draw=ImageDraw.Draw(image);face=ImageFont.truetype(str(font),26)
text='6 năm sau...';box=draw.textbbox((0,0),text,font=face)
draw.text(((512-box[2]+box[0])/2-box[0],(336-box[3]+box[1])/2-box[1]),text,font=face,fill='white')
out=ROOT/'localization/movies/opening-card-vn.png';out.parent.mkdir(parents=True,exist_ok=True);image.save(out)
print('Generated Vietnamese opening intertitle (Noto OFL); no original film included.')
