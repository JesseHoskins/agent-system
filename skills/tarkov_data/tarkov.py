#!/usr/bin/env python3
"""Tarkov seasonal data via tarkov.dev JSON API (pvp-season), cached 30m.
Usage:
  tarkov.py item <name...>        keep/sell: flea/trader/per-slot + quest/hideout/craft needs
  tarkov.py crafts [station]      top craft profit/hour (Fast Crafting = duration/2 if --fast)
  tarkov.py ammo <caliber...>     ammo pen/dmg/price sorted by penetration
  tarkov.py status                flea state + data freshness
Prices pre-launch are stale Season-1 leftovers; check 'updated' before trusting.
Season 2 flea is Euros-only once unlocked; API prices are RUB-denominated until scanners adapt.
"""
import json, os, sys, time, urllib.request

BASE = "https://json.tarkov.dev/pvp-season"
CACHE = os.path.join(os.path.dirname(__file__), "cache")
TTL = 1800

def fetch(name):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name + ".json")
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < TTL:
        return json.load(open(p))
    req = urllib.request.Request(f"{BASE}/{name}", headers={"User-Agent": "muse-tarkov-data/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)["data"]
    json.dump(data, open(p, "w"))
    return data

def load():
    items = fetch("items")["items"]
    tr = fetch("items_en")
    traders = fetch("traders"); ttr = fetch("traders_en")
    for i in items.values():
        i["_name"] = tr.get(i["name"], i["normalizedName"])
        i["_short"] = tr.get(i["shortName"], "")
    tname = {tid: ttr.get(t["name"], t["normalizedName"]) for tid, t in traders.items()}
    return items, tname

def flea(i): return i.get("lastLowPrice") or i.get("avg24hPrice") or 0
def best_trader(i, tname):
    s = i.get("sellToTrader") or []
    if not s: return None
    b = max(s, key=lambda x: x.get("priceRUB") or 0)
    return tname.get(b["trader"], "?"), b.get("priceRUB") or 0, b.get("currency")

_NEEDS = None
def _datasets():
    global _NEEDS
    if _NEEDS is None:
        _NEEDS = (fetch("tasks")["tasks"], fetch("hideout"), fetch("crafts"), fetch("barters"))
    return _NEEDS

def needs(item_id):
    # Quest objectives carry an `items` list: len==1 = that item is required (count applies,
    # foundInRaid flag matters); len>1 = any-of alternatives, counted separately as quest_alt.
    out = {"quest": 0, "quest_fir": 0, "quest_alt": 0, "hideout": 0, "craft_in": 0, "barter_in": 0}
    try:
        tasks, hide, crafts, barters = _datasets()
        for t in tasks.values():
            for o in t.get("objectives", []):
                its = o.get("items") or ([o["item"]] if o.get("item") else [])
                if item_id not in its or o.get("type") not in ("findItem", "giveItem"):
                    continue
                if len(its) == 1:
                    out["quest"] += o.get("count") or 1
                    if o.get("foundInRaid"): out["quest_fir"] += o.get("count") or 1
                else:
                    out["quest_alt"] += 1
        for st in hide.values():
            for lv in st.get("levels", []):
                for r in lv.get("itemRequirements", []):
                    if r.get("item") == item_id: out["hideout"] += r.get("count") or 0
        for c in crafts:
            for r in c.get("requiredItems", []):
                if r.get("item") == item_id and not r.get("attributes", {}).get("tool"):
                    out["craft_in"] += 1
        for b in barters:
            for r in b.get("requiredItems", []):
                if r.get("item") == item_id: out["barter_in"] += 1
    except Exception as e:
        out["error"] = str(e)
    return out

def sane(i):
    """True when flea prices look usable (guards manipulated/stale listings)."""
    lo, av = i.get("lastLowPrice") or 0, i.get("avg24hPrice") or 0
    if not lo or (i.get("lastOfferCount") or 0) < 3: return False
    return not (av and (av > 5 * lo or lo > 5 * av))

def cmd_item(q):
    items, tname = load()
    ql = q.lower()
    hits = [i for i in items.values() if ql in i["_name"].lower() or ql == i["_short"].lower()
            or ql.replace(" ", "-") in i["normalizedName"]]
    hits.sort(key=lambda i: (len(i["_name"])))
    for i in hits[:6]:
        slots = max(1, i["width"] * i["height"])
        bt = best_trader(i, tname)
        print(f"{i['_name']} ({i['_short']}) {i['width']}x{i['height']} base {i.get('basePrice',0):,}")
        print(f"  flea lastLow {flea(i):,} avg24h {i.get('avg24hPrice') or 0:,} offers {i.get('lastOfferCount')} per-slot {flea(i)//slots:,} updated {i.get('updated')}" + ("" if sane(i) else "  [PRICE UNRELIABLE: lastLow/avg diverge]"))
        if bt: print(f"  best trader sell: {bt[0]} {bt[1]:,} RUB ({bt[2]})")
        bf = i.get("buyFromTrader") or []
        if bf:
            b = min(bf, key=lambda x: x.get("priceRUB") or 1e18)
            print(f"  cheapest trader buy: {tname.get(b['trader'],'?')} {b.get('priceRUB') or 0:,} RUB LL{b.get('minTraderLevel') or 1}" + (" task-locked" if b.get("taskUnlock") else ""))
        print(f"  needs: {needs(i['id'])}  cultist base-value contribution {i.get('basePrice',0):,}")
        p = i.get("properties") or {}
        if p: print(f"  props: {json.dumps(p)[:300]}")
    if not hits: print("no match")

def cmd_crafts(station=None, fast=False):
    items, tname = load()
    hide = fetch("hideout"); htr = fetch("hideout_en")
    sname = {sid: htr.get(s["name"], s["normalizedName"]) for sid, s in hide.items()}
    rows = []
    for c in fetch("crafts"):
        sn = sname.get(c.get("station"), "?")
        if station and station.lower() not in sn.lower(): continue
        ings = [r for r in c["requiredItems"] if r["item"] in items and not r.get("attributes", {}).get("tool")]
        if any(not flea(items[r["item"]]) or not sane(items[r["item"]]) for r in ings): continue
        cost = sum(flea(items[r["item"]]) * r["count"] for r in ings)
        prod = c.get("productItem") or {}
        rev = flea(items[prod["item"]]) * prod.get("count", 1) if prod.get("item") in items else 0
        dur = c.get("duration") or 1
        if fast: dur //= 2
        if rev and cost and sane(items[prod["item"]]):
            rows.append(((rev - cost) / (dur / 3600), rev - cost, sn, c.get("level"),
                         items[prod["item"]]["_short"] or items[prod["item"]]["_name"],
                         dur // 60))
    for r in sorted(rows, reverse=True)[:15]:
        print(f"{r[0]:,.0f}/h profit {r[1]:,} {r[2]} L{r[3]} -> {r[4]} ({r[5]}m)")

def cmd_ammo(q):
    items, tname = load()
    ql = q.lower().replace(" ", "")
    rows = []
    for i in items.values():
        p = i.get("properties") or {}
        if "penetrationPower" not in p: continue
        cal = (p.get("caliber") or "").lower().replace("caliber", "")
        if ql in i["_name"].lower().replace(" ", "") or (cal and ql in cal):
            rows.append((p["penetrationPower"], p.get("damage"), i["_name"], flea(i), p.get("armorDamage")))
    for r in sorted(rows, reverse=True)[:20]:
        print(f"pen {r[0]} dmg {r[1]} armorDmg {r[4]} flea {r[3]:,} {r[2]}")

def cmd_task(q):
    items, tname = load()
    tasks = fetch("tasks")["tasks"]; ttr = fetch("tasks_en")
    for t in tasks.values():
        nm = ttr.get(t["name"], "")
        if q.lower() not in nm.lower(): continue
        print(f"{nm} — trader {tname.get(t.get('trader'),'?')} minLvl {t.get('minPlayerLevel')}")
        for o in t.get("objectives", []):
            its = o.get("items") or ([o["item"]] if o.get("item") else [])
            names = ", ".join(items[x]["_short"] or items[x]["_name"] for x in its if x in items)
            print(f"  {o.get('type')} x{o.get('count') or 1}{' FIR' if o.get('foundInRaid') else ''}: {names or ttr.get(o.get('description',''),'')[:80]}")

def cmd_hideout(q):
    items, tname = load()
    hide = fetch("hideout"); htr = fetch("hideout_en")
    for sid, st in hide.items():
        nm = htr.get(st["name"], st["normalizedName"])
        if q and q.lower() not in nm.lower(): continue
        for lv in st.get("levels", []):
            reqs = [f"{items[r['item']]['_short'] or items[r['item']]['_name']} x{r['count']}" for r in lv.get("itemRequirements", []) if r["item"] in items]
            print(f"{nm} L{lv['level']} ({(lv.get('constructionTime') or 0)//3600}h): {', '.join(reqs)}")

def cmd_status():
    d = fetch("items")
    print("flea (API view, may lag in-game lock):", json.dumps(d.get("fleaMarket"))[:200])
    ups = sorted((i.get("updated") or "" for i in d["items"].values()), reverse=True)[:3]
    print("newest item updates:", ups)
    try:
        req = urllib.request.Request("https://json.tarkov.dev/status", headers={"User-Agent": "muse-tarkov-data/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            s = json.load(r)["data"]
        print("servers:", [(x["name"], x["statusCode"]) for x in s.get("currentStatuses", [])])
    except Exception as e:
        print("server status unavailable:", e)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    cmd, rest = a[0], a[1:]
    if cmd == "item": cmd_item(" ".join(rest))
    elif cmd == "crafts": cmd_crafts(rest[0] if rest and rest[0] != "--fast" else None, "--fast" in rest)
    elif cmd == "ammo": cmd_ammo(" ".join(rest))
    elif cmd == "task": cmd_task(" ".join(rest))
    elif cmd == "hideout": cmd_hideout(" ".join(rest))
    elif cmd == "status": cmd_status()
    else: print(__doc__)
