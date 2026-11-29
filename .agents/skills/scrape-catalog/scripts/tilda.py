#!/usr/bin/env python3
"""Tilda Store adapter — pulls a full catalogue from any Tilda site.

    python3 tilda.py https://shop.example/menu out.csv

How it works: the products are NOT in the HTML. The page ships a JS template
plus, per storefront block, an options object with `recid` (block id) and
`storepart` (catalogue section id). Feeding those two to
store.tildaapi.com/api/getproductslist returns the section as JSON.

Section names come from the tab switcher (<option value="recid,...">name</option>)
when the page has one; otherwise the block id is used as the label.

Stdlib only.
"""
import csv
import gzip
import html as H
import json
import re
import ssl
import sys
import time
import urllib.request

UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126 Safari/537.36')
API = 'https://store.tildaapi.com/api/getproductslist/'


def get(url, referer=None, timeout=25):
    hd = {'User-Agent': UA, 'Accept-Language': 'ru-RU,ru;q=0.9', 'Accept-Encoding': 'gzip'}
    if referer:
        hd['Referer'] = referer
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    r = urllib.request.urlopen(urllib.request.Request(url, headers=hd), timeout=timeout, context=ctx)
    body = r.read()
    if r.headers.get('Content-Encoding') == 'gzip':
        body = gzip.decompress(body)
    return body.decode('utf-8', 'replace')


def storefronts(page_html):
    """[(recid, storepart)] in page order, deduplicated by storepart."""
    out, seen = [], set()
    for recid, part in re.findall(r"options=\{recid:'(\d+)',storepart:'(\d+)'", page_html):
        if part not in seen:
            seen.add(part)
            out.append((recid, part))
    return out


def section_names(page_html):
    """recid -> tab label, from the section switcher if the page has one."""
    names = {}
    for val, name in re.findall(r'<option value="([\d,]+)">([^<]+)</option>', page_html):
        for rid in val.split(','):
            names[rid] = H.unescape(name).strip()
    return names


def fetch_section(recid, part, referer, tries=3):
    url = (f'{API}?storepartuid={part}&recid={recid}&c={int(time.time() * 1000)}'
           '&getparts=true&getoptions=true&slice=1&size=300')
    body = ''
    for n in range(tries):
        try:
            body = get(url, referer=referer)
        except Exception:
            body = ''
        if body.lstrip().startswith('{'):
            return json.loads(body)
        time.sleep(2 * (n + 1))
    # A dead section returns "ERROR: Category is not found": the storefront is
    # still on the page but the catalogue section behind it was deleted.
    return {'_error': body.strip() or 'нет ответа'}


# Some Tilda shops leave `price` empty and put the price inside the description
# instead ("250 г/от 236 руб."). Seen on a shop where all 264 items did exactly
# this. Catch that rather than silently returning a catalogue with no prices.
# Decode HTML entities first: the price often sits behind &nbsp;.
PRICE_IN_TEXT = re.compile(r'(?:от\s*)?(\d{2,5})(?:[.,]\d{2})?\s*(?:руб|₽)', re.I)
# Weight, in order of trust. The nutrition block always says "На 100 гр", so a
# naive "first number before г" hands back 100 for every item that has nutrition
# facts. Take the weight that sits next to a price first.
WEIGHT_LABELLED = re.compile(r'(?:масса\s+нетто|вес)\s*:?\s*(\d{2,4})\s*(?:г|гр|мл|л)\b', re.I)
WEIGHT_BY_PRICE = re.compile(r'(\d{2,4})\s*(?:г|гр|мл|л)\b\s*/\s*от', re.I)
WEIGHT_IN_TEXT = re.compile(r'(\d{2,4})\s*(?:г|гр|мл|кг|л)\b', re.I)
# Every "per 100 g" nutrition preamble, in both wordings seen in the wild:
# "На 100 гр: …" and "Пищевая ценность (в 100 г): …".
# Without cutting these, cakes come out at 1650 ₽ per 100 g instead of per 500.
KBZHU = re.compile(r'(?:на|в)\s*\(?\s*100\s*гр?\b.*?'
                   r'(?=\d{2,4}\s*(?:г|гр|мл|л)\s*/|масса\s+нетто|вес\s*:|$)', re.I | re.S)
# "Целый/от 2344 руб. Порция/от 293 руб." — one product, several sizes.
# The size label is anchored to an actual size word, otherwise the regex drags
# in the tail of the preceding nutrition line ("Углеводы: 9,5 300 мл").
VARIANTS = re.compile(
    r'((?:\d{2,4}\s*(?:г|гр|мл|кг|л)|Целый|Целая|Порция|Кусок|Половина)[^/]{0,12}?)'
    r'\s*/\s*от\s*(\d{2,5})\s*(?:руб|₽)', re.I)


def from_text(text, regex):
    m = regex.search(text or '')
    return m.group(1) if m else ''


def variants_of(descr):
    """'Целый — 2344; Порция — 293' when the item is sold in several sizes."""
    found = VARIANTS.findall(descr or '')
    return '; '.join(f'{n.strip()} — {p}' for n, p in found) if len(found) > 1 else ''


def scrape(page_url):
    page = get(page_url)
    names = section_names(page)
    rows, skipped = [], []
    for recid, part in storefronts(page):
        data = fetch_section(recid, part, referer=page_url)
        label = names.get(recid, recid)
        if '_error' in data:
            skipped.append((label, data['_error']))
            continue
        for p in data.get('products', []):
            gallery = json.loads(p['gallery']) if p.get('gallery') else []
            descr = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', p.get('text') or ''))).strip()
            price = (p.get('price') or '').rstrip('0').rstrip('.')
            price_src = 'поле' if price else ''
            if not price:
                price = from_text(descr, PRICE_IN_TEXT)
                price_src = 'из описания' if price else 'нет'
            weight = f"{p.get('portion') or ''} {p.get('unit') or ''}".strip()
            rows.append({
                'раздел': label,
                'название': p.get('title', ''),
                'цена': price,
                'цена_источник': price_src,
                'цена_старая': (p.get('priceold') or '').rstrip('0').rstrip('.'),
                'вес/объём': (weight or from_text(descr, WEIGHT_LABELLED)
                              or from_text(descr, WEIGHT_BY_PRICE)
                              or from_text(KBZHU.sub(' ', descr), WEIGHT_IN_TEXT)),
                'варианты': variants_of(descr),
                'описание': descr,
                'фото': gallery[0].get('img', '') if gallery else '',
                'ссылка': p.get('url', ''),
                'uid': p.get('uid', ''),
            })
        print(f'  {label:<24} {len(data.get("products", []))}')
        time.sleep(0.3)
    for label, why in skipped:
        print(f'  {label:<24} ПРОПУЩЕН — {why}')
    return rows


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    page_url, out_path = argv[0], argv[1]
    rows = scrape(page_url)
    if not rows:
        print('Ничего не собрано — проверь, точно ли это Tilda Store (recon.py)')
        return 2
    with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f'ИТОГО: {len(rows)} позиций → {out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
