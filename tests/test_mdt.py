import importlib.util
from pathlib import Path
import struct
import unittest

spec = importlib.util.spec_from_file_location('inventory', Path(__file__).resolve().parents[1] / 'tools/localization/inventory_game.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class MdtBounds(unittest.TestCase):
    def test_preserves_control_words_and_alignment(self):
        message = bytes.fromhex('0000000500010080000300a000010000')
        data = struct.pack('>3I', 7, 1, 12) + message
        self.assertEqual(m.english_block(data), [message])

    def test_selects_only_english_of_six_languages(self):
        blocks = [struct.pack('>3I', 0, 1, 12) + struct.pack('>2H', 0x80+i, 1) for i in range(6)]
        offsets = [28 + i * 16 for i in range(6)]
        data = struct.pack('>7I', 6, *offsets) + b''.join(blocks)
        self.assertEqual(m.english_block(data), [struct.pack('>2H', 0x81, 1)])

    def test_rejects_out_of_bounds_offsets(self):
        with self.assertRaises(ValueError): m.english_block(struct.pack('>3I', 0, 1, 0xffff))


if __name__ == '__main__': unittest.main()
