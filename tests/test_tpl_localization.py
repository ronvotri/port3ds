import struct
import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/localization'))
from PIL import Image
from tpl_codec import descriptors,decode,patch_texture


class TplTexels(unittest.TestCase):
    def test_transparent_white_palette_does_not_become_a_black_box(self):
        raw=bytearray(104)
        struct.pack_into('>III',raw,0,0x20af30,1,12)
        struct.pack_into('>II',raw,12,20,56)
        struct.pack_into('>HHII',raw,20,8,8,8,72)
        struct.pack_into('>H',raw,56,2)
        struct.pack_into('>II',raw,60,2,68)
        struct.pack_into('>HH',raw,68,0x0fff,0x8000)
        raw[72:]=b'\x11'*32
        d=descriptors(raw)[0];image=decode(raw,d);image.putpixel((0,0),(0,0,0,0));output=bytearray(raw)
        patch_texture(output,raw,d,image,[[0,0,1,1]])
        self.assertEqual(output[:72],raw[:72])
        self.assertEqual(output[73:],raw[73:])
        self.assertEqual(output[72],1)
        self.assertEqual(decode(output,d).getpixel((0,0))[3],0)
        self.assertEqual(decode(output,d).getpixel((1,0))[3],255)

    def test_cmpr_keeps_opaque_glyph_and_transparent_background(self):
        raw=bytearray(84);struct.pack_into('>III',raw,0,0x20af30,1,12);struct.pack_into('>II',raw,12,20,0)
        struct.pack_into('>HHII',raw,20,8,8,14,52)
        d=descriptors(raw)[0];image=Image.new('RGBA',(8,8));image.putpixel((2,2),(255,255,255,255));output=bytearray(raw)
        patch_texture(output,raw,d,image,[[0,0,8,8]])
        self.assertEqual(output[:52],raw[:52])
        result=decode(output,d)
        self.assertEqual(result.getpixel((2,2)),(255,255,255,255))
        self.assertEqual(result.getpixel((0,0))[3],0)


if __name__=='__main__':unittest.main()
