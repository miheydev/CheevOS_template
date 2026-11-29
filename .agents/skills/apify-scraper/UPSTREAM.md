# Provenance and local deviations

**Upstream:** https://github.com/apify/agent-skills → `skills/apify-ultimate-scraper`
**Pinned at:** commit `dd6bb07` (2026-08-04), plugin `apify-agent-skills` v2.0.0, Apache-2.0
**Forked:** 2026-09-07

Renamed to `apify-scraper` so it does not shadow a future clean install of the upstream plugin.

## What was changed locally

Everything added in the fork is marked **[local]** in the files, so a re-sync is a diff, not an archaeology exercise.

| # | Change | File | Why |
|---|--------|------|-----|
| 1 | Cost estimation rewritten against the real API shape: `pricingInfos[-1]`, `PRICE_PER_DATASET_ITEM` → `pricePerUnitUsd`, PPE → the `pricingPerEvent.actorChargeEvents` map with per-tier prices; estimate is a range; hard cap required before quoting | `references/gotchas.md` | Upstream read `.currentPricingInfo.pricePerEvent` — a field that does not exist — and omitted `PRICE_PER_DATASET_ITEM` entirely, so the 5 USD / 20 USD guardrails never fired |
| 2 | Money gate promoted to its own mandatory step before the first run of any Actor | `SKILL.md` (Step 2b) | Upstream let simple lookups "go straight to running", which is the step that spends money |
| 3 | `2>/dev/null` limited to commands whose output is parsed | `SKILL.md` (rule 3) | Blanket stderr suppression hid auth, quota and input errors the troubleshooting section then asked you to diagnose |
| 4 | Untrusted-input framing for everything an Actor returns | `SKILL.md` | Zero mentions of prompt injection upstream, while workflows pipe scraped text straight into model prompts |
| 5 | Personal-data and cold-outreach boundary (152-ФЗ/GDPR) | `SKILL.md` | Upstream ships LinkedIn email enrichment and Sales Navigator bulk extraction with no legal line at all |
| 6 | Description narrowed to social platforms / maps / SERP / anti-bot, with routing to `scrape-catalog` first | `SKILL.md` frontmatter | Upstream ended on "or any data extraction task" and would hijack tasks where the free path works |
| 7 | Preflight (`apify --version`, `apify info`); token only from the `APIFY_TOKEN` environment variable kept in `.env`; `source .env` and interactive login removed as auth paths | `SKILL.md` | First failure used to be a failed run; `source .env` executes arbitrary shell |
| 8 | Note that workflow guides are n8n-shaped — read them as pipeline shape, execute non-Actor steps with your own tooling | `SKILL.md` (Step 1) | 7 of 14 guides instruct "native n8n node" / "AI node" steps that do not exist outside n8n |
| 9 | Actor index dated and marked as a snapshot; tier column re-defined to match reality (partner accounts are not "Apify-maintained") | `references/actor-index.md` | Undated list of ~100 IDs ages silently; the tier rule was not checkable as written |
| 10 | Poll in ≥30s slices, stop on `FAILED`/`ABORTED`; report actual cost vs estimate; save outputs into the owning project | `SKILL.md` (Steps 3–4) | Token discipline and relative output paths |
| 11 | Skill description in Russian, body kept in English; mentions of the original fork's internal paths and notes removed | `SKILL.md`, `UPSTREAM.md`, `references/gotchas.md` | Adaptation for the template |

The 14 workflow guides under `references/workflows/` are **unmodified upstream text**.

## Re-syncing

    git clone --depth 1 https://github.com/apify/agent-skills.git <temp-folder>/apify-agent-skills
    diff -ru <temp-folder>/apify-agent-skills/skills/apify-ultimate-scraper <path-to-this-skill>

Take upstream's changes to the workflow guides and the actor index freely; for `SKILL.md` and `gotchas.md`, re-apply the **[local]** blocks on top. Before trusting a new upstream cost section, re-check the field names against `https://api.apify.com/v2/acts/<actor>` — that is exactly what upstream got wrong.

## Prerequisites on the machine

The skill needs the Apify CLI and a token in `APIFY_TOKEN`:

    npm install -g apify-cli

Without them the preflight in «Prerequisites» stops the skill with a clear message instead of a failed run.
