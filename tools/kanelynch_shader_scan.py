#!/usr/bin/env python3
"""kanelynch-nx (2026-12-04): every Xenos shader container in Kane & Lynch: Dead Men's files, for Renut's shader cache
(the request's step 3: "scan every data file for shader containers (flags 0x102A11xx) and dump them all into the build").

Sources, in order: the decrypted executable image (out/renut_image.bin, title update applied), then every file under
the given folders (the disc, the title update, the DLC). A .zip (the Glacier scenes) is read member by member, each
member decompressed; every other file is scanned as it is, in 64 MB windows that overlap by 1 MB (the .str archives are
1.4 GB). Containers are looked for at any byte (aligned=False): data files pack them where they fall.

Writes <out>/{vs,ps}_<xxh3_64>.bin (the names Renut looks shaders up by) and <report>: per source file how many
containers it holds and how many were new. The report holds names, counts and hashes only, no game data.

  python tools/kanelynch_shader_scan.py --image out/renut_image.bin --data ../game ../update ../dlc \
      --out out/renut_shader_dump --report out/kanelynch_shader_scan.json
"""
import argparse
import json
import os
import struct
import sys
import zipfile

import xxhash

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renut_shader_dump import find_shader_headers  # noqa: E402

WINDOW = 64 << 20
OVERLAP = 1 << 20


def containers(data, base=0):
    """(offset, kind, blob) of every whole container in data; offsets below base+... are the caller's to filter."""
    for h in find_shader_headers(data, aligned=False):
        virt, phys = struct.unpack_from('>II', data, h + 4)
        blob = data[h:h + virt + phys]
        if len(blob) != virt + phys:
            continue
        kind = 'vs' if struct.unpack_from('>I', data, h)[0] & 1 else 'ps'
        yield base + h, kind, blob


class Sink:
    def __init__(self, out):
        self.out = out
        os.makedirs(out, exist_ok=True)
        self.have = {n[:-4] for n in os.listdir(out) if n.endswith('.bin')}
        self.report = {}

    def add(self, source, items):
        seen = set()
        new = 0
        for _, kind, blob in items:
            name = '%s_%s' % (kind, xxhash.xxh3_64_hexdigest(blob))
            if name in seen:
                continue
            seen.add(name)
            if name not in self.have:
                with open(os.path.join(self.out, name + '.bin'), 'wb') as f:
                    f.write(blob)
                self.have.add(name)
                new += 1
        if seen:
            self.report[source] = {'containers': len(seen), 'new': new,
                                   'vs': sum(1 for n in seen if n.startswith('vs')),
                                   'ps': sum(1 for n in seen if n.startswith('ps'))}


def scan_file(path):
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        pos = 0
        while pos < size:
            f.seek(pos)
            data = f.read(WINDOW + OVERLAP)
            for off, kind, blob in containers(data, pos):
                # a container starting in the overlap belongs to the next window (unless this is the last)
                if off - pos < WINDOW or pos + len(data) >= size:
                    yield off, kind, blob
            pos += WINDOW


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--image', required=True)
    ap.add_argument('--data', nargs='+', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--report', required=True)
    a = ap.parse_args()
    sink = Sink(a.out)
    sink.add('default.xex (image)', list(containers(open(a.image, 'rb').read())))
    for root in a.data:
        for dirpath, _, files in os.walk(root):
            for fn in sorted(files):
                path = os.path.join(dirpath, fn)
                rel = os.path.relpath(path, os.path.dirname(os.path.abspath(root)))
                if fn.lower().endswith(('.xex', '.xexp')):
                    continue
                if zipfile.is_zipfile(path):
                    try:
                        with zipfile.ZipFile(path) as z:
                            for info in z.infolist():
                                if info.is_dir():
                                    continue
                                sink.add(rel + ':' + info.filename, list(containers(z.read(info))))
                        continue
                    except (zipfile.BadZipFile, NotImplementedError, OSError) as e:
                        print('zip not read (%s): %s, scanned as a plain file' % (e, rel))
                sink.add(rel, list(scan_file(path)))
    total = len(sink.have)
    vs = sum(1 for n in sink.have if n.startswith('vs'))
    json.dump({'total': total, 'vs': vs, 'ps': total - vs, 'sources': sink.report},
              open(a.report, 'w'), indent=1, sort_keys=True)
    by_kind = {}
    for src, r in sink.report.items():
        ext = os.path.splitext(src.split(':')[0])[1].lower() + (' members' if ':' in src else '')
        k = by_kind.setdefault(ext, [0, 0, 0])
        k[0] += 1
        k[1] += r['containers']
        k[2] += r['new']
    for ext, (files, n, new) in sorted(by_kind.items()):
        print('kanelynch_shader_scan: %-14s %5d sources, %6d containers, %5d new' % (ext or '(none)', files, n, new))
    print('kanelynch_shader_scan: %d unique containers (%d vertex, %d pixel) in %s' % (total, vs, total - vs, a.out))


if __name__ == '__main__':
    sys.exit(main())
