# Gotchas and cost guardrails

> **[local]** This section was rewritten in the fork. Upstream told you to read
> `.currentPricingInfo.pricePerEvent` and multiply it by the result count. That field
> does not exist in the API response, and the most common paid model was missing from
> the table entirely — so the $5/$20 guardrails silently never fired. Field shapes below
> were verified against `https://api.apify.com/v2/acts/<actor>` on 2026-09-07.

## Pricing models

| Model | Where the price lives | Action before running |
|-------|----------------------|----------------------|
| (no `pricingInfos` entry) | — | Free of per-result charge; only platform compute. Still cap the run. |
| `FREE` | — | None needed beyond the cap |
| `PRICE_PER_DATASET_ITEM` | `pricePerUnitUsd` (+ `unitName`, usually "results") | MUST estimate first. **The most common paid model** — e.g. `apify/instagram-scraper` at $0.0023/result. |
| `PAY_PER_EVENT` (PPE) | `pricingPerEvent.actorChargeEvents` — a **map** of events | MUST estimate first, see below |
| `FLAT_PRICE_PER_MONTH` | subscription | Verify an active subscription exists |

To check an Actor's pricing:

    apify actors info "ACTOR_ID" --user-agent apify-agent-skills/apify-ultimate-scraper --json 2>/dev/null

**Read `pricingInfos[]`, and take the LAST element** — that array is the price history,
the current price is its tail. `currentPricingInfo` is `null` for many public Actors, so
never branch on it alone. If the CLI output is missing pricing, fall back to the public
API, which needs no token:

    curl -s "https://api.apify.com/v2/acts/USERNAME~ACTOR_NAME" | python3 -c "import json,sys; p=json.load(sys.stdin)['data'].get('pricingInfos') or []; print(json.dumps(p[-1] if p else {}, indent=1))"

## Cost estimation protocol

Before the first run of any paid Actor:

1. **Resolve the model** from `pricingInfos[-1].pricingModel`.
2. **Get the price:**
   - `PRICE_PER_DATASET_ITEM` → `pricePerUnitUsd` × requested item count. One number,
     the arithmetic is honest.
   - `PAY_PER_EVENT` → walk **every** key in `pricingPerEvent.actorChargeEvents`. Each
     event has `eventTitle`, `isOneTimeEvent`, `isPrimaryEvent`, and
     `eventTieredPricingUsd` keyed by plan tier (`FREE`, `BRONZE`, `SILVER`, `GOLD`,
     `PLATINUM`, `DIAMOND`) — the same event can differ ~5× across tiers
     (`compass/crawler-google-places`: `place-scraped` is $0.004 on FREE, $0.000756 on
     DIAMOND, plus an add-on `filter-applied` charged per applied filter).
     Estimate as: primary event × item count, **plus** every add-on event the chosen
     input actually triggers, at the account's own tier. Unknown tier → quote the FREE
     tier price as the upper bound and say which tier you assumed.
3. **Cap the run** in the input before quoting anything (`maxResults` / `maxItems` /
   `resultsLimit` / `maxCrawledPages` — the schema decides which; see below). An estimate
   for an uncapped run is fiction.
4. **Present a range, not a number:**

> **Estimated cost: ~$X–$Y for Z results** (model: MODEL, tier assumed: TIER). Rough
> estimate only — actual charges vary with retries, add-on events, data complexity and
> platform changes. Check the Apify billing dashboard for what was actually charged.

5. If the top of the range is > ~$5: ask before running.
6. If the top of the range is > ~$20, or the Actor is PPE and the event map is not fully
   understood: ask, and say explicitly what is uncertain.
7. After the run, compare the actual charge with the estimate and report the gap.

**Important:** Cost estimates in the workflow guides are approximate and may be inaccurate. Always present them as rough guidance with the disclaimer above, never as exact amounts.

## Common pitfalls

**Cookie-dependent Actors**
Some social media scrapers require cookies or login sessions. If an Actor returns auth errors or empty results unexpectedly, check its README:

    apify actors info "ACTOR_ID" --user-agent apify-agent-skills/apify-ultimate-scraper --readme

Look for mentions of "cookies", "login", "session", or "proxy".

**`startUrls` is a list of objects, not strings** (verified 2026-09-08)
`"startUrls": ["https://…"]` is rejected with `Items in input.startUrls at positions
[0,1,…] do not contain valid URLs`. The accepted shape is `[{"url": "https://…"}]` —
Apify's request-list format, used by most Actors that take URLs.

**Closed venue = empty menu, and no proxy fixes it** (verified 2026-09-08)
Delivery aggregators return no menu for a venue that is closed right now. A night run over
six local bakeries returned two menus; the same four were empty through the free API as
well. When coverage matters, schedule the run inside the target's working hours — that
beats any Actor choice.

**Input mechanics**
Actor input is one JSON object, not an array. `--input` accepts inline JSON object input only; wrap inline JSON in quotes to avoid shell parsing issues. For JSON files or complex inputs, use `--input-file input.json`. If the CLI reports parse, path, or object-shape input errors, inspect the schema again with `apify actors info "ACTOR_ID" --user-agent apify-agent-skills/apify-ultimate-scraper --input --json`.

    apify actors call "ACTOR_ID" --input '{"maxItems":10}' --user-agent apify-agent-skills/apify-ultimate-scraper --json

