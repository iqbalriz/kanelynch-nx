#!/usr/bin/env python3
"""kanelynch-nx (2026-12-05): the console through sys-autopilot (github.com/TooTallNate/sys-autopilot, TCP 4150), the
user's replacement for sys-botbase (which froze their console when installed). Its MCP endpoint is called as plain
JSON-RPC over HTTP; no Claude config change, no token.

Only what a port run needs is reachable from here: screenshots, button presses, sticks, the SD card's listing, reading,
hashing and uploading. Every SD path must lie in the port's folder (--root, default /switch/kanelynch-nx), except
listing and reading, which may also look at the folder's parent (to see the card). Nothing is deleted; the tool's
system calls (sleep, restart, power off, uninstall, DNS, clock, theme, airplane mode, tokens) are not offered.

  python tools/autopilot.py [--host IP] status         (or set KANELYNCH_CONSOLE to the console's address)
  python tools/autopilot.py shot OUT.jpg
  python tools/autopilot.py tap A [B ...] [--shot OUT.jpg]
  python tools/autopilot.py seq "A:100:800,DOWN:100:400" [--shot OUT.jpg]   button:hold ms:wait ms, ...
  python tools/autopilot.py stick L|R X Y MS
  python tools/autopilot.py clear
  python tools/autopilot.py ls [PATH]
  python tools/autopilot.py cat PATH [OFFSET] [LENGTH]     (OFFSET < 0: from the end)
  python tools/autopilot.py get PATH LOCAL                 (a text file, 32 KB pages)
  python tools/autopilot.py put LOCAL PATH                 (refuses an existing file unless --overwrite)
  python tools/autopilot.py hash PATH [EXPECTED]
Relative card paths are taken from the port's folder.
"""
import base64
import json
import os
import posixpath
import sys
import urllib.request

HOST = os.environ.get('KANELYNCH_CONSOLE', '')  # the console's address: --host IP or KANELYNCH_CONSOLE
ROOT = '/switch/kanelynch-nx'


