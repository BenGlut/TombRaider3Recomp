"""Synthetic geometry/colour/alpha checks; real GPU proof is a separate one-screen gate."""
import struct
import unittest
import zlib
from unittest.mock import patch
import dualpass as d
import dualpass_tiles as tiles
from tr3_screens import c16


def art(w=512, h=17):
    colours = [0 if x == 0 else 0x8000 if x == 1 else
               ((x * 31 + y * 11) % 600 + 1)
               for y in range(h) for x in range(w)]
    palette = tuple(sorted(set(colours)))
    at = {c: n for n, c in enumerate(palette)}
    return d.texture(w, h, [at[c] for c in colours], palette)


def synthetic_inference(a):
    rows = d.before(a)
    enlarged = []
    for row in rows:
        out = b''.join(row[x:x + 3] * 2 for x in range(0, len(row), 3))
        enlarged.extend((out, out))
    return d.after((a, b''.join(enlarged)))


class Tiles(unittest.TestCase):
    def test_untiled_oversize_still_rejected(self):
        self.assertEqual(d.PAGE, 1024)
        with self.assertRaisesRegex(ValueError, 'larger than a page'):
            d.pages([art()])

    def test_small_path_keeps_objects_pages_and_rows(self):
        original = [art(16, 16), art(32, 8)]
        work, groups = tiles.expand(original, d.PAGE, d.edge, d.wide, d.Art)
        self.assertIs(work, original)
        self.assertIsNone(groups)
        self.assertEqual(d.pages(work), d.pages(original))
        rows = {0: [b'unchanged']}
        self.assertIs(tiles.restore(rows, original, groups), rows)

    def test_new_batch_cannot_change_existing_atlas_bytes(self):
        old = [art(16, 16), art(32, 8)]
        screen = art()
        screen.inference_batch = 1
        combined, groups = tiles.expand(old + [screen], d.PAGE, d.edge, d.wide, d.Art)
        pages = tiles.atlases(combined, d.pages)
        self.assertEqual(pages[:len(d.pages(old))], d.pages(old))
        captured = []
        with patch.object(d, 'png', side_effect=lambda path, w, h, data: captured.append(data)):
            d.write_page(('old', [(old[n], x, y) for n, x, y in d.pages(old)[0]]))
            d.write_page(('mixed', [(combined[n], x, y) for n, x, y in pages[0]]))
        self.assertEqual(captured[0], captured[1])
        for page in pages:
            self.assertEqual(len({getattr(combined[n], 'inference_batch', 0) for n, _, _ in page}), 1)

    def test_tiles_keep_palette_indices_and_real_neighbours(self):
        a = art()
        work, groups = tiles.expand([a], d.PAGE, d.edge, d.wide, d.Art)
        self.assertEqual([(x, y, w, h) for _, x, y, w, h in groups[0]],
                         [(0, 0, 256, 17), (256, 0, 256, 17)])
        self.assertGreater(len(a.pal), 256)
        for child in work:
            self.assertIs(child.pal, a.pal)
            self.assertEqual(d.edge(child), 12)
            self.assertLessEqual(max(child.w + 24, child.h + 24) * 2, d.PAGE)
        for y in range(a.h):
            self.assertEqual(tuple(work[0].px[y * 256:(y + 1) * 256]) +
                             tuple(work[1].px[y * 256:(y + 1) * 256]),
                             tuple(a.px[y * 512:(y + 1) * 512]))
            width = 256 + 24
            row = (y + 12) * width
            full = d.wide(a)
            expected = full[(y + 8) * (512 + 16) + 8 + 256:
                            (y + 8) * (512 + 16) + 8 + 268]
            self.assertEqual(work[0].around[row + 12 + 256:row + 12 + 268], expected)
            expected = full[(y + 8) * (512 + 16) + 8 + 244:
                            (y + 8) * (512 + 16) + 8 + 256]
            self.assertEqual(work[1].around[row:row + 12], expected)

    def test_synthetic_inference_has_no_seam_or_colour_change(self):
        a = art()
        work, groups = tiles.expand([a], d.PAGE, d.edge, d.wide, d.Art)
        restored = tiles.restore({n: synthetic_inference(child) for n, child in enumerate(work)}, [a], groups)
        self.assertEqual(restored[0], synthetic_inference(a))

    def test_full_dimensions_coordinates_and_alpha_are_restored(self):
        a = art()
        work, groups = tiles.expand([a], d.PAGE, d.edge, d.wide, d.Art)
        full = [b''.join(bytes((x % 256, y % 256, (x + y) % 256,
                               (0, 143, 255)[(x + y) % 3]))
                        for x in range(a.w * 4)) for y in range(a.h * 4)]
        results = {k: [row[x * 16:(x + w) * 16] for row in full[y * 4:(y + h) * 4]]
                   for k, x, y, w, h in groups[0]}
        self.assertEqual(tiles.restore(results, [a], groups)[0], full)
        with self.assertRaisesRegex(ValueError, 'missing inference tile'):
            tiles.restore({0: results[0]}, [a], groups)
        with self.assertRaisesRegex(ValueError, 'dimensions'):
            tiles.restore({0: results[0][:-1], 1: results[1]}, [a], groups)
        self.assertIsNone(tiles.restore({0: results[0], 1: None}, [a], groups)[0])
        overlap = [[groups[0][0], (1, 128, 0, 256, 17)]]
        with self.assertRaisesRegex(ValueError, 'overlap'):
            tiles.restore(results, [a], overlap)
        gap = [[groups[0][0], (1, 257, 0, 255, 17)]]
        shortened = {0: results[0], 1: [row[16:] for row in results[1]]}
        with self.assertRaisesRegex(ValueError, 'cover'):
            tiles.restore(shortened, [a], gap)

    def test_whole_upload_name_and_final_pass_one_alpha_stay_intact(self):
        a = art()
        raw = struct.pack('<%dH' % (a.w * a.h), *[a.pal[i] for i in a.px])
        name, (w, h, semi, _) = next(c16(raw, a.w, a.h))
        self.assertIn('-512x17-0-0-512x17.png', name)
        names = [(name, None, semi)]
        alpha = bytes((0, 143, 255)[n % 3] for n in range(w * h * 16))
        output = []
        with patch.object(d, 'write_texture', side_effect=lambda path, original, rgba:
                          output.append((path, original, bytes(rgba)))):
            d.texture_2((a, '/private-probe', names, [zlib.compress(alpha)],
                         [b'\1\2\3\xff' * (w * 4) for _ in range(h * 4)], None))
        self.assertIs(output[0][1], a)
        self.assertTrue(output[0][0].endswith(name))
        self.assertEqual(output[0][2][3::4], alpha)
        self.assertEqual(len(output[0][2]), w * h * 64)


if __name__ == '__main__':
    unittest.main()
