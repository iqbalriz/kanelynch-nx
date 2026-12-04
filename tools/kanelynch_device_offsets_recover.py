#!/usr/bin/env python3
"""kanelynch-nx (2026-12-05): Katamari's device offsets recovered from the signature table, for Kane & Lynch's layout.

Renut's device offsets are Beautiful Katamari's (XDK 2.0.5632); Kane & Lynch is XDK 2.0.6132, and its private device
fields sit elsewhere (its setters match Poker Smash's 2.0.6534 signatures, not Katamari's). No Katamari image or
generated tree is on this PC, but tools/xdk_2.0.5632_renut_sigs.json holds, per hook, the SHA-1 of Katamari's function
with the `struct` mask, which keeps field offsets. So for a function placed in Kane & Lynch (a lead of either table) of
the same instruction count as Katamari's, this rewrites the device-range displacements of Kane & Lynch's words by
candidate shifts (Katamari = K&L - shift, the shift non-decreasing with the offset: fields only grow) and hashes: equal
to Katamari's hash = Katamari's offset of each of those fields, exactly.

Writes one line per recovered pair `<K&L offset> <Katamari offset> <function>` and a zone summary.

  python tools/kanelynch_device_offsets_recover.py --out out/renut_map/device_pairs.txt
"""
import argparse
import collections
import hashlib
import itertools
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xdk_sigmatch import IMAGE_BASE, addis_regs, masked_struct, sizes  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LO, HI = 0x2A00, 0x5800  # the device's private part (the public part up to 0x2A00 is the same in every XDK)
SHIFTS = list(range(0, 69, 4))  # 0 .. 68 bytes


def leads(path):
    out = {}
    for line in open(path):
        m = re.match(r'(\S+)\s+([0-9A-F]{8})\s+\(a lead', line)
        if m:
            out[m.group(1)] = int(m.group(2), 16)
    return out


def field_sites(words, regs):
    """Indices and displacements of the words whose 16-bit field is a device offset (not a lis-built address)."""
    sites = []
    for i, w in enumerate(words):
        op = w >> 26
        ra = (w >> 16) & 31
        d = w & 0xFFFF
        if op == 14 and ra not in regs and ra != 0 and ra != 1 and LO <= d < HI:
            sites.append((i, d))
        elif (32 <= op <= 55) and ra not in regs and ra != 1 and LO <= d < HI:
            sites.append((i, d))
        elif op in (58, 62) and ra not in regs and ra != 1 and LO <= (d & 0xFFFC) < HI:
            sites.append((i, d & 0xFFFC))
    return sites


def digest(words, regs):
    h = hashlib.sha1()
    for w in words:
        h.update(struct.pack('>I', masked_struct(w, regs)))
    return h.hexdigest()


def recover(words, target, limit):
    regs = addis_regs(words)
    sites = field_sites(words, regs)
    offs = sorted({d for _, d in sites})
    if not offs:
        return None
    if len(offs) > limit:
        return 'too many'
    for shifts in itertools.combinations_with_replacement(SHIFTS, len(offs)):  # non-decreasing
        m = dict(zip(offs, shifts))
        w2 = list(words)
        for i, d in sites:
            w = w2[i]
            low = w & 0xFFFF
            new = (d - m[d]) | (low & 3 if (w >> 26) in (58, 62) else 0)
            w2[i] = (w & ~0xFFFF) | new
        # the new words' lis registers are the same (no addis touched)
        if digest(w2, regs) == target:
            return {d: d - m[d] for d in offs}
    return None


def apply_zones(words, regs, zones):
    """Kane & Lynch's words with every device offset moved to Katamari's by the zones [(K&L start, shift), ...]."""
    w2 = list(words)
    for i, d in field_sites(words, regs):
        sh = 0
        for start, s in zones:
            if d >= start:
                sh = s
        w = w2[i]
        new = (d - sh) | ((w & 3) if (w >> 26) in (58, 62) else 0)
        w2[i] = (w & ~0xFFFF) | new
    return w2


