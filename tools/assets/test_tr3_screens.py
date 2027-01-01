"""Synthetic screen and menu-reader checks; no game data required."""
import struct
import unittest
from unittest.mock import patch
from tr3_screens import unpack, c16, menu_entries, menu_tim, pictures
from xxh3 import xxh3


class Stream:
    """Write control bits interleaved with literal bytes as the format requires."""
    def __init__(self):
        self.data = bytearray()
        self.remaining = 0

    def bit(self, *values):
        for value in values:
            if not self.remaining:
                self.at = len(self.data)
                self.data.append(0)
                self.remaining = 8
            self.remaining -= 1
            self.data[self.at] |= value << self.remaining
        return self

    def byte(self, value):
        self.data.append(value)
        return self

    def end(self, more=0):
        return self.bit(1, 1, 1, 1).byte(0).bit(more)


class Screens(unittest.TestCase):
    def test_pack_scope_excludes_menu_archive(self):
        class Disc:
            files = {'MENU.FF': None, 'PIX/INITLOAD.RAW': None,
                     'PIXUS/LEGALUS.RAW': None, 'LEVEL.RAW': None,
                     'PIX/CREDIT01.RAW': None, 'PIX/THEEND.RAW': None,
                     'PIX/THEEND2.RAW': None, 'PIX/UNKNOWN.RAW': None}

            def __init__(self):
                self.reads = []

            def read(self, path):
                self.reads.append(path)
                if path not in {'PIX/INITLOAD.RAW', 'PIXUS/LEGALUS.RAW'}:
                    raise AssertionError('Deferred artwork must stay outside the release pack')
                return b'compressed'

        disc = Disc()
        decoded = bytes(512 * 256 * 2)
        with patch('tr3_screens.unpack', return_value=decoded), patch(
                'tr3_screens.c16', return_value=[('screen', 'art')]) as convert:
            self.assertEqual(pictures(disc), {'screen': 'art'})
            self.assertEqual(disc.reads, ['PIX/INITLOAD.RAW', 'PIXUS/LEGALUS.RAW'])
            self.assertEqual(convert.call_count, 2)
            convert.assert_called_with(decoded[8 * 1024:248 * 1024], 512, 240, opaque=True)
            self.assertEqual(pictures(disc, only={'MENU.FF'}), {})
            self.assertEqual(pictures(disc, only={'PIX/CREDIT01.RAW',
                                                 'PIX/THEEND.RAW',
                                                 'PIX/THEEND2.RAW',
                                                 'PIX/UNKNOWN.RAW'}), {})
            self.assertEqual(disc.reads, ['PIX/INITLOAD.RAW', 'PIXUS/LEGALUS.RAW'])

    def test_literal_and_end_marker(self):
        s = Stream().bit(0, 0).bit(0).byte(65).bit(0).byte(66).end()
        self.assertEqual(unpack(s.data), b'AB')

    def test_overlapping_back_reference(self):
        # A literal, then a short match of length two at distance one.
        s = Stream().bit(0, 0).bit(0).byte(65).bit(1, 1, 0).byte(0).end()
        self.assertEqual(unpack(s.data), b'AAA')

    def test_continue_block(self):
        s = Stream().bit(0, 0).end(1).bit(0).byte(65).end()
        self.assertEqual(unpack(s.data), b'A')

    def test_invalid_streams(self):
        for data in (b'', b'\x80', Stream().bit(0, 0, 1, 1, 0).byte(0).data):
            with self.assertRaises(ValueError):
                unpack(data)
        s = Stream().bit(0, 0).bit(0).byte(65).end()
        with self.assertRaises(ValueError):
            unpack(s.data, limit=0)
        with self.assertRaises(ValueError):
            unpack(s.data[:-1])

    def test_c16_hash_before_colour_normalization(self):
        pixels = struct.pack('<278H', *([0x8001] * 278))
        results = list(c16(pixels, 278, 1, x=704, opaque=True))
        self.assertEqual(len(results), 2)
        self.assertIn('%016X-278x1-0-0-278x1' % xxh3(pixels), results[0][0])
        self.assertIn('-64-0-214x1.png', results[1][0])
        self.assertEqual(results[1][1], (214, 1, False, [1] * 214))

    def test_menu_stp_modes_and_visible_black(self):
        colours = [0, 0x8000, 0x8001, 1]
        results = list(c16(struct.pack('<4H', *colours), 4, 1))
        self.assertEqual(len(results), 2)
        self.assertIn('texupload-C16-', results[0][0])
        self.assertIn('texupload-STC16-', results[1][0])
        self.assertEqual(results[0][1], (4, 1, False, colours))
        self.assertEqual(results[1][1], (4, 1, True, colours))

    def test_shared_palette_for_page_parts(self):
        pixels = struct.pack('<512H', *range(512))
        results = list(c16(pixels, 512, 1))
        self.assertEqual(results[0][1][3], list(range(512)))
        self.assertGreater(len(set(results[0][1][3])), 256)
        self.assertEqual(results[0][1][3][256:], results[1][1][3])
        self.assertEqual(results[0][1][3][0], 0)

    def test_indexed_tim(self):
        palette = struct.pack('<256H', 0, 0x8001, *([2] * 254))
        tim = (struct.pack('<III4H', 16, 9, 524, 0, 480, 256, 1) + palette +
               struct.pack('<I4H2B', 14, 768, 196, 1, 1, 0, 1))
        results = list(menu_tim(tim))
        self.assertEqual(len(results), 1)
        self.assertIn('texupload-STP8-', results[0][0])
        self.assertIn('%016X-1x1-0-0-2x1-P0-1' % xxh3(palette[:4]), results[0][0])
        self.assertEqual(results[0][1], (2, 1, True, [0, 0x8001]))

    def test_c16_tim_and_archive_bounds(self):
        tim = struct.pack('<III4H2H', 16, 2, 16, 512, 0, 2, 1, 1, 2)
        archive = bytearray(4096)
        struct.pack_into('<I32sII', archive, 0, 1, b'Picture', 1, 1)
        archive[2048:2048 + len(tim)] = tim
        entries = list(menu_entries(archive))
        self.assertEqual(entries[0][0], 'Picture')
        self.assertEqual(list(menu_tim(entries[0][1]))[0][1], (2, 1, False, [1, 2]))
        for data in (b'', archive[:3000]):
            with self.assertRaises(ValueError):
                list(menu_entries(data))
        with self.assertRaises(ValueError):
            list(menu_tim(tim[:-1]))
        self.assertEqual(list(menu_tim(b'BS video')), [])


if __name__ == '__main__':
    unittest.main()
