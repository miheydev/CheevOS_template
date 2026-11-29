#!/usr/bin/env python3
"""Recon: identify the site engine and where its catalogue data actually lives.

Usage:
    python3 recon.py https://example.com [https://second.com ...]
    python3 recon.py --file sites.txt        # one URL per line, "Name = URL" also works

Prints a verdict per site and writes recon.json next to the CWD.
Stdlib only, no dependencies.
"""
import gzip
import json
import re
import ssl
import sys
import urllib.request

UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126 Safari/537.36')

# marker -> engine. Order matters: the first match wins as the primary verdict.
ENGINES = [
    ('Tilda',        r'tildacdn\.com|t-store__|tilda\.ws'),
    ('Shopify',      r'cdn\.shopify\.com|Shopify\.theme'),
    ('InSales',      r'insales\.ru|assets\.insales'),
    ('WooCommerce',  r'woocommerce'),
    ('WordPress',    r'/wp-content/|/wp-includes/|wp-json'),
    ('1C-Bitrix',    r'/bitrix/|bx-core|BX\.message'),
    ('Next.js',      r'__NEXT_DATA__|/_next/'),
    ('Nuxt/Vue',     r'__NUXT__|nuxt-link'),
    ('React SPA',    r'data-reactroot|react-dom'),
]

# POS / delivery widgets — a sign the menu may live outside the site
EXTERNAL = [
    ('Яндекс.Еда',   r'eda\.yandex|yandex\.eda'),
    ('Delivery',     r'delivery-club'),
    ('Frontpad',     r'frontpad'),
    ('iiko',         r'iiko'),
    ('r_keeper',     r'rkeeper|r-keeper'),
]

PRICE_RE = re.compile(r'\d{2,5}\s*(?:₽|руб)')
CATALOG_RE = re.compile(r'menu|katalog|catalog|shop|product|assort|tovar', re.I)


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA, 'Accept-Language': 'ru-RU,ru;q=0.9', 'Accept-Encoding': 'gzip'})
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
    body = r.read()
    if r.headers.get('Content-Encoding') == 'gzip':
        body = gzip.decompress(body)
    return r.getcode(), r.geturl(), body.decode('utf-8', 'replace')


def probe(url):
    rec = {'url': url}
    try:
        code, final, html = get(url)
    except Exception as e:
        rec['error'] = f'{type(e).__name__}: {e}'
        return rec

    rec['http'] = code
    rec['final'] = final
    rec['bytes'] = len(html)
    rec['engines'] = [n for n, pat in ENGINES if re.search(pat, html, re.I)]
    rec['external'] = [n for n, pat in EXTERNAL if re.search(pat, html, re.I)]
    rec['prices_in_html'] = len(PRICE_RE.findall(html))
    rec['catalog_links'] = sorted({l for l in re.findall(r'href="(/[^"?#]{0,60})"', html)
                                   if CATALOG_RE.search(l)})[:10]

    # engine-specific hints
    if 'Tilda' in rec['engines']:
        rec['tilda_storeparts'] = sorted(set(re.findall(r"storepart:'(\d+)'", html)))
        rec['tilda_recids'] = sorted(set(re.findall(r"options=\{recid:'(\d+)'", html)))
    if 'Next.js' in rec['engines']:
        m = re.search(r'__NEXT_DATA__[^>]*>(\{.*?\})</script>', html, re.S)
        rec['next_data_bytes'] = len(m.group(1)) if m else 0
        rec['next_price_keys'] = len(re.findall(r'"price"', html))
    rec['ld_json_blocks'] = len(re.findall(r'application/ld\+json', html))

    base = re.match(r'https?://[^/]+', final or url).group(0)
    try:
        c, _, sm = get(base + '/sitemap.xml', timeout=15)
        rec['sitemap'] = len(re.findall('<loc>', sm)) if c == 200 else 0
    except Exception:
        rec['sitemap'] = 0
    return rec


def verdict(rec):
    """One line: where the data is and how hard it will be."""
    if 'error' in rec:
        return f"НЕДОСТУПЕН — {rec['error']}"
    eng = rec['engines'][0] if rec['engines'] else '—'
    if 'Tilda' in rec['engines'] and rec.get('tilda_storeparts'):
        return (f"Tilda Store → store.tildaapi.com, разделов "
                f"{len(rec['tilda_storeparts'])} — ЛЕГКО")
    if 'Next.js' in rec['engines'] and rec.get('next_price_keys', 0) > 20:
        return (f"Next.js → каталог в __NEXT_DATA__ ({rec['next_price_keys']} цен) — ЛЕГКО")
    if rec['prices_in_html'] > 10:
        return f"{eng} → цены в HTML ({rec['prices_in_html']} шт) — ОБЫЧНЫЙ ПАРСЕР"
    if rec['external']:
        return f"{eng}, меню снаружи: {', '.join(rec['external'])} — НУЖЕН ДРУГОЙ ИСТОЧНИК"
    if rec['catalog_links']:
        return f"{eng} → каталог не на главной, проверь {rec['catalog_links'][0]}"
    return f"{eng} → данных на странице нет, нужен браузер или внешний источник"


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    if argv[0] == '--file':
        urls = []
        for line in open(argv[1], encoding='utf-8'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            urls.append(line.split('=', 1)[-1].strip() if '=' in line else line)
    else:
        urls = argv

    out = {}
    for u in urls:
        rec = probe(u)
        out[u] = rec
        print(f"{u}\n   {verdict(rec)}")
        if rec.get('catalog_links'):
            print(f"   ссылки каталога: {rec['catalog_links'][:5]}")
    json.dump(out, open('recon.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\nПодробности → recon.json')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