def call(name, args, timeout=600):
    body = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                       'params': {'name': name, 'arguments': args}}).encode()
    req = urllib.request.Request(f'http://{HOST}:4150/mcp', data=body,
                                 headers={'Content-Type': 'application/json',
                                          'Accept': 'application/json, text/event-stream', 'Connection': 'close'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read())
    if 'error' in d:
        raise SystemExit(f'{name}: {d["error"]}')
    res = d['result']
    if res.get('isError'):
        raise SystemExit(f'{name}: ' + ' '.join(c.get('text', '') for c in res.get('content', [])))
    return res.get('content', [])


def upload_stream(local, path):
    """upload_file with the JSON body streamed: the file's base64 is made 3 MB at a time, never held whole."""
    import http.client
    size = os.path.getsize(local)
    head = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                       'params': {'name': 'upload_file', 'arguments': {'path': path, 'content': ''}}})
    cut = head.index('"content": ""') + len('"content": "')
    pre, post = head[:cut].encode(), head[cut:].encode()
    b64len = 4 * ((size + 2) // 3)

    def body():
        yield pre
        with open(local, 'rb') as f:
            while True:
                chunk = f.read(3 * 1024 * 1024)
                if not chunk:
                    break
                yield base64.b64encode(chunk)
        yield post

    conn = http.client.HTTPConnection(HOST, 4150, timeout=3600)
    conn.putrequest('POST', '/mcp')
    conn.putheader('Content-Type', 'application/json')
    conn.putheader('Connection', 'close')
    conn.putheader('Content-Length', str(len(pre) + b64len + len(post)))
    conn.endheaders()
    for part in body():
        conn.send(part)
    d = json.loads(conn.getresponse().read())
    conn.close()
    res = d.get('result', {})
    if 'error' in d or res.get('isError'):
        raise SystemExit(f'upload_file {path}: {d}')
    return res.get('content', [])


def put_one(local, path, overwrite, quiet=False):
    import hashlib
    if not overwrite:
        parent, name = posixpath.split(path)
        try:
            listing = texts(call('list_directory', {'path': parent}))
        except SystemExit:
            listing = ''
        if f'"{name}"' in listing:
            raise SystemExit(f'refused: {path} exists (--overwrite to replace it)')
    h = hashlib.sha256()
    with open(local, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    for attempt in range(3):
        try:
            r = texts(upload_stream(local, path))
            v = texts(call('hash_file', {'path': path, 'expected': h.hexdigest()}, timeout=3600))
            if '"matched":true' not in v.replace(' ', ''):
                raise RuntimeError(v)
            if not quiet:
                print(r)
                print(v)
            return
        except (OSError, RuntimeError) as e:
            print(f'{path}: attempt {attempt + 1} failed ({e}); again', flush=True)
    raise SystemExit(f'{path}: upload failed three times')


def card(path, write):
    p = path if path.startswith('/') else posixpath.join(ROOT, path)
    p = posixpath.normpath(p)
    inside = p == ROOT or p.startswith(ROOT + '/')
    if not inside and not (not write and (p == posixpath.dirname(ROOT) or p == '/')):
        raise SystemExit(f'refused: {p} is outside {ROOT}')
    return p


def texts(content):
    return '\n'.join(c['text'] for c in content if c.get('type') == 'text')


def save_image(content, out):
    for c in content:
        if c.get('type') == 'image':
            open(out, 'wb').write(base64.b64decode(c['data']))
            print(f'screenshot -> {out}')
            return
    print('no image in the reply')


def main():
    global HOST, ROOT
    a = sys.argv[1:]
    for flag in ('--host', '--root'):
        if flag in a:
            i = a.index(flag)
            if flag == '--host':
                HOST = a[i + 1]
            else:
                ROOT = a[i + 1]
            del a[i:i + 2]
    if not HOST:
        sys.exit("autopilot.py: the console's address: --host IP, or set KANELYNCH_CONSOLE")
    shot = None
    if '--shot' in a:
        i = a.index('--shot')
        shot = a[i + 1]
        del a[i:i + 2]
    overwrite = '--overwrite' in a
    if overwrite:
        a.remove('--overwrite')
    cmd, rest = a[0], a[1:]
    if cmd == 'status':
        print(texts(call('status', {})))
    elif cmd == 'shot':
        save_image(call('screenshot', {}), rest[0] if rest else 'shot.jpg')
    elif cmd == 'tap':
        c = call('tap_buttons', {'buttons': rest, 'durationMs': 100, 'screenshot': bool(shot), 'screenshotDelayMs': 600})
        print(texts(c))
        if shot:
            save_image(c, shot)
    elif cmd == 'seq':
        taps = []
        for step in rest[0].split(','):
            b, hold, wait = (step.split(':') + ['100', '500'])[:3]
            taps.append({'buttons': b.split('+'), 'durationMs': int(hold), 'waitMs': int(wait)})
        c = call('tap_sequence', {'taps': taps, 'screenshot': bool(shot), 'screenshotDelayMs': 600})
        print(texts(c))
        if shot:
            save_image(c, shot)
    elif cmd == 'stick':
        print(texts(call('set_stick', {'side': rest[0].lower() == 'l' and 'left' or 'right', 'x': float(rest[1]),
                                       'y': float(rest[2]), 'durationMs': int(rest[3])})))
    elif cmd == 'clear':
        print(texts(call('clear_input', {})))
    elif cmd == 'ls':
        print(texts(call('list_directory', {'path': card(rest[0] if rest else ROOT, False)})))
    elif cmd == 'cat':
        args = {'path': card(rest[0], False)}
        if len(rest) > 1:
            args['offset'] = int(rest[1])
        if len(rest) > 2:
            args['length'] = int(rest[2])
        sys.stdout.write(texts(call('read_file', args)))
    elif cmd == 'get':
        path, out, off, parts = card(rest[0], False), rest[1], 0, []
        while True:
            t = texts(call('read_file', {'path': path, 'offset': off, 'length': 32768}))
            if not t:
                break
            parts.append(t)
            off += len(t.encode('utf-8'))
            if len(t.encode('utf-8')) < 32768:
                break
        open(out, 'w', encoding='utf-8', newline='').write(''.join(parts))
        print(f'{path} -> {out} ({off} bytes)')
    elif cmd == 'put':
        put_one(rest[0], card(rest[1], True), overwrite)
    elif cmd == 'putdir':
        # Every file under LOCAL to the card folder REMOTE; a file already on the card at the same size is skipped
        # (a resumed upload), one at another size is refused unless --overwrite.
        import time
        local, remote = rest[0], card(rest[1], True)
        files = []
        for dp, _, fs in os.walk(local):
            for f in fs:
                files.append(os.path.join(dp, f))
        files.sort()
        total = sum(os.path.getsize(f) for f in files)
        done, t0 = 0, time.time()
        listed = {}
        for i, f in enumerate(files):
            rel = os.path.relpath(f, local).replace(os.sep, '/')
            path = posixpath.join(remote, rel)
            size = os.path.getsize(f)
            parent, name = posixpath.split(path)
            if parent not in listed:
                try:
                    j = json.loads(texts(call('list_directory', {'path': parent})))
                    listed[parent] = {e['name']: e.get('size') for e in j['entries']}
                except SystemExit:
                    listed[parent] = {}
            have = listed[parent].get(name)
            if have == size:
                done += size
                continue
            put_one(f, path, overwrite or have is None, quiet=True)
            done += size
            rate = done / max(time.time() - t0, 1) / 1e6
            print(f'[{i + 1}/{len(files)}] {rel} {size / 1e6:.1f} MB; {done / 1e9:.2f} of {total / 1e9:.2f} GB, '
                  f'{rate:.1f} MB/s', flush=True)
    elif cmd == 'hash':
        args = {'path': card(rest[0], False)}
        if len(rest) > 1:
            args['expected'] = rest[1]
        print(texts(call('hash_file', args, timeout=3600)))
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
