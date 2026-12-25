import json,urllib.request,urllib.parse,sys,time,os
cache="/tmp/poe2scout_items.json"; league="Conquerors of Wraeclast"  # league: update on league start
def eprint(*a): print(*a,file=sys.stderr)
def fetch(url):
 req=urllib.request.Request(url,headers={"User-Agent":"your agent price check"}); return json.load(urllib.request.urlopen(req,timeout=20))
def items():
 if os.path.exists(cache) and time.time()-os.path.getmtime(cache)<3600:
  age=int((time.time()-os.path.getmtime(cache))//60); eprint(f"cache: {age}m old"); return json.load(open(cache)),False
 try:
  d=fetch(f"https://api.poe2scout.com/poe2/Leagues/{urllib.parse.quote(league)}/Items")
  json.dump(d,open(cache,"w")); eprint("cache: fresh fetch"); return d,False
 except Exception as ex:
  if os.path.exists(cache):
   age=int((time.time()-os.path.getmtime(cache))//60); eprint(f"cache: STALE {age}m old (fetch failed: {ex})"); return json.load(open(cache)),True
  eprint(f"ERROR: poe2scout unreachable: {ex}"); sys.exit(2)
data,stale=items(); rows=data if isinstance(data,list) else data.get("Items",data.get("items",[]))
eprint("rows",len(rows))
queries=sys.argv[1:] or ["Uhtred","Azcapa","Divine Orb","Chaos Orb"]
any_miss=False
for q in queries:
 exact=[]; partial=[]; junk=0
 for r in rows:
  name=str(r.get("Name") or r.get("Text") or "")
  if q.lower() not in name.lower(): continue
  price=r.get("CurrentPrice"); api=r.get("ApiId")
  if (price is None or price==0 or not api) and name.lower()!=q.lower(): junk+=1; continue
  (exact if name.lower()==q.lower() else partial).append((name,price,api))
 if junk: eprint(f"{q}: skipped {junk} junk rows")
 if not exact and not partial:
  eprint(f"NO MATCH: {q}"); any_miss=True; continue
 for name,price,api in exact+partial: print(name,price,api)
if stale: eprint("WARNING: results from stale cache")
sys.exit(1 if any_miss else 0)
