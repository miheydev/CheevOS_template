#!/usr/bin/env python3
"""Меню точки из Яндекс.Еды по её slug — публичный JSON, без браузера и без Apify.

    python3 yandexeda.py <slug> out.csv "Бренд (Я.Еда, район)"

Slug виден в адресе карточки: eda.yandex.ru/restaurant/<slug>. Страница ресторана
отдаёт 302 на анти-бот, а вот API меню отвечало обычному GET:

    https://eda.yandex.ru/api/v2/menu/retrieve/<slug>

Поведение проверялось на нескольких точках на момент написания; это не гарантия —
перепроверяйте.

ВАЖНО: цены агрегатора выше витринных — в них зашита комиссия сервиса. Не смешивать
в одной колонке с ценами с сайта бренда: либо поправка, либо все бренды из Я.Еды.
"""
import csv, json, ssl, sys, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/128 Safari/537.36"
API = "https://eda.yandex.ru/api/v2/menu/retrieve/{}"


def fetch(slug, timeout=25):
    ctx = ssl.create_default_context()
    req = urllib.request.Request(API.format(slug), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        return json.loads(r.read().decode("utf-8"))


def walk(cats, path=()):
    """Категории вложенные — отдаём (раздел, item) плоским списком."""
    for c in cats or []:
        here = path + (c.get("name") or "",)
        for it in c.get("items") or []:
            yield " / ".join(x for x in here if x), it
        yield from walk(c.get("categories"), here)


def weight_of(it):
    """`weight` — уже готовая строка «350 г»; `measure` — словарь {value, measure_unit}."""
    w = it.get("weight")
    if isinstance(w, str) and w.strip():
        return w.strip()
    m = it.get("measure")
    if isinstance(m, dict) and m.get("value"):
        unit = {"g": "г", "ml": "мл", "kg": "кг", "l": "л"}.get(m.get("measure_unit"), m.get("measure_unit") or "")
        return f"{m['value']} {unit}".strip()
    return ""


def main():
    if len(sys.argv) < 3:
        sys.exit("usage: yandexeda.py <slug> <out.csv> [источник]")
    slug, out = sys.argv[1], sys.argv[2]
    source = sys.argv[3] if len(sys.argv) > 3 else slug

    data = fetch(slug)
    rows = []
    for section, it in walk((data.get("payload") or {}).get("categories")):
        price = it.get("decimalPrice") or it.get("price")
        opts = []
        for g in it.get("optionsGroups") or []:
            for o in g.get("options") or []:
                if o.get("name"):
                    opts.append(f"{o['name']}"
                                + (f" +{o['price']}" if o.get("price") else ""))
        rows.append({
            "канал": "Яндекс.Еда (агрегатор, цена с комиссией сервиса)",
            "раздел": section,
            "название": (it.get("name") or "").strip(),
            "цена": price,
            "вес/объём": weight_of(it),
            "варианты": "; ".join(opts[:12]),
            "в наличии": it.get("available"),
            "описание": (it.get("description") or "").strip(),
            "ссылка": f"https://eda.yandex.ru/restaurant/{slug}",
            "источник": source,
        })

    if not rows:
        sys.exit("Пусто — проверь slug на eda.yandex.ru/restaurant/<slug>")

    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    prices = sorted(float(r["цена"]) for r in rows if r["цена"] not in (None, ""))
    span = f"{prices[0]:.0f}–{prices[-1]:.0f} ₽ | медиана {prices[len(prices)//2]:.0f}" if prices else "цен нет"
    print(f"{source}: {len(rows)} позиций | {span} → {out}")


if __name__ == "__main__":
    main()
