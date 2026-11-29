#!/usr/bin/env python3
"""Stack several scraped catalogues into one comparable table.

    python3 merge.py 2026-01-31 out.csv "Shop One=shop-one.csv" "Shop Two=shop-two.csv" ...

Each input keeps whatever columns it has; the output is the common set plus
`источник`, `канал` and `дата снятия`, so files from different engines line up and a
later snapshot can simply be appended.

Prints a per-source summary — count, price range, median — which is also the
sanity check: a source whose count collapsed since last time has a broken
parser, not a shrunken menu.
"""
import csv
import statistics
import sys

COLUMNS = ['источник', 'канал', 'раздел', 'название', 'вес/объём', 'вариант',
           'цена', 'варианты', 'ссылка', 'дата снятия']

# Откуда снята цена. Витрина бренда и агрегатор — разные деньги: в цене
# агрегатора зашита комиссия сервиса, и складывать их в одну колонку нельзя.
# Источник, который знает свой канал (yandexeda.py), пишет его сам; для
# остальных это сайт бренда.
CHANNEL_DEFAULT = 'сайт бренда (витрина)'


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 1
    date, out_path, pairs = argv[0], argv[1], argv[2:]

    rows = []
    for pair in pairs:
        name, path = pair.split('=', 1)
        src = load(path)
        for r in src:
            rows.append({c: r.get(c, '') for c in COLUMNS} | {
                'источник': name, 'дата снятия': date,
                'канал': (r.get('канал') or '').strip() or CHANNEL_DEFAULT})
        prices = [float(r['цена']) for r in src if (r.get('цена') or '').strip()]
        if prices:
            print(f'{name:<22} {len(src):>4} позиций | {min(prices):.0f}–{max(prices):.0f} ₽ '
                  f'| медиана {statistics.median(prices):.0f}')
        else:
            print(f'{name:<22} {len(src):>4} позиций | ЦЕН НЕТ — проверь парсер')

    with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f'\nВСЕГО: {len(rows)} строк → {out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
