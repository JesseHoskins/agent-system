---
name: tarkov_data
description: "Tarkov Season 2 item prices, keep/sell, crafts, ammo via tarkov.dev seasonal API, cached 30m, on-demand"
---
Run `python3 ~/workspace/custom-skills/tarkov_data/tarkov.py <item|crafts|ammo|task|hideout|status> ...`
- Mode is pvp-season only. Never quote regular/PvE prices for Season 2.
- Launch: install Dec 26 2:00 AM ET, ~7-9h, servers ~9-11 AM ET. First-hours flea data will be thin/manipulated — [PRICE UNRELIABLE] flags and low offer counts mean don't act on it; verify in-game.
- Season 2 flea is locked until Peacekeeper fuel task, then Euros-only, no level locks. API prices RUB-denominated until scanners adapt — convert/flag, verify in-game before big sells. API flea `enabled` field lags the in-game lock; state.md is authority on flea status.
- Quest needs: `quest` = exact-item count, `quest_fir` = of those, FIR required; `quest_alt` = any-of alternative groups (item is one option, not a hard need). Don't tell the user to hoard for quest_alt alone.
- Keep/sell: weigh quest+hideout FIR needs and the user's modifier build (recorded in their state file) over raw flea price. Meds/splints/food/backpacks scarcer (Supply Shortage); fuel cans = Flea unlock, keep.
- Crafts: only rank crafts whose station+level the user has (state.md); --fast if their build has a crafting-speed modifier. Prices pass a sanity filter (offer count + lastLow/avg divergence) — filtered-out crafts are data problems, not zero profit.
- Read the user's state (build, level/traders/hideout/Euros/tasks) from state.md beside this file (copy state.template.md to state.md to start yours) before answering; update it as he reports progress, ask if unknown, don't assume.
- On-demand only; no background watch unless the user asks. Wiki for task/spawn text; tarkov-market only if seasonal prices lag (Pro API).
