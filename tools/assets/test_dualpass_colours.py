"""Synthetic long-palette standalone checks; all picture bytes stay in memory."""
import unittest
from unittest.mock import patch
import zlib
import dualpass as d


def drawing():
    # 300 distinct words, each a 3x3 block so its interior has an exact colour.
    words = [0, 0x8000, 0x8001] + list(range(1, 298))
    w, h = 60, 45
    colours = [words[(y // 3) * 20 + x // 3] for y in range(h) for x in range(w)]
    pal = sorted(set(colours))
    indices = {c: i for i, c in enumerate(pal)}
    art = d.texture(w, h, [indices[c] for c in colours], pal)
    return art, words


def pass_one(art):
    images = {}
    def capture(path, w, h, rgba):
        images[path] = w, h, bytes(rgba)
    names = [('opaque', None, False), ('stp', None, True)]
    with patch.object(d, 'png', side_effect=capture):
        alpha = d.texture_1((art, '', names))
    return names, alpha, images


def double_pixels(w, h, pixels, channels):
    return b''.join(b''.join(pixels[(y * w + x) * channels:(y * w + x + 1) * channels] * 2
                            for x in range(w)) * 2 for y in range(h))


class LongPalette(unittest.TestCase):
    def test_first_pass_exact_block_interiors_and_alpha(self):
        a, words = drawing()
        self.assertGreater(len(a.pal), 256)
        self.assertEqual(a.follow, 0)
        self.assertFalse(a.redraw)
        names, alphas, images = pass_one(a)
        for (name, _, semi), alpha in zip(names, alphas):
            w, h, rgba = images[name]
            self.assertEqual((w, h), (a.w * 4, a.h * 4))
            self.assertEqual(rgba[3::4], zlib.decompress(alpha))
            for i, word in enumerate(words):
                x, y = ((i % 20) * 3 + 1) * 4 + 1, ((i // 20) * 3 + 1) * 4 + 1
                at = (y * w + x) * 4
                expected_alpha = 0 if word == 0 else 143 if semi and word & 0x8000 else 255
                self.assertEqual(rgba[at:at + 4], d.c16(word)[:3] + bytes([expected_alpha]))

    def test_long_palette_few_used_indices_and_alternate_palette(self):
        # Exercise the existing <=256-used-values translation optimization too.
        pal = list(range(600)) + [0x8000]
        a = d.texture(4, 4, (0, 599, 600, 599) * 4, pal)
        changed = list(pal)
        changed[599] = 0x7fff
        images = {}
        with patch.object(d, 'png', side_effect=lambda p, w, h, b: images.setdefault(p, bytes(b))):
            alpha = d.texture_1((a, '', [('alternate', changed, True)]))
        self.assertEqual(len(alpha), 1)
        self.assertIn(d.c16(0x7fff)[:3], images['alternate'])
        self.assertIn(143, zlib.decompress(alpha[0]))
        self.assertIn(0, zlib.decompress(alpha[0]))

    def test_second_pass_page_path_and_guards(self):
        a, _ = drawing()
        names, alphas, first = pass_one(a)
        pages = {}
        with patch.object(d, 'PAGE', 256), patch.object(d, 'png', side_effect=lambda p, w, h, b: pages.setdefault(p, (w, h, 4, bytes(b)))):
            layout = d.pages([a])
            self.assertEqual(layout, [[(0, 0, 0)]])
            d.write_page(('src', [(a, 0, 0)]))
            sw, sh, sc, small = pages['src']
            pages['dst'] = sw * 2, sh * 2, sc, double_pixels(sw, sh, small, 4)
            with patch.object(d, 'read_png', side_effect=pages.__getitem__):
                result = d.read_page(('src', 'dst', [(0, a, 0, 0)]))
            self.assertIsNotNone(result[0][1])
            rows = result[0][1]
            output = {}
            with patch.object(d, 'png', side_effect=lambda p, w, h, b: output.setdefault(p, bytes(b))):
                self.assertEqual(d.texture_2((a, '', names, alphas, rows, None)), 2)
            for name, _, _ in names:
                self.assertEqual(len(output[name]), a.w * a.h * 16 * 4)
                self.assertEqual(output[name][3::4], first[name][2][3::4])
            # Keep the real damaged-output check: synthetic corrupt output fails.
            pages['dst'] = sw * 2, sh * 2, sc, b'\xff' * (sw * sh * 16)
            with patch.object(d, 'read_png', side_effect=pages.__getitem__):
                self.assertIsNone(d.read_page(('src', 'dst', [(0, a, 0, 0)]))[0][1])
        with patch.object(d, 'PAGE', 16):
            with self.assertRaises(ValueError):
                d.pages([a])

    def test_repeated_tile_joint(self):
        w, h = 32, 18
        colours = list(range(1, w * h + 1))
        for y in range(h):
            colours[y * w + w - 1] = colours[y * w]
        pal = sorted(set(colours))
        index = {c: i for i, c in enumerate(pal)}
        single = d.texture(w, h, [index[c] for c in colours], pal)
        repeated = [c for y in range(h) for c in colours[y * w:(y + 1) * w] * 2]
        double = d.texture(w * 2, h, [index[c] for c in repeated], pal)
        self.assertGreater(len(pal), 256)
        self.assertTrue(single.more[0])
        self.assertTrue(double.more[0])
        def assert_repeat(first, second, width, height, channels):
            stride = width * channels
            for y in range(height):
                self.assertEqual(second[y * stride * 2:(y * 2 + 1) * stride], first[y * stride:(y + 1) * stride])
                self.assertEqual(second[(y * 2 + 1) * stride:(y + 1) * stride * 2], first[y * stride:(y + 1) * stride])

        assert_repeat(pass_one(single)[2]['opaque'][2], pass_one(double)[2]['opaque'][2], w * 4, h * 4, 4)
        padded = [b''.join(d.before(a)) for a in (single, double)]
        cropped = [b''.join(d.inside(rgb, (a.w + 2 * d.edge(a)) * 2, a, 2, 3))
                   for a, rgb in zip((single, double), padded)]
        assert_repeat(*cropped, w * 2, h * 2, 3)
        finished = [b''.join(d.after((a, double_pixels((a.w + 2 * d.edge(a)) * 2,
                     (a.h + 2 * d.edge(a)) * 2, rgb, 3))))
                    for a, rgb in zip((single, double), padded)]
        assert_repeat(*finished, w * 4, h * 4, 4)


if __name__ == '__main__':
    unittest.main()
