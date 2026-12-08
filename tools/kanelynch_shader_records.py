#!/usr/bin/env python3
"""kanelynch-nx (2026-12-08, the user: "let's just do it like pgr3-nx do for shaders, so we have a same installer
features"): where each of the build's shaders (out/renut_shader_dump) is in Kane & Lynch's own files, as the web
installer's records (its lib/sources.js and tools/make_release.py --records).

Kane & Lynch keeps its shaders in each scene's effects file (Scenes/.../<scene>.fxc), a member of the scene's .zip
(stored or deflated). A record is that member: the zip, the member's data offset in it ("offset"), its stored size
("stored"), its size ("size"), "codec" raw (stored) or deflate_raw (method 8), and every wanted container in it ("at"
in the member's bytes, "length", "sha256"). Members are taken greedily, the one with the most shaders not yet covered
first, so the page reads few of them. default.xex's own shaders (the title update's image: out/renut_image.bin) are
found by the page itself (make_release.py's image_sha256), so they need no record.

    python tools/kanelynch_shader_records.py --game ../game [--update ../update] [--dump out/renut_shader_dump]
        [--image out/renut_image.bin] --out out/kanelynch_shader_records.json

The records hold positions, sizes and hashes only, no game data. Prints what is in the image, in the game's files, only
in the title update's files (the page's records read the game folder only) and nowhere (made at runtime: the NRO
must carry those).
"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys
import zipfile
import zlib

import xxhash

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renut_shader_dump import find_shader_headers  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def name_of(blob):
    kind = 'vs' if struct.unpack_from('>I', blob, 0)[0] & 1 else 'ps'
    return '%s_%s' % (kind, xxhash.xxh3_64_hexdigest(blob))


def page_image_containers(image):
    """The page's lib/sources.js imageContainers: 4-aligned, magic 0x102A1101 / 0x102A1100, header and microcode sizes."""
    found = []
    for m in re.finditer(rb'\x10\x2a\x11[\x00\x01]', image):
        off = m.start()
        if off % 4 or off + 12 > len(image):
            continue
        header, ucode = struct.unpack_from('>II', image, off + 4)
        if header < 12 or header > 1 << 16 or ucode == 0 or ucode > 1 << 20 or ucode % 4:
            continue
        if off + header + ucode > len(image):
            continue
        found.append(image[off:off + header + ucode])
    return found


def members(zpath):
    """(member name, data offset, stored, size, method) of a zip's files, from its local headers."""
    with zipfile.ZipFile(zpath) as z, open(zpath, 'rb') as f:
        for info in z.infolist():
            if info.is_dir() or info.compress_type not in (0, 8):
                continue
            f.seek(info.header_offset)
            local = f.read(30)
            if local[:4] != b'PK\x03\x04':
                continue
            nlen, xlen = struct.unpack_from('<HH', local, 26)
            yield info.filename, info.header_offset + 30 + nlen + xlen, info.compress_size, info.file_size, \
                info.compress_type


def deflate_length(zpath, offset, stored):
    """The deflate stream's own length: Kane & Lynch's scene zips store 4 more bytes after it in the member's compressed
    size, which the page's DecompressionStream('deflate-raw') refuses ("trailing junk"); a record stores the stream only."""
    with open(zpath, 'rb') as f:
        f.seek(offset)
        raw = f.read(stored)
    d = zlib.decompressobj(-15)
    d.decompress(raw)
    return len(raw) - len(d.unused_data)


def read_member(zpath, offset, stored, method):
    with open(zpath, 'rb') as f:
        f.seek(offset)
        raw = f.read(stored)
    return raw if method == 0 else zlib.decompress(raw, -15)


def scan_folder(root, wanted, prefix=''):
    """{(file, member): (offset, stored, size, method, {name: [at, ...]})} for every zip member holding a wanted shader."""
    out = {}
    for dirpath, _, files in os.walk(root):
        for fn in sorted(files):
            path = os.path.join(dirpath, fn)
            rel = prefix + os.path.relpath(path, root).replace(os.sep, '/')
            if not zipfile.is_zipfile(path):
                continue
            for member, offset, stored, size, method in members(path):
                data = read_member(path, offset, stored, method)
                if len(data) != size:
                    continue
                hits = {}
                for h in find_shader_headers(data, aligned=False):
                    virt, phys = struct.unpack_from('>II', data, h + 4)
                    blob = data[h:h + virt + phys]
                    if len(blob) != virt + phys:
                        continue
                    n = name_of(blob)
                    if n in wanted and wanted[n] == blob:
                        hits.setdefault(n, []).append(h)
                if hits:
                    out[(rel, member)] = (offset, stored, size, method, hits)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', required=True)
    ap.add_argument('--update', default=None)
    ap.add_argument('--dump', default=os.path.join(ROOT, 'out', 'renut_shader_dump'))
    ap.add_argument('--image', default=os.path.join(ROOT, 'out', 'renut_image.bin'))
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    wanted = {}
    for n in sorted(os.listdir(a.dump)):
        if re.fullmatch(r'(vs|ps)_[0-9a-f]{16}\.bin', n):
            wanted[n[:-4]] = open(os.path.join(a.dump, n), 'rb').read()
    in_image = {name_of(b) for b in page_image_containers(open(a.image, 'rb').read())} & set(wanted)
    rest = {n: b for n, b in wanted.items() if n not in in_image}

    game_hits = scan_folder(a.game, rest)
    covered, records = set(), []
    while True:
        best = max(game_hits.items(), key=lambda kv: len(set(kv[1][4]) - covered), default=None)
        if not best or not set(best[1][4]) - covered:
            break
        (rel, member), (offset, stored, size, method, hits) = best
        new = sorted(set(hits) - covered)
        covered |= set(new)
        if method == 8:
            stored = deflate_length(os.path.join(a.game, rel), offset, stored)
        records.append({'file': rel, 'member': member, 'offset': offset, 'stored': stored, 'size': size,
                        'codec': 'raw' if method == 0 else 'deflate_raw',
                        'containers': [{'at': hits[n][0], 'length': len(rest[n]),
                                        'sha256': hashlib.sha256(rest[n]).hexdigest(), 'name': n} for n in new]})
        del game_hits[(rel, member)]

    left = {n: b for n, b in rest.items() if n not in covered}
    only_update = {}
    if a.update and left:
        for key, v in scan_folder(a.update, left, 'update/').items():
            for n in v[4]:
                only_update.setdefault(n, key)
    nowhere = sorted(n for n in left if n not in only_update)

    # "nro_shaders": the ones in no game file (the game makes them at runtime), which the release NRO carries itself
    # (tools/renut_release_shaders.py --keep; the installer's make_release.py reads the same key, ssasr-nx's form)
    json.dump({'records': records, 'nro_shaders': {'made at runtime': nowhere},
               'image': sorted(in_image), 'only_update': {n: list(k) for n, k in sorted(only_update.items())}},
              open(a.out, 'w'), indent=1)
    print('shaders: %d; in default.xex (the page\'s scan): %d; in %d records of the game\'s files: %d; only in the '
          'title update\'s files: %d; nowhere: %d' % (len(wanted), len(in_image), len(records), len(covered),
                                                     len(only_update), len(nowhere)))
    for r in records:
        print('  %-60s %-40s %s %8d -> %8d bytes, %d shaders' % (r['file'], r['member'], r['codec'], r['stored'],
                                                                r['size'], len(r['containers'])))
    if only_update:
        print('only in the title update:', ', '.join(sorted(only_update)[:12]))
    if nowhere:
        print('nowhere:', ', '.join(nowhere))


if __name__ == '__main__':
    sys.exit(main())
