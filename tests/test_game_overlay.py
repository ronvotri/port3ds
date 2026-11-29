import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools/localization'))
import re4_text as text
from compile_game import compile_pack, safe_message, wrap
from import_switch import controls, fnv, canonical
from install_game_data import apply_font, update_fst, apply_texture
from extract_game import layout_template, event_signatures
import base64
import hashlib


class LocalDataSafety(unittest.TestCase):
    def test_texture_delta_rejects_wrong_source_and_reordering(self):
        source=b'header-pixels-tail';target=b'header-NEWELS-tail'
        self.assertEqual(len(source),len(target))
        patch=dict(source_sha256=hashlib.sha256(source).hexdigest(),target_sha256=hashlib.sha256(target).hexdigest(),size=len(source),operations=[[7,base64.b64encode(b'NEWELS').decode()]])
        self.assertEqual(apply_texture(source,patch),target)
        with self.assertRaises(ValueError):apply_texture(source+b'x',patch)
        with self.assertRaises(ValueError):apply_texture(source,dict(patch,operations=[[7,'YQ=='],[6,'YQ==']]))

    def test_fst_changes_only_the_font_length(self):
        # Root, font directory, one font file, unrelated file; offsets must remain intact.
        fst=struct.pack('>12I',0x1000000,0,4,0x1000001,0,3,6,0x123400,100,19,0x567800,80)+b'\0font\0common_p.fnt\0other.bin\0'
        changed,index=update_fst(fst,'font/common_p.fnt',197504)
        self.assertEqual(index,2)
        self.assertEqual(changed[:32],fst[:32])
        self.assertEqual(changed[36:],fst[36:])
        self.assertEqual(struct.unpack_from('>I',changed,32)[0],197504)
        with self.assertRaises(ValueError):update_fst(fst,'font/missing.fnt',10)

    def test_font_delta_checks_source_bounds_and_result(self):
        source=b'original';target=b'original-new'
        patch=dict(source_sha256=hashlib.sha256(source).hexdigest(),target_sha256=hashlib.sha256(target).hexdigest(),
                   target_size=len(target),operations=[[8,base64.b64encode(b'-new').decode()]])
        self.assertEqual(apply_font(source,patch),target)
        with self.assertRaises(ValueError):apply_font(b'different',patch)
        with self.assertRaises(ValueError):apply_font(source,dict(patch,target_size=230689))
        with self.assertRaises(ValueError):apply_font(source,dict(patch,operations=[[12,'YQ==']]))
        with self.assertRaises(ValueError):apply_font(source,dict(patch,target_sha256='0'*64))


