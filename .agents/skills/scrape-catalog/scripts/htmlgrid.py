#!/usr/bin/env python3
"""Generic HTML catalogue parser — for engines that render products server-side
(1С-Битрикс, WordPress/Woo, most custom PHP sites).

    python3 htmlgrid.py https://shop.example/catalog/bread/ out.csv
    python3 htmlgrid.py --sitemap https://shop.example/ '/catalog/' out.csv
    python3 htmlgrid.py --crawl   https://shop.example/menu/ '/menu/' out.csv

The idea: on a catalogue page every product is a link to its own page with a
price somewhere near it in the markup. So find product links, then look ahead
a short window for the first price. No CSS selectors to maintain per site.

Always eyeball the first rows before trusting a run: this is a heuristic, and
a page with promo blocks or "from N ₽" banners can produce junk rows.

Stdlib only.
"""
import csv
import gzip
import html as H
import re
import ssl
import sys
import time
import urllib.request

UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126 Safari/537.36')
PRICE = re.compile(r'(\d[\d\s ]{1,7})(?:[.,]\d{2})?\s*(?:₽|руб)', re.I)
WINDOW = 1200  # characters after the link to search for its price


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


def clean(s):
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


# Bitrix catalogues with trade offers often carry the product in data-attributes
# on the size selector instead of in visible markup:
# data-product_title="Wafer tubes set" data-offer_title="4 pcs" data-price="459"
DATA_ITEM = re.compile(
    r'data-price="(\d+(?:[.,]\d+)?)"[^>]*?data-offer_title="([^"]*)"[^>]*?data-product_title="([^"]+)"'
    r'|data-product_title="([^"]+)"[^>]*?data-offer_title="([^"]*)"[^>]*?data-price="(\d+(?:[.,]\d+)?)"',
    re.I)


def parse_data_attrs(html, section=''):
    rows, seen = [], set()
    for m in DATA_ITEM.finditer(html):
        if m.group(1):
            price, variant, name = m.group(1), m.group(2), m.group(3)
        else:
            name, variant, price = m.group(4), m.group(5), m.group(6)
        name, variant = H.unescape(name).strip(), H.unescape(variant or '').strip()
        key = (name, variant, price)
        if key in seen:
            continue
        seen.add(key)
        rows.append({'раздел': section, 'название': name, 'цена': price.split('.')[0],
                     'вариант': variant, 'ссылка': ''})
    return rows


def parse_page(html, section=''):
    """Product links + the nearest price after each."""
    rows, seen = [], set()
    for m in re.finditer(r'<a[^>]+href="([^"]*/(?:catalog|menu|product|tovar)/[^"]+)"[^>]*>(.*?)</a>',
                         html, re.S | re.I):
        href, inner = m.group(1), clean(m.group(2))
        # a product name, not a "read more" or a category tile
        if not (3 < len(inner) < 90) or inner.lower() in ('подробнее', 'купить', 'в корзину'):
            continue
        if href.rstrip('/').count('/') < 2:
            continue
        # unescape first: "2&nbsp;000 ₽" would otherwise be read as 000
        tail = H.unescape(html[m.end():m.end() + WINDOW])
        pm = PRICE.search(tail)
        if not pm:
            continue
        price = re.sub(r'[\s  ]', '', pm.group(1))
        if price in ('', '0'):
            continue
        key = (inner, price)
        if key in seen:
            continue
        seen.add(key)
        rows.append({'раздел': section, 'название': inner, 'цена': price, 'ссылка': href})
    return rows


def sections_from_page(url, prefix):
    """Section links taken off the catalogue page itself.

    Needed whenever sitemap.xml lists only top-level pages — a shop can ship a
    5-URL sitemap while /menu/ links to a dozen sections.
    """
    html = get(url)
    base = re.match(r'https?://[^/]+', url).group(0)
    found = {h if h.startswith('http') else base + h
             for h in re.findall(r'href="([^"]+)"', html)
             if prefix in h and not h.startswith('#')}
    # sections sit exactly one level below the page we were given;
    # anything deeper is an individual product page
    depth = url.rstrip('/').count('/') + 1
    return sorted(u for u in found if u.rstrip('/').count('/') == depth and '?' not in u)


def sections_from_sitemap(base, prefix):
    try:
        sm = get(base.rstrip('/') + '/sitemap.xml')
    except Exception as e:
        raise SystemExit(f'sitemap недоступен: {e}')
    urls = re.findall(r'<loc>([^<]+)</loc>', sm)
    # Keep section pages only. A sitemap usually lists every product too —
    # on a real shop 385 URLs of which ~330 were individual products;
    # crawling those wastes minutes and produces 404s for stale ones.
    depth = (base.rstrip('/') + prefix).rstrip('/').count('/')
    out = [u for u in urls if prefix in u and u.rstrip('/').count('/') <= depth + 1]
    return sorted(set(out))


def main(argv):
    if not argv:
        print(__doc__)
        return 1

    if argv[0] == '--sitemap':
        base, prefix, out_path = argv[1], argv[2], argv[3]
        pages = sections_from_sitemap(base, prefix)
        print(f'разделов в sitemap: {len(pages)}')
        if not pages:
            print('sitemap разделов не содержит — пробую --crawl по странице')
            pages = sections_from_page(base.rstrip('/') + prefix, prefix)
            print(f'разделов на странице: {len(pages)}')
    elif argv[0] == '--crawl':
        page_url, prefix, out_path = argv[1], argv[2], argv[3]
        pages = sections_from_page(page_url, prefix)
        print(f'разделов на странице: {len(pages)}')
    else:
        pages, out_path = [argv[0]], argv[1]

    rows = []
    for u in pages:
        try:
            html = get(u)
        except Exception as e:
            print(f'  {u} — ОШИБКА {e}')
            continue
        section = u.rstrip('/').split('/')[-1]
        got = parse_data_attrs(html, section) or parse_page(html, section)
        rows += got
        print(f'  {section[:34]:<34} {len(got)}')
        time.sleep(0.4)

    if not rows:
        print('Ничего не нашлось. Смотри страницу глазами: возможно, товары грузятся JS.')
        return 2

    # same product can repeat across section pages
    uniq, seen = [], set()
    for r in rows:
        k = (r['название'], r.get('вариант', ''), r['цена'])
        if k not in seen:
            seen.add(k)
            uniq.append(r)

    with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(uniq[0]))
        w.writeheader()
        w.writerows(uniq)
    print(f'ИТОГО: {len(uniq)} уникальных позиций (из {len(rows)} строк) → {out_path}')
    print('ПРОВЕРЬ первые строки глазами — парсер эвристический.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
