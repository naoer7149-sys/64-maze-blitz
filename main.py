import sys

# Fastest Python solver for 64-Maze Blitz: flattened bitset BFS.
# Grid encoded as one Python int, bit r*C+c. One BFS level = a few
# big-int shifts/ors on C-implemented ints, no per-cell Python loop.
# Parsing is also C-speed: rows are translated to '0'/'1' strings and
# int(..., 2) builds each row mask; S/E are found with str.find.

_TRANS = str.maketrans({'#': '0', '.': '1', 'S': '1', 'E': '1'})

def solve():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    t = int(next(it))
    out = []
    cache = {}
    for _ in range(t):
        R = int(next(it)); C = int(next(it))
        rows = [next(it).decode() for _ in range(R)]
        s = -1; e = -1
        open_mask = 0
        for r, row in enumerate(rows):
            # row mask, bit c = column c (row reversed so int(...,2) aligns)
            open_mask |= int(row[::-1].translate(_TRANS), 2) << (r * C)
            j = row.find('S')
            if j >= 0:
                s = r * C + j
            j = row.find('E')
            if j >= 0:
                e = r * C + j
        if s == e:
            out.append('0')
            continue
        key = (R, C)
        masks = cache.get(key)
        if masks is None:
            not_first = 0
            not_last = 0
            seg = (1 << (C - 1)) - 1 if C > 1 else 0
            for r in range(R):
                base = r * C
                not_first |= seg << (base + 1)
                not_last |= seg << base
            masks = (not_first, not_last)
            cache[key] = masks
        not_first, not_last = masks
        f = 1 << s
        vis = f
        tgt = 1 << e
        d = 0
        om = open_mask
        while f:
            if f & tgt:
                break
            f = (((f << 1) & not_first) | ((f >> 1) & not_last) | (f << C) | (f >> C)) & om & ~vis
            d += 1
            vis |= f
        else:
            d = -1
        out.append(str(d if f else -1))
    sys.stdout.write('\n'.join(out))

if __name__ == '__main__':
    solve()