Prefer this for larger inputs:

    apify actors call "ACTOR_ID" --input-file input.json --user-agent apify-agent-skills/apify-ultimate-scraper --json

**Rate limiting on large scrapes**
Platforms throttle or block large-volume scraping. Mitigations:
- Use proxy configuration when available: `"proxyConfiguration": {"useApifyProxy": true}`
- Set reasonable concurrency limits (check the Actor's `maxConcurrency` input)
- For 1,000+ results, suggest splitting into smaller batches

**Empty results**
Common causes:
- Too-narrow search query or geo-restriction (try broader terms)
- Platform blocking without proxy (enable Apify Proxy)
- Actor requires cookies/login but none provided
- Wrong input field name (always verify with `--input --json`)

**maxResults vs maxCrawledPages**
Different Actors use different limit field names. Common variants:
- `maxResults`, `resultsLimit`, `maxItems` - limit output items
- `maxCrawledPages`, `maxRequestsPerCrawl` - limit pages visited
Always fetch the input schema to find the correct field for the specific Actor.

**Deprecated Actors**
Check `.isDeprecated` in `apify actors info "ACTOR_ID" --user-agent apify-agent-skills/apify-ultimate-scraper --json`. If `true`:
1. Search for alternatives: `apify actors search "SIMILAR_KEYWORDS" --user-agent apify-agent-skills/apify-ultimate-scraper --json`
2. Prefer `apify` tier replacements over `community` alternatives

**LinkedIn pricing**
LinkedIn Actors are all PPE and vary significantly:
- `harvestapi/` Actors: generally cheaper ($0.001-0.01/result)
- `apimaestro/` Actors: generally more expensive ($0.005-0.02/result)
- `dev_fusion/` Actors: mid-range, useful for mass scraping with email enrichment
Always compare pricing before selecting a LinkedIn Actor.

**SEO tool pricing**
`radeance/` SEO scrapers (SimilarWeb, Ahrefs, SEMrush, Moz) have the highest per-result costs ($0.005-0.0275/result). For large-scale SEO analysis, estimate costs carefully and suggest batching.

## Error recovery

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| `status: FAILED` in run output | Actor crashed or input invalid | Read `.statusMessage` in JSON; check run log at `https://console.apify.com/actors/runs/RUN_ID/log` |
| `isDeprecated: true` in Actor info | Actor is end-of-life | Search for replacement: `apify actors search "KEYWORDS" --user-agent apify-agent-skills/apify-ultimate-scraper --json` |
| Empty dataset (0 items) | Query too narrow, geo-restriction, or anti-bot block | Broaden search terms; enable Apify Proxy; check Actor README with `apify actors info ACTOR_ID --user-agent apify-agent-skills/apify-ultimate-scraper --readme` |
| Run takes >10 minutes | Large scrape or slow target site | Switch to fire-and-forget: `apify actors start --user-agent apify-agent-skills/apify-ultimate-scraper --json`, poll with `apify runs info RUN_ID --user-agent apify-agent-skills/apify-ultimate-scraper --json` |

## Why Apify Actors vs raw HTTP scraping

Many n8n and automation workflows use raw HTTP Request nodes or self-hosted Puppeteer for web scraping. These hit common walls that Apify Actors handle transparently:

**Cloudflare and WAF bypass**
Raw HTTP requests fail on sites with Cloudflare Turnstile, DataDome, or other WAFs. Apify Actors use residential proxies and browser fingerprint rotation automatically. For the toughest sites, use `apify/camoufox-scraper`.

**JavaScript-rendered pages (SPAs)**
React, Vue, and Angular sites return empty HTML to plain HTTP requests. Apify's `apify/playwright-scraper` and `apify/camoufox-scraper` fully render JavaScript before extracting data.

**Anti-bot fingerprinting**
Even headless browsers get detected via TLS fingerprints (JA3 hashes). Apify's browser pool rotates fingerprints across requests automatically.

**Session and cookie management**
Social media platforms (LinkedIn, Instagram) require persistent sessions. Social media Actors handle cookie management and session rotation internally.

**Scaling without infrastructure**
Self-hosted Puppeteer at scale requires 4-8 GB RAM per browser instance. Apify Actors run on serverless infrastructure - no browser pool management, no RAM provisioning, no Docker orchestration.

## Platform-specific rate limits

**Instagram:** Aggressive rate limiting. Keep `maxResults` under 200 per run for profile/post scrapers. Use delays between runs. Instagram API scrapers (`apify/instagram-api-scraper`) have higher limits than browser-based ones.

**LinkedIn:** All LinkedIn Actors are community-maintained and PPE. LinkedIn actively blocks scraping at scale. Keep batch sizes under 100 profiles. Space runs at least 5 minutes apart. Expect occasional empty results.

**TikTok:** Anti-bot measures increasing. `clockworks/tiktok-scraper` handles most cases. For blocked regions, enable Apify Proxy with residential IPs.

**Google Maps:** Generally stable. Set `language: "en"` explicitly for consistent results. Large-area searches may return different results depending on zoom level - use specific location queries over broad city names.

**Amazon/E-commerce:** Heavy anti-bot. The `apify/e-commerce-scraping-tool` handles this via built-in proxy rotation. Raw HTTP requests will fail.
