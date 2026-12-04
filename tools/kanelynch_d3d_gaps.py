#!/usr/bin/env python3
"""kanelynch-nx (2026-12-05): Renut hooks the signature tables did not place, placed by link order.

The XDK's Direct3D library is linked in the same order in every game. tools/xdk_sigmatch.py find gives a lead for most
of Renut's hooks (Kane & Lynch is XDK 2.0.6132; the tables are 2.0.5632 Katamari's and 2.0.6534 Poker Smash's). For a
hook with no lead, this lists the functions of Kane & Lynch between the leads of its nearest placed neighbours in the
table's own order, with their instruction counts against the table's count, for the hand check.

  python tools/kanelynch_d3d_gaps.py TABLE.json FIND.txt [NAME ...]
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xdk_sigmatch import sizes  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    table = json.load(open(sys.argv[1]))
    leads = {}
    for line in open(sys.argv[2]):
        m = re.match(r'(\S+)\s+([0-9A-F]{8})\s+\(a lead', line)
        if m:
            leads[m.group(1)] = int(m.group(2), 16)
    want = set(sys.argv[3:])
    sz = sizes(os.path.join(ROOT, 'app', 'generated'))  # {addr: instruction count}
    funcs = sorted(sz)
    order = sorted(table, key=lambda n: int(table[n]['address'], 16))
    for i, name in enumerate(order):
        if name in leads or (want and name not in want):
            continue
        ra = int(table[name]['address'], 16)
        before = next(((n, leads[n]) for n in reversed(order[:i]) if n in leads), None)
        after = next(((n, leads[n]) for n in order[i + 1:] if n in leads), None)
        lo = before[1] if before else 0
        hi = after[1] if after else 0xFFFFFFFF
        cands = [f for f in funcs if lo < f < hi]
        print('%s  (ref %08X, %s instructions)' % (name, ra, table[name]['instructions']))
        print('   between %s %s and %s %s: %d functions' % (
            before[0] if before else '-', '%08X' % lo, after[0] if after else '-', '%08X' % hi, len(cands)))
        if lo > hi:
            print('   (the neighbours are out of order here: LTCG moved one)')
        n = int(table[name]['instructions'])
        best = sorted(cands, key=lambda f: abs(sz[f] - n))[:6]
        print('   closest in size: ' + ', '.join('%08X (%d)' % (f, sz[f]) for f in best))


if __name__ == '__main__':
    sys.exit(main())
