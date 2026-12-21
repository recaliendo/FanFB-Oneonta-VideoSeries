#!/usr/bin/env python3
"""Run code and move files on a remote GPU Pod through its Jupyter REST API.

Credentials come only from the environment; never write them to a file:
    JUPYTER_URL    e.g. https://<pod-id>-8888.proxy.runpod.net
    JUPYTER_TOKEN  the Jupyter token

Usage:
    python scripts/pod_run.py exec  "print(1)"            # or: exec -f script.py
    python scripts/pod_run.py put   local/file  remote/path
    python scripts/pod_run.py get   remote/path local/file

Requires: requests, websocket-client.
"""
import argparse
import base64
import json
import os
import sys
import uuid
from pathlib import Path

import requests
import websocket


def _env():
    url = os.environ.get('JUPYTER_URL', '').rstrip('/')
    token = os.environ.get('JUPYTER_TOKEN', '')
    if not url or not token:
        sys.exit('Set JUPYTER_URL and JUPYTER_TOKEN in the environment.')
    return url, {'Authorization': f'token {token}'}


def execute(code, timeout=3600):
    """Start a fresh kernel, run code, stream output, delete the kernel. Returns True on success."""
    url, hdr = _env()
    r = requests.post(f'{url}/api/kernels', headers=hdr, json={'name': 'python3'}, timeout=60)
    r.raise_for_status()
    kid = r.json()['id']
    ws_url = url.replace('https://', 'wss://').replace('http://', 'ws://') + f'/api/kernels/{kid}/channels'
    ok = True
    try:
        ws = websocket.create_connection(ws_url, header=[f'{k}: {v}' for k, v in hdr.items()], timeout=timeout)
        msg_id = uuid.uuid4().hex
        ws.send(json.dumps({
            'header': {'msg_id': msg_id, 'username': 'fanfb', 'session': uuid.uuid4().hex,
                       'msg_type': 'execute_request', 'version': '5.3'},
            'parent_header': {}, 'metadata': {}, 'channel': 'shell',
            'content': {'code': code, 'silent': False, 'store_history': False,
                        'user_expressions': {}, 'allow_stdin': False, 'stop_on_error': True}}))
        while True:
            m = json.loads(ws.recv())
            if m.get('parent_header', {}).get('msg_id') != msg_id:
                continue
            t, c = m['msg_type'], m['content']
            if t == 'stream':
                (sys.stderr if c['name'] == 'stderr' else sys.stdout).write(c['text'])
            elif t in ('execute_result', 'display_data'):
                print(c['data'].get('text/plain', ''))
            elif t == 'error':
                ok = False
                print('\n'.join(c['traceback']), file=sys.stderr)
            elif t == 'status' and c['execution_state'] == 'idle':
                break
        ws.close()
    finally:
        requests.delete(f'{url}/api/kernels/{kid}', headers=hdr, timeout=60)
    return ok


def put(local, remote):
    """Upload a file (base64) through the contents API. Use for small files; fetch big media on the Pod."""
    url, hdr = _env()
    data = base64.b64encode(Path(local).read_bytes()).decode()
    r = requests.put(f'{url}/api/contents/{remote}', headers=hdr, timeout=600,
                     json={'type': 'file', 'format': 'base64', 'content': data})
    r.raise_for_status()


def get(remote, local):
    url, hdr = _env()
    r = requests.get(f'{url}/api/contents/{remote}', headers=hdr, params={'content': 1, 'format': 'base64', 'type': 'file'}, timeout=600)
    r.raise_for_status()
    Path(local).write_bytes(base64.b64decode(r.json()['content']))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    e = sub.add_parser('exec'); e.add_argument('code', nargs='?'); e.add_argument('-f', '--file')
    p = sub.add_parser('put'); p.add_argument('local'); p.add_argument('remote')
    g = sub.add_parser('get'); g.add_argument('remote'); g.add_argument('local')
    a = ap.parse_args()
    if a.cmd == 'exec':
        code = Path(a.file).read_text() if a.file else a.code
        sys.exit(0 if execute(code) else 1)
    elif a.cmd == 'put':
        put(a.local, a.remote)
    else:
        get(a.remote, a.local)


if __name__ == '__main__':
    main()
