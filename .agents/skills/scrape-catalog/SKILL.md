---
name: scrape-catalog
description: "Собирает каталог товаров, меню или прайс с сайта — ассортимент и цены конкурентов, мониторинг цен, выгрузка своего каталога. Начинает с разведки движка сайта и ищет программный источник данных, а не рендерит страницы. Триггеры: «собери меню с сайта», «спарси каталог», «сними цены конкурентов», «выгрузи товары», «мониторинг цен», «scrape». Для разбора чужого курса или программы обучения — скилл competitor-course; здесь только товарные каталоги и меню."
---

# Scraping a product catalogue

The user's request is a site URL (or several) and what they want out of it. No URL — ask.

The extraction code is trivial. The work is finding **where the data actually lives** — and it is almost never the rendered page. Do the recon first; the adapter afterwards is twenty lines.

All scripts are in `scripts/` next to this file (Python 3, standard library only). Run them from this skill's folder or give full paths.

## Order of attack — never skip a rung

1. **Programmatic source.** The engine's own API, a JSON blob in the page, a feed (`/sitemap.xml`, YML/`/export/`, `wp-json`). Free, fast, stable.
2. **Server-rendered HTML.** Products in the markup → regex or the generic parser below.
3. **Browser** (Playwright or similar). Only when the data appears after JS runs *and* there is no API behind it. Slow, breaks often.
4. **Paid service** (Apify, Firecrawl, Bright Data — see skill `apify-scraper`). Only against anti-bot: aggregators, marketplaces, delivery apps. Everything above is free.

Going straight to rung 3 or 4 is the standard mistake. On a run over six local bakery sites, four resolved at rung 1–2 and needed nothing but `urllib`.

## Step 1 — recon

```bash
python3 scripts/recon.py https://site.example/menu https://second.example/catalog
```

Prints per site: engine, where the products are, difficulty, catalogue links, sitemap size. Writes `recon.json`. Run it on every site **before** writing a line of extraction code.

## Step 2 — pick the adapter

| Engine marker in HTML | Where the products are | Script |
|---|---|---|
| `tildacdn.com`, `t-store__` | `store.tildaapi.com/api/getproductslist` — parameters `recid` and `storepart` are in the page's `options={recid:'…',storepart:'…'}` | `scripts/tilda.py` |
| `__NEXT_DATA__` | whole catalogue as JSON in the page | `scripts/nextdata.py` |
| `/bitrix/`, `wp-content`, plain PHP | rendered in HTML | `scripts/htmlgrid.py` |
| `cdn.shopify.com` | append `.json` to any collection URL: `/collections/all/products.json?limit=250` | one `curl` |
| `insales.ru` | `/collection/all.json` on many shops | one `curl` |
| no products anywhere | menu lives outside the site — aggregator or app | see below |

```bash
python3 scripts/tilda.py    https://shop-one.example/menu      shop-one.csv
python3 scripts/nextdata.py https://shop-two.example/catalog   shop-two.csv
python3 scripts/htmlgrid.py --sitemap https://shop-three.example/ '/catalog/' shop-three.csv
python3 scripts/htmlgrid.py --crawl   https://shop-four.example/menu/ '/menu/' shop-four.csv
```

`htmlgrid.py` takes section pages three ways: a single URL, `--sitemap` (when sitemap.xml lists sections), or `--crawl` (when it does not — a shop can ship a five-URL sitemap while `/menu/` links to seventeen sections). It reads both plain markup and Bitrix `data-price`/`data-product_title` attributes.

Several sources at once:

```bash
python3 scripts/merge.py 2026-01-31 summary.csv "Shop One=shop-one.csv" "Shop Two=shop-two.csv" …
```

(The first argument is the snapshot date, then the output file, then `Name=file.csv` pairs.) It stacks them into one schema and prints count, price range and median per source — which is also the run's sanity check.

Note the API host: **`store.tildaapi.com`**, not `store.tildacdn.com` — the latter answers 404 and costs an hour if you guess it.

## Step 3 — verify before you trust the file

A scraper that returns rows is not a scraper that returns *correct* rows. Four checks, every time, in this order:

1. **Look at the first five rows.** Literally read them.
2. **Check min and max price.** Both extremes are where extraction errors sit — a captured nutrition number, a promo banner, a "from N ₽" teaser.
3. **Count the empty fields.** A price column that is 95% empty means the price lives somewhere else in that shop, not that the shop has no prices.
4. **Record the row count.** It is the poison detector for every later run: 121 items yesterday and 0 today means the parser died, not the menu.

Then two more:

