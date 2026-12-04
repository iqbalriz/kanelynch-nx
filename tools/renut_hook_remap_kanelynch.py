#!/usr/bin/env python3
"""kanelynch-nx (2026-12-05): moves Renut's hook table (app/src/renut_engine/gpu/d3d/hooks/*.cpp, at Beautiful
Katamari's addresses, XDK 2.0.5632) to Kane & Lynch's functions (XDK 2.0.6132). One-off per hook state of the tree;
docs/kanelynch-notes.md, "Renut at Kane & Lynch's Direct3D", has the method and the evidence.

Each hook line names its D3D function in its first comment (`BANJO_RENUT_HOOK(sub_X, F_hook);  // <D3D name>  // ...`).
Sources for that name, in this order:
  1. tools/renut_hook_map_kanelynch.txt: `<D3D name> <K&L address or -> <evidence>` written by hand (they win;
     `-` = not linked here, leave unhooked);
  2. out/renut_map/state_hooks.json: the render / sampler state getters and setters placed from K&L's state tables;
  3. the signature leads: out/renut_map/find_6534.txt (Poker Smash's table, the nearer XDK), then find_5632.txt
     (Katamari's).
A hooked line none of them maps becomes BANJO_RENUT_UNHOOKED_* (compiled, registered nowhere: a Katamari address is
another function here). Lines Katamari left unhooked stay unhooked; the report lists any that have a K&L lead, for a
look by hand. Two hooks may not map to one address: the second is left unhooked and reported. Lines with no D3D name
(the tiling raw hooks) are left for hand edits and reported.

  python -P tools/renut_hook_remap_kanelynch.py [--dry-run]
"""
import argparse
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu', 'd3d', 'hooks')
MAP = os.path.join(ROOT, 'out', 'renut_map')
LINE = re.compile(r'^(\s*)BANJO_RENUT_(UNHOOKED_)?(HOOK|HOOK_SHARED|HOOK_RAW|HOOK_RAW_SHARED)\((sub_[0-9A-Za-z_]+)([,)])(.*)$')
NAME = re.compile(r'^[^/]*;\s*//\s*([A-Za-z0-9_]+)\b')
TAG = '// kanelynch-nx:'


def leads(path, xdk):
    out = {}
    for line in open(path):
        m = re.match(r'(\S+)\s+([0-9A-F]{8})\s+\(a lead', line)
        if m:
            out[m.group(1)] = (f'sub_{m.group(2)}', f'XDK {xdk} signature lead')
    return out


def load():
    hand = {}
    for line in open(os.path.join(ROOT, 'tools', 'renut_hook_map_kanelynch.txt'), encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        name, addr, why = line.split(None, 2)
        hand[name] = (None if addr == '-' else f'sub_{addr.upper()}', 'by hand: ' + why.strip())
    states = {k: (f'sub_{v.upper()}', "K&L's state table") for k, v in
              json.load(open(os.path.join(MAP, 'state_hooks.json'))).items()}
    return hand, states, leads(os.path.join(MAP, 'find_6534.txt'), '2.0.6534'), leads(
        os.path.join(MAP, 'find_5632.txt'), '2.0.5632')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    hand, states, l6, l5 = load()
    used = {}
    report = []
    counts = {'hand': 0, 'state': 0, '6534': 0, '5632': 0, 'unhooked': 0, 'kept unhooked': 0, 'no name': 0}
    for fname in sorted(os.listdir(HOOKS)):
        if not fname.endswith('.cpp'):
            continue
        path = os.path.join(HOOKS, fname)
        text = open(path, encoding='utf-8', newline='').read()
        nl = '\r\n' if '\r\n' in text else '\n'
        lines = text.split(nl)
        changed = False
        for k, line in enumerate(lines):
            m = LINE.match(line)
            if not m or TAG in line:
                continue
            indent, unhooked, kind, old, sep, rest = m.groups()
            n = NAME.match(line)
            name = n.group(1) if n else None
            target, why, src = None, None, None
            if not name or name.startswith('katamari'):
                counts['no name'] += 1
                report.append(f'{fname:12s} {old} no D3D name: by hand')
                continue
            if name in hand:
                (target, why), src = hand[name], 'hand'
            elif name in states:
                (target, why), src = states[name], 'state'
            elif name in l6:
                (target, why), src = l6[name], '6534'
            elif name in l5:
                (target, why), src = l5[name], '5632'
            else:
                why = 'not found in either table'
            if unhooked:
                counts['kept unhooked'] += 1
                report.append(f'{fname:12s} {name:48s} unhooked in Katamari; K&L: {target or "-"} ({why})')
                continue
            if target and target in used:
                why = f'{target} already taken by {used[target]}'
                target = None
            if target:
                used[target] = name
                counts[src] += 1
                new = f'{indent}BANJO_RENUT_{kind}({target}{sep}{rest}  {TAG} Katamari {old}, {why}'
            else:
                counts['unhooked'] += 1
                new = f'{indent}BANJO_RENUT_UNHOOKED_{kind}({old}{sep}{rest}  {TAG} not hooked ({why})'
            report.append(f'{fname:12s} {name:48s} {old} -> {target or "-":12s} {why}')
            if new != line:
                lines[k] = new
                changed = True
        if changed and not a.dry_run:
            open(path, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    out = os.path.join(MAP, 'remap_report.txt')
    open(out, 'w').write('\n'.join(report) + '\n')
    print(counts, 'report:', out)


if __name__ == '__main__':
    main()
