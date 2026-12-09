#!/usr/bin/env python3
"""64-Maze Blitz: fastest Python shortest-path solver.

Grading mode (primary): the grader mounts one test case as the only file
in /input and expects the answers in /output with the same id, e.g.
reads /input/ex1-brief.in and writes /output/ex1-brief.out. Standard
input is closed in grading and standard output is not read, so a program
that only pipes answers through them writes none -- that is why this
program reads and writes files first.

Fallback: with no .in file in /input (e.g. the public sample check),
it reads the batch from standard input and prints the answers, so
`python3 main.py < sample.txt | python3 check_sample.py` still works.

Input:  T, then per maze 'R C' followed by R rows of C chars
        ('.' open, '#' wall, 'S' start, 'E' exit).
Output: one line per maze: the minimum number of 4-directional steps
        from 'S' to 'E', or -1 if unreachable.

Method: flattened bitset BFS. Grid encoded as one Python int, bit r*C+c.
One BFS level = a few big-int shifts/ors on C-implemented ints, no
per-cell Python loop. Parsing is also C-speed: rows are translated to
'0'/'1' strings and int(..., 2) builds each row mask; S/E are found
with str.find.

Input/output directories come from the environment the grader sets:
$MAKEFUN_INPUT_DIR (the mounted /input) and $MAKEFUN_OUTPUT_DIR (the
mounted /output). In a container those hold /input and /output; under
the process driver they hold the host directories. With neither set
they default to /input and /output.
"""

import os
import sys

_TRANS = str.maketrans({'#': '0', '.': '1', 'S': '1', 'E': '1'})


def solve_batch(data):
    """data: the whole batch as bytes. Returns a list of answer strings."""
    toks = data.split()
    it = iter(toks)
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
    return out


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    in_files = []
    try:
        in_files = sorted(f for f in os.listdir(in_dir) if f.endswith('.in'))
    except OSError:
        in_files = []
    if in_files:
        name = in_files[0]
        cid = name[:-3]
        with open(os.path.join(in_dir, name), 'rb') as fh:
            data = fh.read()
        answers = solve_batch(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, cid + '.out'), 'w') as fh:
            fh.write('\n'.join(answers) + '\n')
    else:
        answers = solve_batch(sys.stdin.buffer.read())
        sys.stdout.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