5. **Before comparing anything across sources, check the unit.** A keyword match is not a product match. On real data the same cake name was a 1000 g cake at one chain and a macaron at another (×33 apart), a «капучино» at 129 ₽ turned out to be a chicory drink, a «флэт» at 150 ₽ was a sandwich. Six of eight findings in the first pass died on this question alone.
6. **Weight is written several ways in the same shop, and the wrong one is the easiest to grab.** «На 100 гр:» / «Пищевая ценность (в 100 г)» belong to the nutrition block; the real weight is in «Масса нетто: 500 г» or next to the price («250 г/от 236 руб.»). Taking the first number handed back 100 for every cake — 1650 ₽ per 100 g instead of 330.

Cases seen on real runs — all invisible until checked:

- **Price in the description, not the field.** One shop's `price` was `null` on all 264 items; the real price sat inside the description as `250 г/от 236 руб.`, behind an `&nbsp;` that has to be unescaped first. Many items carried two sizes (`300 мл — 259; 500 мл — 359`).
- **Dead storefront.** One storefront on a page pointed at a deleted section; the API answered `ERROR: Category is not found` in plain text, not JSON. Skip it and say so, do not let it kill the run.
- **Pseudo-sections.** One catalogue included bonus-only and combo sections; fine to keep, but they are not comparable menu items.
- **No menu on the site at all.** One brand's `/products` was merch, not food; the menu came from the delivery aggregator's API instead, see "When the menu is not on the site" below.

## Step 4 — the output

One CSV per source, always with the **date of the snapshot in the filename** (`shop-one-menu-2026-01-31.csv`). Prices are a time series; a file without a date is worthless in a month.

Columns, kept identical across sources so they can be stacked:

```
источник | канал | раздел | название | вес/объём | цена | варианты | ссылка | дата снятия
```

Comparing prices between brands needs a matching pass **after** collection — "Капучино 300 мл" against "Капучино большой" is a data task, not a scraping one, and it is the part worth doing carefully.

Save results in the project the task belongs to (for example `Docs/Research/` of that project), not in the workspace root.

## When the menu is not on the site

Delivery aggregators (Яндекс.Еда, 2ГИС, Яндекс.Карты) and mobile apps.

**Check the aggregator's own API before paying for anything.** The anti-bot on these services guards the *rendered page*, not always the data behind it. Яндекс.Еда is the worked example: `eda.yandex.ru/restaurant/<slug>` answers 302 to a plain request, while

    https://eda.yandex.ru/api/v2/menu/retrieve/<slug>

returned the full menu as JSON to an ordinary GET with a browser User-Agent when it was tested — no proxy, no browser, no paid actor. `scripts/yandexeda.py` wraps it:

```bash
python3 scripts/yandexeda.py <slug> out.csv "Brand (Я.Еда, location)"
```

The slug is the tail of the restaurant URL. Slugs are not transliterations of the brand name, and a guessed slug can silently belong to a different venue — find the real ones with `scripts/yandexeda_search.py "Brand name"` (it queries the public search from several city districts, because delivery zones differ; edit `COORDS` in the script for your city). That endpoint behaviour was verified on a few venues at the time of writing; re-check it, it is not a guarantee. A paid actor (`getascraper/yandex-eda-scraper`) exists and stays the fallback.

For Я.Карты and 2ГИС the same question is still open — probe their data endpoints before reaching for browser automation or a paid actor.

**Aggregator prices include the service's commission** and run above the in-store price. Never put them in the same column as prices taken from a brand's own site — either apply a correction or take every brand from the same aggregator.

Mark it **in the data, not only in the filename**: the `канал` column carries `сайт бренда (витрина)` or `Яндекс.Еда (агрегатор, цена с комиссией сервиса)`. `yandexeda.py` writes it, `merge.py` fills the default for site sources. A file name is lost the moment someone opens the CSV; a column survives the join.

## Limits and manners

- Public catalogues and menus only. No personal data, no login-walled content, no bypassing protection.
- Weekly cadence is plenty for price monitoring. Keep the pause between requests (the scripts sleep 0.3–0.5 s); never hammer a site.
- Check `robots.txt` when scaling beyond a handful of pages.
- Aggregator content may be licensed; for anything that gets republished, verify before reuse.
- The scripts disable TLS certificate verification (`ssl.CERT_NONE`) to cope with misconfigured small-business sites. That is acceptable for reading public pages, but do not send credentials or cookies through them.
- Delivery aggregators return no menu for a venue that is closed at the moment; a night run can come back half empty. Run inside the venue's working hours when coverage matters.
