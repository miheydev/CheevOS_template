#!/usr/bin/env python3
"""Next.js adapter — pulls products out of a page's __NEXT_DATA__ blob.

    python3 nextdata.py https://shop.example/catalog out.csv
    python3 nextdata.py https://shop.example/catalog out.csv --dump raw.json

Server-rendered Next.js pages ship their whole page state as JSON inside
<script id="__NEXT_DATA__">. For a catalogue page that usually means every
product, with names, prices and images, in one request — no browser needed.

The walker is deliberately shape-agnostic: it descends the whole tree and
keeps any object that has a name AND a price, wherever the price hides
(`price`, `prices[0].price`, `cost`, `amount`). Category is taken from the
nearest ancestor that has a name and a child collection.

Stdlib only.
"""
import csv
import gzip
import json
import re
import ssl
import sys
import urllib.request

UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126 Safari/537.36')
NAME_KEYS = ('name', 'title', 'productName')
PRICE_KEYS = ('price', 'cost', 'amount', 'value')


def get(url, timeout=30):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(url, headers={
        'User-Agent': UA, 'Accept-Language': 'ru-RU,ru;q=0.9', 'Accept-Encoding': 'gzip'})
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    body = r.read()
    if r.headers.get('Content-Encoding') == 'gzip':
        body = gzip.decompress(body)
    return body.decode('utf-8', 'replace')


def next_data(page_html):
    m = re.search(r'__NEXT_DATA__[^>]*>(\{.*?\})</script>', page_html, re.S)
    if not m:
        raise SystemExit('__NEXT_DATA__ на странице нет — это не SSR Next.js, смотри recon.py')
    return json.loads(m.group(1))


def name_of(obj):
    for k in NAME_KEYS:
        v = obj.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return None


def price_of(obj):
    for k in PRICE_KEYS:
        v = obj.get(k)
        if isinstance(v, (int, float)) and v > 0:
            return v
    prices = obj.get('prices')
    if isinstance(prices, list) and prices and isinstance(prices[0], dict):
        return price_of(prices[0])
    return None


def picture_of(obj):
    for k in ('picture', 'image', 'img', 'photo'):
        v = obj.get(k)
        if isinstance(v, str) and v.startswith('http'):
            return v
        if isinstance(v, list) and v and isinstance(v[0], str):
            return v[0]
    return ''


def walk(node, category=None, seen=None, out=None):
    """Collect every object that carries both a name and a price."""
    out = [] if out is None else out
    seen = set() if seen is None else seen
    if isinstance(node, dict):
        nm, pr = name_of(node), price_of(node)
        if nm and pr is not None:
            key = (nm, pr)
            if key not in seen:
                seen.add(key)
                out.append({
                    'раздел': category or '',
                    'название': nm,
                    'цена': pr,
                    'цена_старая': (node.get('oldPrice') or
                                    (node.get('prices') or [{}])[0].get('oldPrice') or ''),
                    'фото': picture_of(node),
                    'id': node.get('iD') or node.get('id') or '',
                })
        # a named node holding a collection is the category for what's below it
        child_cat = nm if (nm and any(isinstance(v, list) and v for v in node.values())) else category
        for v in node.values():
            walk(v, child_cat, seen, out)
    elif isinstance(node, list):
        for v in node:
            walk(v, category, seen, out)
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    page_url, out_path = argv[0], argv[1]
    html = get(page_url)
    data = next_data(html)
    if '--dump' in argv:
        dump = argv[argv.index('--dump') + 1]
        json.dump(data, open(dump, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'сырой __NEXT_DATA__ → {dump}')

    rows = walk(data)
    if not rows:
        print('Товаров в __NEXT_DATA__ не видно. Сдампи (--dump) и посмотри структуру глазами.')
        return 2
    with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    cats = {r['раздел'] for r in rows}
    print(f'ИТОГО: {len(rows)} позиций, {len(cats)} разделов → {out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
