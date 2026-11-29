#!/usr/bin/env python3
"""Найти точки бренда в Яндекс.Еде и их slug'и — вход для yandexeda.py.

    python3 yandexeda_search.py "Название бренда"
    python3 yandexeda_search.py "Бренд один" "Бренд два"

Slug'и в Я.Еде не транслитерация названия. Угадывать бесполезно и опасно: угаданный
slug может существовать, но принадлежать другому заведению, и молча отдаст чужое меню.

Публичный поиск отвечает обычному POST:

    POST https://eda.yandex.ru/eats/v1/full-text-search/v1/search
    {"text": "...", "location": {"latitude": .., "longitude": ..}}

Ответ привязан к координатам — заведение видно, только если оно доставляет в эту
точку. Поэтому опрашиваются несколько районов города; список COORDS ниже —
ЗАМЕНИТЕ на координаты своего города.

Stdlib only.
"""
import json
import ssl
import sys
import time
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128 Safari/537.36")
SEARCH = "https://eda.yandex.ru/eats/v1/full-text-search/v1/search"

# Пример: Санкт-Петербург — центр, север, юг, восток, запад. Доставка зонирована,
# один запрос из центра показывает не все точки сети. Замените на свой город.
COORDS = [
    ("центр",     59.9386, 30.3141),
    ("север",     60.0300, 30.3300),
    ("юг",        59.8500, 30.3200),
    ("восток",    59.9300, 30.4400),
    ("запад",     59.9500, 30.2300),
]


def search(text, lat, lon, timeout=25):
    body = json.dumps({"text": text,
                       "location": {"latitude": lat, "longitude": lon}}).encode()
    req = urllib.request.Request(SEARCH, data=body, headers={
        "User-Agent": UA, "Content-Type": "application/json", "x-device-id": "recon"})
    with urllib.request.urlopen(req, timeout=timeout,
                                context=ssl.create_default_context()) as r:
        return json.load(r)


def places(resp):
    """[(title, slug, brand_slug)] из блока places."""
    out = []
    for block in resp.get("blocks", []):
        if block.get("type") != "places":
            continue
        payload = block.get("payload")
        items = payload if isinstance(payload, list) else (payload or {}).get("places", [])
        for p in items or []:
            if not isinstance(p, dict):
                continue
            out.append((p.get("title", ""), p.get("slug", ""),
                        (p.get("brand") or {}).get("slug", "")))
    return out


def find(query):
    """Все точки, найденные по запросу, по всем районам. Отсев по названию —
    поиск возвращает и «похожие» заведения с другими названиями."""
    seen, hits = set(), []
    needle = query.lower().replace(" ", "")
    for label, lat, lon in COORDS:
        try:
            resp = search(query, lat, lon)
        except Exception as e:
            print(f"  [{label}] ошибка: {e}")
            continue
        for title, slug, brand in places(resp):
            if slug in seen:
                continue
            seen.add(slug)
            match = needle in title.lower().replace(" ", "")
            hits.append((title, slug, brand, label, match))
        time.sleep(0.5)
    return hits


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    for query in argv:
        print(f"\n=== {query} ===")
        hits = find(query)
        good = [h for h in hits if h[4]]
        other = [h for h in hits if not h[4]]
        for title, slug, brand, where, _ in good:
            print(f"  ✔ {title[:34]:<34} slug={slug:<32} бренд={brand} [{where}]")
        if not good:
            print("  ничего с таким названием не найдено")
        if other:
            print(f"  (ещё {len(other)} заведений с другими названиями — поиск нечёткий)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
