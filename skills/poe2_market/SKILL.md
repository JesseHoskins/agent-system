---
name: poe2_market
description: "PoE2 currency/target prices via poe2scout, cached 1h, on-demand only"
---
Run `python3 ~/workspace/custom-skills/poe2_market/price.py <names>`. Current league — the league name is set in price.py; update it on league start. Verify live exchange before buying. No background watch unless the user asks.
Exit codes: 0 = all queries matched, 1 = at least one NO MATCH (stderr), 2 = API unreachable with no cache. Script prints cache age to stderr and falls back to stale cache on fetch failure — if output says STALE, report prices as stale, never as live. Zero-price/ApiId-less rows are skipped as junk (count on stderr).
Denomination: convert price_ex to div/chaos using live Divine/Chaos ex rates; seller pick denomination with highest ex-equivalent after rounding/fees, buyer lowest. Note liquidity/gold fee.