class TextFormats(unittest.TestCase):
    def test_event_alias_signatures_require_the_same_voice_and_ordered_subtitles(self):
        def fixture(voice=121,message=3,duration=80):
            header=bytearray(80);header[:5]=b'event';struct.pack_into('>II',header,64,80,64)
            packet=lambda kind,a,b:struct.pack('>IIhhhh4i',kind,0,0,0,32,0,a,b,0,0)
            return bytes(header)+packet(15,1,voice)+packet(17,message,duration)
        a=event_signatures(fixture());b=event_signatures(fixture(duration=163))
        self.assertEqual(a['voice_signature_sha256'],b['voice_signature_sha256'])
        self.assertEqual(a['subtitle_ids_sha256'],b['subtitle_ids_sha256'])
        self.assertNotEqual(a['archive_sha256'],b['archive_sha256'])
        self.assertNotEqual(a['voice_signature_sha256'],event_signatures(fixture(voice=122))['voice_signature_sha256'])
        self.assertNotEqual(a['subtitle_ids_sha256'],event_signatures(fixture(message=4))['subtitle_ids_sha256'])
        with self.assertRaises(ValueError):event_signatures(fixture()[:-1])

    def test_complete_catalog_has_no_missing_or_rejected_runtime_records(self):
        catalog=json.loads((ROOT/'localization/vi/game.json').read_text(encoding='utf-8'))
        font=json.loads((ROOT/'localization/fonts/common-p-vn.patch.json').read_text())
        keys=[(r['table_hash'],r['message_index']) for r in catalog['strings']]
        self.assertEqual(len(keys),len(set(keys)))
        pack,report=compile_pack(catalog,font['target_fnv64'],font['advances'])
        self.assertEqual(report['messages'],len(keys))
        self.assertEqual(report['rejected'],[])

    def test_template_retains_spaces_around_dynamic_name(self):
        codes=[0,0xa7,0x80,2,9,0x80,0xa8,8,1]
        self.assertEqual(layout_template(codes,['first','second']),[[0],'first',[0x80],[2,9],[0x80],'second',[8],[1]])

    def test_item_heading_break_is_kept_but_body_is_reflowed(self):
        codes=[0,17,3,3,0xa7,0x80,0xa8,3,0xa9,1]
        result=wrap(codes,[8]*361)
        self.assertEqual(result[:4],[0,17,3,3])
        self.assertEqual(result.count(3),2) # one is the argument of call 17; one is the heading newline
        self.assertEqual(controls(result),controls(codes))

    def test_single_line_labels_are_never_wrapped(self):
        codes=[0]+[0xa7]*12+[14]
        row=dict(target_words=codes,translation=text.decode(codes),source_controls=[['c',0],['c',14]],layout='single_line')
        self.assertEqual(safe_message(row,[8]*361),codes)
        with self.assertRaises(ValueError):safe_message(row,[60]*361)

    def test_prose_reflow_removes_imported_orphan_line_and_balances(self):
        reverse={c:g+0x80 for g,c in text.GLYPHS.items()}
        sentence='Con gái của tổng thống đã bị bắt cóc ngay trước\nkhi\ntôi nhận nhiệm vụ...'
        codes=[0]+[3 if c=='\n' else reverse[c] for c in sentence]+[1]
        result=wrap(codes,[16]*361,600)
        self.assertEqual(controls(result),controls(codes))
        rendered=''.join(text.GLYPHS[t[1]] if t[0]=='g' else '\n' if t[1]==3 else '' for t in text.tokens(result))
        self.assertEqual(' '.join(rendered.split()),' '.join(sentence.split()))
        self.assertEqual(len(rendered.splitlines()),2)
        self.assertTrue(all(len(line.split())>=3 for line in rendered.splitlines()))

    def test_reflow_keeps_choice_rows_and_page_boundaries(self):
        codes=[0,7,0xa7,3,7,0xa8,8,4,0xa9,3,0xaa,1]
        result=wrap(codes,[8]*361,600)
        self.assertEqual(result[:9],codes[:9])
        self.assertEqual(controls(result),controls(codes))
        self.assertIn(4,result)

    def test_switch_64bit_offsets_and_french_slot(self):
        blocks=[struct.pack('<IIQ3H',0,1,16,0,0x80+i,1) for i in range(6)]
        offsets=[48+22*i for i in range(6)]
        data=struct.pack('<7I',6,*offsets)+bytes(20)+b''.join(blocks)
        self.assertEqual(text.mdt(data,'<',8,2),[[0,0x82,1]])

    def test_control_argument_is_not_a_glyph(self):
        self.assertEqual(text.tokens([0,18,0x180,0xa7,1]),[('c',0),('c',18,0x180),('g',39),('c',1)])

    def test_control_changes_are_rejected(self):
        row=dict(target_words=[0,18,2,0xa7,1],translation=text.decode([0,18,2,0xa7,1]),source_controls=[['c',0],['c',18,1],['c',1]])
        with self.assertRaises(ValueError):safe_message(row)

    def test_line_wrap_preserves_visible_characters_and_commands(self):
        codes=[0]+([0xa7]*8+[0x80])*5+[18,2,1]
        wrapped=wrap(codes,[8]*361,100)
        self.assertEqual(controls(codes),controls(wrapped))
        self.assertEqual([x for x in codes if x==0xa7],[x for x in wrapped if x==0xa7])
        self.assertIn(3,wrapped)

    def test_reference_ignores_only_layout_and_spacing(self):
        self.assertEqual(canonical([0,0xa7,0x80,3,0xa8,1]),canonical([0,0xa7,0xa8,1]))
        self.assertNotEqual(canonical([0,17,2,1]),canonical([0,17,3,1]))


