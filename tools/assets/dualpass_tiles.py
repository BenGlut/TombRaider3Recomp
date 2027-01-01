"""Bound oversized standalone inference; preserve whole-art identity and final coordinates."""


def expand(arts, page, edge, wide, art_type, reach=12):
    def oversized(a):
        return not a.small and max(a.w + 2 * edge(a), a.h + 2 * edge(a)) * 2 > page

    if not any(oversized(a) for a in arts):
        return arts, None
    work = []
    groups = []
    for a in arts:
        if not oversized(a):
            groups.append([(len(work), 0, 0, a.w, a.h)])
            work.append(a)
            continue
        if a.follow or a.kinds or not isinstance(a.more, tuple) or len(a.more) != 2:
            raise ValueError('oversized inference requires an independent standalone palette')
        border = max(edge(a), reach)
        step = min(256, (page // 2 - 2 * border) // 16 * 16)
        if step < 16:
            raise ValueError('page cannot contain a bounded inference tile with its border')
        e = edge(a)
        old_width = a.w + 2 * e
        padded = wide(a)
        source = [c for y in range(a.h) for c in
                  padded[(y + e) * old_width + e:(y + e) * old_width + e + a.w]]
        across, down = a.more
        coord = lambda v, n, wrap: v % n if wrap else min(max(v, 0), n - 1)
        parts = []
        for y in range(0, a.h, step):
            for x in range(0, a.w, step):
                w, h = min(step, a.w - x), min(step, a.h - y)
                indices = tuple(v for r in range(y, y + h)
                                for v in a.px[r * a.w + x:r * a.w + x + w])
                context = [source[coord(r, a.h, down) * a.w + coord(c, a.w, across)]
                           for r in range(y - border, y + h + border)
                           for c in range(x - border, x + w + border)]
                child = art_type(w, h, indices, a.pal, context, border,
                                 flat=a.flat, line=a.line, more=a.more)
                child.thin, child.redraw = a.thin, a.redraw
                child.inference_batch = getattr(a, 'inference_batch', 0)
                if max(w + 2 * border, h + 2 * border) * 2 > page:
                    raise ValueError('inference tile exceeds the unchanged page bound')
                parts.append((len(work), x, y, w, h))
                work.append(child)
        groups.append(parts)
    return work, groups


def atlases(arts, make_pages):
    """Keep independent source families on independent atlas pages, in stable order."""
    batches = {}
    for n, a in enumerate(arts):
        batches.setdefault(getattr(a, 'inference_batch', 0), []).append(n)
    if len(batches) <= 1:
        return make_pages(arts)
    out = []
    for batch in sorted(batches):
        indices = batches[batch]
        for page in make_pages([arts[n] for n in indices]):
            out.append([(indices[n], x, y) for n, x, y in page])
    return out


def restore(results, arts, groups):
    if groups is None:
        return results
    restored = {}
    for n, (a, parts) in enumerate(zip(arts, groups)):
        if a.small:
            continue
        if len(parts) == 1:
            restored[n] = results[parts[0][0]]
            continue
        if any(k not in results for k, *_ in parts):
            raise ValueError('missing inference tile; no partial whole image can be emitted')
        if any(results[k] is None for k, *_ in parts):
            restored[n] = None
            continue
        coverage = bytearray(a.w * a.h)
        rows = [bytearray(a.w * 16) for _ in range(a.h * 4)]
        for k, x, y, w, h in parts:
            tile = results[k]
            if not (0 <= x < x + w <= a.w and 0 <= y < y + h <= a.h):
                raise ValueError('inference tile coordinates leave the whole image')
            if len(tile) != h * 4 or any(len(row) != w * 16 for row in tile):
                raise ValueError('unexpected inference tile output dimensions')
            for r in range(y, y + h):
                start = r * a.w + x
                if any(coverage[start:start + w]):
                    raise ValueError('inference interiors overlap')
                coverage[start:start + w] = b'\1' * w
            for r, row in enumerate(tile):
                rows[y * 4 + r][x * 16:(x + w) * 16] = row
        if not all(coverage):
            raise ValueError('inference tiles do not cover the whole image')
        restored[n] = [bytes(row) for row in rows]
    return restored
