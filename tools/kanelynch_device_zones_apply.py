#!/usr/bin/env python3
"""kanelynch-nx (2026-12-05): moves Renut's CDevice offsets from Beautiful Katamari's layout (XDK 2.0.5632) to Kane &
Lynch's (XDK 2.0.6132) by the zones tools/kanelynch_device_offsets_recover.py found (docs/kanelynch-notes.md, "Renut at
Kane & Lynch's Direct3D"). One-off: it rewrites the offset tokens of the listed lines (the sites a scan of the device
accessors, `bytes +` / `device +` and the offset constants found, and the ones read by hand), appends
`// kanelynch-nx: X->Y` to each changed line, and prints every change. Lines already carrying `kanelynch-nx:` are
skipped, so a second run changes nothing.

  python -P tools/kanelynch_device_zones_apply.py [--dry-run]
"""
import argparse
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu')

# Katamari offset -> shift (K&L = Katamari + shift).
def shift(y):
    if y <= 10943:
        return 0
    if 11764 <= y <= 13180:
        return 8
    if 13184 <= y <= 13428:
        return 16
    if 13480 <= y <= 21560:
        return 24
    if y in (21672, 22244, 22248):
        return 28
    if y == 22264:
        return 36
    raise ValueError(y)

SPECIAL = {('d3d/d3d.h', 0x5700): 0x5780}  # kDeviceAllocSize: the game's cleared size (Direct3D_CreateDevice `li r5,22400`)
NOT_OFFSETS = {0x3FFF, 16383, 16384, 0x3C00}

# (file under gpu/, line, why); the scan's sites and the hand-found ones.
SITES = """
d3d/d3d.h 218 272 277 278 279 280 281 282 283 284 285 288 299 301 305 309 311 314
d3d/d3d_native.h 83 408 409 419 420 421 422 423 424 425 426 427 428 429 430 431 432 433 434 435 436 437 438
d3d/d3d_native_state.cpp 36 37 38 39 40 41 42 43 44 45 46 47 52 53 54 55 60 1285 1863 1864 1865
d3d/hooks/device.cpp 158 160 163 170 171 172 173 179 183 184 243 272 273 275 276 278 279 280 281 282 283 284 285 287 288 289 290 291 295 296 297 350 351 352 353 372 374 411 829 831 834 836 868 870 871 872 930 931 939 942 1215 1216 1217 1218 1328 1329 1333
d3d/hooks/draw.cpp 428 457 459 460 461 464 467 520 539 540 558 629
d3d/hooks/resource.cpp 730
d3d/hooks/state.cpp 91 92
render/draw.cpp 12167
render/draw.h 272 296 300
"""
TOKEN = re.compile(r'(?<![\w.])(0x[0-9A-Fa-f]+|\d+)(u?)(?![\w.])')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    total = 0
    for row in SITES.strip().splitlines():
        rel, *nums = row.split()
        path = os.path.join(ENGINE, *rel.split('/'))
        text = open(path, encoding='utf-8', newline='').read()
        nl = '\r\n' if '\r\n' in text else '\n'
        lines = text.split(nl)
        for n in map(int, nums):
            line = lines[n - 1]
            if 'kanelynch-nx:' in line:
                continue
            cut = line.find('//')
            code, comment = (line, '') if cut < 0 else (line[:cut], line[cut:])
            changes = []

            def sub(m):
                tok, suffix = m.group(1), m.group(2)
                v = int(tok, 0)
                if not (10944 <= v < 0x5800) or v in NOT_OFFSETS:
                    return m.group(0)
                new = SPECIAL[(rel, v)] if (rel, v) in SPECIAL else v + shift(v)
                if new == v:
                    return m.group(0)
                out = ('0x%X' % new) if tok.lower().startswith('0x') else str(new)
                changes.append('%s->%s' % (tok, out))
                return out + suffix
            code2 = TOKEN.sub(sub, code)
            if not changes:
                print('  no change: %s:%d  %s' % (rel, n, line.strip()[:120]))
                continue
            tag = '// kanelynch-nx: ' + ', '.join(changes)
            lines[n - 1] = (code2 + comment + ('  ' if comment else '') + tag) if comment else (code2.rstrip() + '  ' + tag)
            total += len(changes)
            print('%s:%d  %s' % (rel, n, ', '.join(changes)))
        if not a.dry_run:
            open(path, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    print(total, 'offsets moved')


if __name__ == '__main__':
    main()
