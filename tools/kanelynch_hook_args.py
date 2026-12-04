#!/usr/bin/env python3
"""kanelynch-nx (2026-12-05): each registered Renut hook's C++ parameters against the argument registers its Kane &
Lynch function reads (XDK 2.0.6132, D3D9LTCG: a specialised function drops arguments that are always the same, so the
hook would read a register the game never set).

The hook's registers, as the hook macro hands them over: integer parameters take r3, r4, ... in order, floats and
doubles f1, f2, ... (independently: a hook whose game function skips a general register for its float, as the 360
compiler does, declares a placeholder for it, D3DDevice_Clear_hook's `z_slot`). Parameters past r10 are on the stack. The function's reads: tools/arg_regs_compare.py's entry_reads (r3-r10 / f1-f13 read before written, up to
the first call or branch out; an approximation). Printed: the hooks whose function reads a register the hook has no
parameter for (`more`), or does not read one the hook takes (`fewer`: an LTCG-dropped argument, or one the function
reads past its first call). Raw hooks are checked by hand.

  python -I tools/kanelynch_hook_args.py [--all]
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renut_sigmatch import load_tree  # noqa: E402
import reg_liveness as rl  # noqa: E402
from arg_regs_compare import entry_reads  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, 'app', 'src', 'renut_engine', 'gpu', 'd3d', 'hooks')
LINE = re.compile(r'^\s*BANJO_RENUT_(?:HOOK|HOOK_SHARED)\((sub_[0-9A-F]{8}),\s*([\w:]+)(?:<[^>]*>)?\);\s*(?://\s*(\w+))?')


def signatures(text):
    sigs = {}
    for m in re.finditer(r'(?:^|\n)(?:static\s+|inline\s+)*[\w:<>*&\s]+?\b(\w+)\s*\(([^()]*)\)\s*(?:const\s*)?\{', text):
        name, params = m.group(1), m.group(2).strip()
        if name in ('if', 'for', 'while', 'switch', 'return'):
            continue
        sigs.setdefault(name, params)
    return sigs


def regs(params):
    out = 0
    g, f = 3, 1
    if not params or params == 'void':
        return out
    for p in params.split(','):
        p = p.strip()
        t = p.rsplit(None, 1)[0] if ' ' in p else p
        if re.search(r'\b(float|double)\b', t) and '*' not in t:
            out |= rl.F(f)
            f += 1
        else:
            out |= rl.R(g)
            g += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--all', action='store_true')
    a = ap.parse_args()
    text = ''
    lines = []
    for name in sorted(os.listdir(HOOKS)):
        if name.endswith(('.cpp', '.h')):
            t = open(os.path.join(HOOKS, name), encoding='utf-8').read()
            text += '\n' + t
            lines += t.splitlines()
    sigs = signatures(text)
    T = load_tree(os.path.join(ROOT, 'app', 'generated'))
    same = odd = 0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        sub, fn, d3d = m.group(1), m.group(2).split('::')[-1], m.group(3) or ''
        if fn not in sigs:
            print(f'?     {d3d:48} {sub} {fn}: no definition found')
            continue
        if sub not in T:
            print(f'?     {d3d:48} {sub}: not in the generated tree')
            continue
        want = regs(sigs[fn])
        got = entry_reads(T[sub][4])
        if want == got:
            same += 1
            if a.all:
                print(f'same  {d3d:48} {sub}: {" ".join(rl.reg_names(got))}')
            continue
        odd += 1
        more, fewer = got & ~want, want & ~got
        print(f'{"MORE " if more else "fewer"} {d3d:48} {sub} {fn}({sigs[fn]}): reads {" ".join(rl.reg_names(got)) or "-"}'
              + (f'; not taken: {" ".join(rl.reg_names(more))}' if more else '')
              + (f'; not read: {" ".join(rl.reg_names(fewer))}' if fewer else ''))
    print(f'# {same} as the signature, {odd} different', file=sys.stderr)


if __name__ == '__main__':
    main()
