#!/usr/bin/env python3
"""kanelynch-nx (2026-12-20): two console logs' 10 s frame pacing reports side by side, aligned at the first mention
of a level file (the mission's load), and their totals over the time both cover.

  python tools/console_ab_compare.py A.log B.log [--level M01A_Main.zip] [--names A B]
"""
import re, sys
from datetime import datetime

LINE = re.compile(r'^\[(\S+ \S+)\].*frame pacing \(blur-nx, for 1 % lows\), ([\d.]+) s: (\d+) game frames, mean ([\d.]+) ms'
                  r'.*?1 % low ([\d.]+) fps.*?render thread busy: mean ([\d.]+).*?GPU: mean ([\d.]+)')


def windows(path, level):
    t0, out = None, []
    for line in open(path, encoding='utf-8', errors='replace'):
        if t0 is None and level in line:
            t0 = datetime.strptime(line[1:24], '%Y-%m-%d %H:%M:%S.%f')
        m = LINE.match(line)
        if m and t0 is not None:
            t = datetime.strptime(m.group(1), '%Y-%m-%d %H:%M:%S.%f')
            out.append(dict(t=(t - t0).total_seconds(), secs=float(m.group(2)), frames=int(m.group(3)),
                            low=float(m.group(5)), render=float(m.group(6)), gpu=float(m.group(7))))
    return out


def main():
    a = sys.argv[1:]
    level = 'M01A_Main.zip'
    names = ['A', 'B']
    if '--level' in a:
        i = a.index('--level'); level = a[i + 1]; del a[i:i + 2]
    if '--names' in a:
        i = a.index('--names'); names = a[i + 1:i + 3]; del a[i:i + 3]
    runs = [windows(p, level) for p in a[:2]]
    end = min(r[-1]['t'] for r in runs)
    print(f'aligned at the first {level}; both cover {end:.0f} s after it')
    print(f"{'s':>5} | {names[0]:>24} | {names[1]:>24}")
    for i in range(max(len(r) for r in runs)):
        cells = []
        for r in runs:
            w = r[i] if i < len(r) else None
            cells.append(f"{w['frames'] / w['secs']:5.1f} fps 1%{w['low']:5.1f} gpu{w['gpu']:5.2f}" if w else '')
        t = runs[0][i]['t'] if i < len(runs[0]) else runs[1][i]['t']
        print(f'{t:5.0f} | {cells[0]:>24} | {cells[1]:>24}')
    print()
    for n, r in zip(names, runs):
        ws = [w for w in r if w['t'] <= end + 0.5]
        fr, se = sum(w['frames'] for w in ws), sum(w['secs'] for w in ws)
        play = [w for w in ws if w['frames'] / w['secs'] < 59]  # windows below the cap: the game's own work shows
        pf, ps = sum(w['frames'] for w in play), sum(w['secs'] for w in play)
        rmean = sum(w['render'] * w['frames'] for w in ws) / fr
        gmean = sum(w['gpu'] * w['frames'] for w in ws) / fr
        print(f'{n}: {len(ws)} windows, {fr / se:.2f} fps overall; {len(play)} windows under 59 fps: {pf / ps:.2f} fps; '
              f'mean of the 1 % lows {sum(w["low"] for w in ws) / len(ws):.2f}; render thread {rmean:.2f} ms, '
              f'GPU {gmean:.2f} ms a frame')


if __name__ == '__main__':
    main()
