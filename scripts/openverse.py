#!/usr/bin/env python3
"""openverse.py - Openverse discovery client with license/attribution registry.

Openverse (WordPress/openverse, MIT) is a search engine for openly licensed
media; this client uses its public API (api.openverse.org) - it does not vendor
the monorepo. Every registered asset records: title, creator, license +
license URL, the direct file URL, the source landing page URL, dimensions/
duration, retrieval time, and a ready-made attribution string. Downloads are
restricted by default to licenses permitting commercial use + modification
(cc0, by, by-sa); anything else is metadata-only unless --allow-any-license.

Offline use: --fixture saved_api_response.json (tests, sandboxes without egress).

Usage:
  python3 scripts/openverse.py search "casino chandelier" --kind image --project PROJECT [--download 1]
  python3 scripts/openverse.py search "rain loop" --kind audio --fixture response.json --project PROJECT
Registry: PROJECT/assets_openverse/<kind>/<id>.json (+ downloaded file alongside).
"""
import argparse, json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

API = 'https://api.openverse.org/v1'
UA = 'Animation-Skill-Toolchain/1.0 (openverse-discovery; +https://github.com/WordPress/openverse)'
DOWNLOAD_OK = {'cc0': 'CC0 1.0 (public domain dedication)',
               'by': 'CC BY (attribution)',
               'by-sa': 'CC BY-SA (attribution + share-alike)'}


class OpenverseError(Exception):
    pass


def attribution(item):
    _l = (item.get('license') or '').lower()
    lic = 'CC0' if _l == 'cc0' else ('CC ' + _l.upper() if _l else '')
    ver = item.get('license_version') or ''
    bits = [f'"{item.get("title") or "Untitled"}"']
    if item.get('creator'):
        bits.append(f'by {item["creator"]}')
    bits.append(f'{lic} {ver}'.strip())
    bits.append('via Openverse')
    txt = ' '.join(bits)
    if item.get('foreign_landing_url'):
        txt += f'. Source: {item["foreign_landing_url"]}'
    return txt


def parse_results(data, kind):
    items = []
    for r in data.get('results', []):
        items.append({
            'id': r.get('id'), 'kind': kind, 'title': r.get('title'),
            'creator': r.get('creator'), 'creator_url': r.get('creator_url'),
            'license': r.get('license'), 'license_version': r.get('license_version'),
            'license_url': (r.get('license_url') or '').replace('http://', 'https://'),
            'url': r.get('url'), 'foreign_landing_url': r.get('foreign_landing_url'),
            'source': r.get('source'), 'width': r.get('width'), 'height': r.get('height'),
            'duration': r.get('duration'), 'filesize': r.get('filesize'),
        })
    return items


def search_api(query, kind='image', page_size=5, license_filter='cc0,by,by-sa'):
    if kind not in ('image', 'audio'):
        raise ValueError(kind)
    q = urllib.parse.urlencode({'q': query, 'page_size': page_size,
                                'license': license_filter, 'filter_dead': 'false'})
    req = urllib.request.Request(f'{API}/{kind}s/?{q}', headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except Exception as e:
        raise OpenverseError(f'Openverse API unreachable ({type(e).__name__}: {e}); '
                             'use --fixture with a saved response in offline/sandboxed environments') from e


def register(items, project, download=0, allow_any=False):
    """Write sidecar metadata for each item; download up to N license-eligible files."""
    now = datetime.now(timezone.utc).isoformat()
    made = []
    for item in items:
        lic = (item.get('license') or '').lower()
        item = dict(item)
        item['attribution'] = attribution(item)
        item['retrieved_at'] = now
        item['license_terms'] = DOWNLOAD_OK.get(lic, 'metadata only by default (see license_url)')
        d = os.path.join(project, 'assets_openverse', item['kind'])
        os.makedirs(d, exist_ok=True)
        base = re.sub(r'[^A-Za-z0-9_.-]+', '_', str(item['id']))[:80]
        sidecar = os.path.join(d, base + '.json')
        json.dump(item, open(sidecar, 'w'), indent=1, ensure_ascii=False)
        entry = {'id': item['id'], 'sidecar': sidecar, 'license': item['license'], 'downloaded': None}
        if download > 0 and (allow_any or lic in DOWNLOAD_OK) and item.get('url'):
            ext = os.path.splitext(urllib.parse.urlparse(item['url']).path)[1] or ('.jpg' if item['kind'] == 'image' else '.mp3')
            dest = os.path.join(d, base + ext)
            try:
                req = urllib.request.Request(item['url'], headers={'User-Agent': UA})
                with urllib.request.urlopen(req, timeout=60) as r, open(dest, 'wb') as f:
                    f.write(r.read())
                entry['downloaded'] = dest
                download -= 1
            except Exception as e:
                entry['download_error'] = f'{type(e).__name__}: {e}'
        made.append(entry)
    return made


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('search')
    s.add_argument('query'); s.add_argument('--kind', default='image', choices=['image', 'audio'])
    s.add_argument('--project', required=True); s.add_argument('--page-size', type=int, default=5)
    s.add_argument('--license', default='cc0,by,by-sa')
    s.add_argument('--download', type=int, default=0)
    s.add_argument('--allow-any-license', action='store_true')
    s.add_argument('--fixture', help='saved API JSON response (offline)')
    sub.add_parser('doctor')
    a = ap.parse_args()
    if a.cmd == 'doctor':
        try:
            d = search_api('test', 'image', page_size=1)
            print(json.dumps({'api': 'reachable', 'sample_results': d.get('result_count')}, indent=1))
        except OpenverseError as e:
            print(json.dumps({'api': 'UNREACHABLE', 'error': str(e)}, indent=1)); sys.exit(3)
        return
    if a.fixture:
        data = json.load(open(a.fixture))
    else:
        try:
            data = search_api(a.query, a.kind, a.page_size, a.license)
        except OpenverseError as e:
            print(f'OPENVERSE UNAVAILABLE: {e}', file=sys.stderr); sys.exit(3)
        time.sleep(1.1)  # be polite to the shared API
    items = parse_results(data, a.kind)
    made = register(items, a.project, a.download, a.allow_any_license)
    print(json.dumps(made, indent=1, ensure_ascii=False))
    for m in made:
        it = next(i for i in items if str(i['id']) == str(m['id']))
        print(f"- {it['license']} {it.get('license_version') or ''} | {it['title']} | {attribution(it)}")


if __name__ == '__main__':
    main()
