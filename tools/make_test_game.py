#!/usr/bin/env python3
"""kanelynch-nx (2026-12-05): a test game folder with stand-ins (NAME.opcm, NAME.lz4b...) in place of their originals,
made of hard links to the master copy (the same volume) and the stand-ins themselves, so the master copy is never
changed (docs/media-compression.md trap 2: never pack a linked game folder in place) and no original lies beside its
stand-in (trap 1: the plain file would win).

  python tools/make_test_game.py --game ../game --stand-ins ../out/opcm_full --out ../game_opcm

Refuses an --out that exists. For tests only: the folder is the game's data.
"""
import argparse
import os
import shutil
import sys

SUFFIXES = ('.opcm', '.lz4b', '.xmop', '.xmo', '.hevc')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', required=True)
    ap.add_argument('--stand-ins', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f'{a.out} exists: not touching it')
    stand = {}
    for dp, _, fn in os.walk(a.stand_ins):
        for n in fn:
            rel = os.path.relpath(os.path.join(dp, n), a.stand_ins)
            base = rel
            while base.lower().endswith(SUFFIXES):
                base = base[:base.rfind('.')]
            stand[os.path.normcase(base)] = rel
    linked = replaced = 0
    for dp, _, fn in os.walk(a.game):
        for n in fn:
            rel = os.path.relpath(os.path.join(dp, n), a.game)
            dst_dir = os.path.join(a.out, os.path.dirname(rel))
            os.makedirs(dst_dir, exist_ok=True)
            s = stand.pop(os.path.normcase(rel), None)
            if s:
                shutil.copyfile(os.path.join(a.stand_ins, s), os.path.join(a.out, s))
                replaced += 1
            else:
                os.link(os.path.join(a.game, rel), os.path.join(a.out, rel))
                linked += 1
    if stand:
        print('stand-ins with no original:', list(stand.values())[:5])
    print(f'{a.out}: {linked} files linked, {replaced} replaced by their stand-ins')


if __name__ == '__main__':
    main()