def verify(zones, image, sz, kat, l5, l6, show):
    ok, bad = [], []
    for name, entry in sorted(kat.items()):
        addr = l6.get(name) or l5.get(name)
        n = int(entry['instructions'])
        if not addr or sz.get(addr) != n:
            continue
        words = list(struct.unpack_from('>%dI' % n, image, addr - IMAGE_BASE))
        regs = addis_regs(words)
        offs = sorted({d for _, d in field_sites(words, regs)})
        if not offs:
            continue
        if digest(apply_zones(words, regs, zones), regs) == entry['signature']:
            ok.append(name)
        else:
            bad.append((name, addr, offs))
    if show:
        for name, addr, offs in bad:
            print('  differs: %-48s %08X  %s' % (name, addr, ' '.join(map(str, offs))))
    return ok, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out')
    ap.add_argument('--zones', help='verify mode: "start:shift,start:shift,..." in K&L offsets')
    ap.add_argument('--limit', type=int, default=7, help='most distinct device offsets in a function to search')
    a = ap.parse_args()
    image = open(os.path.join(ROOT, 'out', 'renut_image.bin'), 'rb').read()
    sz = sizes(os.path.join(ROOT, 'app', 'generated'))
    kat = json.load(open(os.path.join(ROOT, 'tools', 'xdk_2.0.5632_renut_sigs.json')))
    l5 = leads(os.path.join(ROOT, 'out', 'renut_map', 'find_5632.txt'))
    l6 = leads(os.path.join(ROOT, 'out', 'renut_map', 'find_6534.txt'))
    if a.zones:
        zones = [tuple(int(x) for x in z.split(':')) for z in a.zones.split(',')]
        ok, bad = verify(zones, image, sz, kat, l5, l6, True)
        print('%d functions with device offsets give the Katamari hash with these zones, %d do not' % (len(ok), len(bad)))
        return 0
    pairs = collections.defaultdict(set)
    report = []
    for name, entry in sorted(kat.items()):
        addr = l6.get(name) or l5.get(name)
        if not addr:
            continue
        n = int(entry['instructions'])
        if sz.get(addr) != n:
            report.append('%-50s size %s here, %d in Katamari: skipped' % (name, sz.get(addr), n))
            continue
        words = list(struct.unpack_from('>%dI' % n, image, addr - IMAGE_BASE))
        got = recover(words, entry['signature'], a.limit)
        if got is None:
            report.append('%-50s %08X: no shift makes Katamari\'s hash' % (name, addr))
        elif got == 'too many':
            report.append('%-50s %08X: too many offsets to search' % (name, addr))
        else:
            for k, v in got.items():
                pairs[k].add((v, name))
            report.append('%-50s %08X: %s' % (name, addr, ' '.join('%d->%d' % (k, v) for k, v in sorted(got.items()) if k != v) or 'unchanged'))
    with open(a.out, 'w') as f:
        f.write('# K&L offset, Katamari offset(s), functions (tools/kanelynch_device_offsets_recover.py)\n')
        for k in sorted(pairs):
            kv = sorted({v for v, _ in pairs[k]})
            f.write('%d %s %s\n' % (k, ','.join(map(str, kv)), ','.join(sorted({n for _, n in pairs[k]}))))
        f.write('\n# per function\n')
        for r in report:
            f.write('# ' + r + '\n')
    # zones: runs of equal shift
    prev = None
    for k in sorted(pairs):
        kv = sorted({v for v, _ in pairs[k]})
        sh = [k - v for v in kv]
        if sh != prev:
            print('from K&L %d (0x%X): shift %s  (Katamari %s)' % (k, k, sh, kv))
            prev = sh
    print('%d offsets paired; %d functions read' % (len(pairs), len(report)))


if __name__ == '__main__':
    sys.exit(main())
