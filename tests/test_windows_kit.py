import importlib.util
from pathlib import Path
import struct
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('windows_one_click',ROOT/'tools/windows/one_click.py')
kit=importlib.util.module_from_spec(spec);spec.loader.exec_module(kit)


def header(disc=0,game=b'G4BP08',revision=0):
    raw=bytearray(0x100);raw[:6]=game;raw[6]=disc;raw[7]=revision;raw[0x1c:0x20]=bytes.fromhex('c2339f3d');return raw


class WindowsKit(unittest.TestCase):
    def test_pair_uses_header_not_filename_and_leaves_roms_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);roms=root/'ROMS';roms.mkdir();a=roms/'Tên & Disc1.iso';b=roms/'Other.gcm';a.write_bytes(header(1));b.write_bytes(header(0))
            before=[kit.sha256(a),kit.sha256(b)];self.assertEqual(kit.find_pair(root),[b,a]);self.assertEqual(before,[kit.sha256(a),kit.sha256(b)])

    def test_rejects_wrong_region_revision_and_duplicate_disc(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'ROMS').mkdir();a=root/'ROMS/a.iso';b=root/'ROMS/b.iso';a.write_bytes(header());b.write_bytes(header())
            with self.assertRaises(kit.PreparationError):kit.find_pair(root)
            for data in (header(1,b'G4BE08'),header(1,revision=1),b'broken'):
                b.write_bytes(data)
                with self.assertRaises(kit.PreparationError):kit.find_pair(root)

    def test_rvz_boot_header_and_unsupported_compression(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'disc.rvz';raw=bytearray(0x200);raw[:4]=b'RVZ\1';struct.pack_into('>I',raw,12,0xdc);struct.pack_into('>II',raw,0x48,1,5);raw[0x58:0xd8]=header(1)[:0x80];path.write_bytes(raw)
            self.assertEqual(kit.read_disc(path),1)
            struct.pack_into('>I',raw,0x4c,3);path.write_bytes(raw)
            with self.assertRaises(kit.PreparationError):kit.read_disc(path)


if __name__=='__main__':unittest.main()
