#!/usr/bin/env python3
"""kanelynch-nx (2026-12-05): the functions of the generated tree that call a given function (by name, sub_X or an
import's __imp__ name), with the number of calls. For reading call chains when placing Renut's hooks by hand.

  python tools/kanelynch_callers.py NAME [NAME ...]
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEF = re.compile(r'^DEFINE_REX_FUNC\((\w+)\) \{$')


def main():
    want = sys.argv[1:]
    pats = {w: re.compile(r'\b(?:__imp__)?%s(?:\)\()?\(ctx' % re.escape(w.replace('__imp__', '')) +
                          r'|REX_INL\(%s\)' % re.escape(w)) for w in want}
    hits = {w: {} for w in want}
    for path in glob.glob(os.path.join(ROOT, 'app', 'generated', '*_recomp.*.cpp')):
        cur = None
        for line in open(path, encoding='utf-8', errors='replace'):
            m = DEF.match(line)
            if m:
                cur = m.group(1)
                continue
            for w, p in pats.items():
                if cur and p.search(line):
                    hits[w][cur] = hits[w].get(cur, 0) + 1
    for w in want:
        print('%s: %s' % (w, ', '.join('%s x%d' % (k, v) for k, v in sorted(hits[w].items())) or 'no callers'))


if __name__ == '__main__':
    sys.exit(main())