@unittest.skipUnless(shutil.which('g++'),'native integration requires Linux g++')
class NativeOverlay(unittest.TestCase):
    def test_real_cpp_reader_hash_gate_and_fallback(self):
        with tempfile.TemporaryDirectory(prefix='vn-overlay-test-') as td:
            temp=Path(td);font=temp/'font.fnt';font.write_bytes(b'synthetic-font-fixture')
            original=struct.pack('>3I3H',0,1,12,0,0xa7,1)
            context='st1/test.das'
            key=fnv(context.encode()+b'\0'+original.rstrip(b'\0\xcd'))
            reverse={c:g for g,c in text.GLYPHS.items()}
            codes=[0]+[reverse[c]+0x80 for c in 'Chào']+[1]
            row=dict(id='test',message_index=0,target_words=codes,translation=text.decode(codes),status='translated',
                     source_controls=[list(x) for x in controls(codes)],table_hash=f'{key:016x}')
            catalog=dict(tables=[dict(hash=f'{key:016x}',source_message_count=1)],strings=[row])
            pack,report=compile_pack(catalog,f'{fnv(font.read_bytes()):016x}')
            self.assertEqual(report['messages'],1)
            binary=temp/'vn_text.bin';binary.write_bytes(pack)
            source=temp/'main.cpp';exe=temp/'check'
            data=','.join(str(x) for x in original)
            source.write_text('''#include <cassert>
#include <cstring>
extern "C" void re4_log(const char*,...) {}
extern "C" void re4_vn_mdt_register(void*,const unsigned char*,unsigned,const char*);
extern "C" unsigned short* re4_vn_mdt_lookup(unsigned,int,unsigned);
int main(int argc,char**) {
unsigned char b[]={'''+data+'''};
unsigned char copy[sizeof b];memcpy(copy,b,sizeof b);
re4_vn_mdt_register(b,b,sizeof b,"St1/test.das");
unsigned stamp=(unsigned(b[0])<<24)|(unsigned(b[1])<<16)|(unsigned(b[2])<<8)|b[3];
auto p=re4_vn_mdt_lookup(stamp,0,2);
if(argc>1){assert(!p);assert(!memcmp(b,copy,sizeof b));return 0;}
assert(p && p[0]==0 && p[1]=='''+str(codes[1])+''' && p[5]==1);
assert(!memcmp(b+4,copy+4,sizeof b-4));
assert(!re4_vn_mdt_lookup(stamp,1,2));
assert(!re4_vn_mdt_lookup(stamp,0,1));
unsigned char changed[sizeof b];memcpy(changed,copy,sizeof b);changed[15]^=1;
re4_vn_mdt_register(changed,changed,sizeof changed,"st1/test.das");
assert(changed[0]==0 && changed[1]==0 && changed[2]==0 && changed[3]==0);
}
''')
            subprocess.run(['g++','-std=c++17','-O1','-fsanitize=address,undefined','-DVN_HOST_TEST',
                            '-DVN_TEXT_PATH="'+str(binary)+'"','-DVN_FONT_PATH="'+str(font)+'"',
                            str(source),str(ROOT/'overlay/port/whole/3ds/vn_text_3ds.cpp'),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
            corrupted=bytearray(pack);corrupted[-1]^=1;binary.write_bytes(corrupted)
            subprocess.run([str(exe),'expect-fallback'],check=True)
            binary.write_bytes(pack);font.write_bytes(b'wrong-font')
            subprocess.run([str(exe),'expect-fallback'],check=True)


if __name__=='__main__':unittest.main()
