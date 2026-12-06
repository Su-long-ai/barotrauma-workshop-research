import urllib.request, urllib.parse, json, re, html, time, pathlib, datetime, collections

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
OUT=BASE/"dependency_audit"; OUT.mkdir(parents=True,exist_ok=True)

TARGETS={
"NEUTRAL":[
"3073925793","3736991687","2559634234","3848036735","3621263586","3623124595",
"2811300302","3783463427","3702794488","2518816103","3218219821","2772926011",
"2389600483","2544952900","2764968387","2852411866"],
"MEDICAL":["3744761298","3850130219"],
"VWO":["2954637344"],
"TOUHOU":["2941124988","3561979908","3578631758","3846835191","3804378948"],
"BAROVERHAUL":["3279470465","3272104490"],
"AI":["3822006749"],
"SONAR_REAL":["3846673823"],
"SONAR_TACTICAL":["3755729681","3816533832"],
"HEALTH_UI":["3231293294","3638836658"],
"CLIENT_3D":["3847199015","3850639038"],
"EK_DEFINITIVE":["3454053631"],
"EK_REMASTERED":["2995424153","3000949045","3008781099"],
"COL":["3028141718"],
}
all_ids=list(dict.fromkeys(x for xs in TARGETS.values() for x in xs))
HEAD={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"}

def clean(s):
    s=re.sub(r"<br\s*/?>","\n",s,flags=re.I)
    s=re.sub(r"</(?:p|div|li|h\d|tr)>","\n",s,flags=re.I)
    s=re.sub(r"<[^>]+>"," ",s)
    s=html.unescape(s)
    s=re.sub(r"[ \t\r\f\v]+"," ",s)
    s=re.sub(r"\n\s*\n+","\n",s)
    return s.strip()

def fetch_page(wid):
    url=f"https://steamcommunity.com/sharedfiles/filedetails/?id={wid}&l=english"
    last=""
    for a in range(6):
        try:
            req=urllib.request.Request(url,headers=HEAD)
            with urllib.request.urlopen(req,timeout=45) as resp:
                raw=resp.read().decode("utf-8","replace")
            return raw,""
        except Exception as e:
            last=repr(e)
            time.sleep(5*(a+1))
    return "",last

def section(raw, cls):
    m=re.search(rf'<div[^>]+class="[^"]*{re.escape(cls)}[^"]*"[^>]*>(.*?)</div>\s*</div>',raw,re.I|re.S)
    return m.group(1) if m else ""

def extract_required(raw, wid):
    # Steam's Required Items area uses requiredItemsContainer; fall back to a bounded block near heading text.
    blocks=[]
    for pat in [
        r'<div[^>]+class="[^"]*requiredItemsContainer[^"]*"[^>]*>(.*?)</div>\s*</div>',
        r'Required Items(.*?)(?:Created by|See all|Workshop|Popular Discussions|<div class="workshopItemDescription")'
    ]:
        m=re.search(pat,raw,re.I|re.S)
        if m: blocks.append(m.group(1))
    ids=[]
    names={}
    for b in blocks:
        for m in re.finditer(r'href="https?://steamcommunity\.com/(?:sharedfiles|workshop)/filedetails/\?id=(\d{6,12})[^"]*"[^>]*>(.*?)</a>',b,re.I|re.S):
            rid=m.group(1)
            if rid==wid: continue
            if rid not in ids: ids.append(rid)
            label=clean(m.group(2))
            if label: names[rid]=label[:300]
        for rid in re.findall(r'(?:sharedfiles|workshop)/filedetails/\?id=(\d{6,12})',b,re.I):
            if rid!=wid and rid not in ids: ids.append(rid)
    return ids,names

def extract_title(raw):
    for pat in [r'<div class="workshopItemTitle">\s*(.*?)\s*</div>',r'<title>\s*(.*?)\s*:: Steam Workshop']:
        m=re.search(pat,raw,re.I|re.S)
        if m:return clean(m.group(1))
    return ""

def extract_desc(raw):
    m=re.search(r'<div class="workshopItemDescription"[^>]*>(.*?)</div>\s*</div>',raw,re.I|re.S)
    if m:return clean(m.group(1))[:60000]
    return ""

KEYS=[
("LOAD_ORDER",r'.{0,220}(?:load order|place .* above|place .* below|put .* above|put .* below|higher in the load order|lower in the load order).{0,360}'),
("REQUIRES",r'.{0,180}(?:requires?|dependency|dependencies|need(?:s)? lua|need(?:s)? luacs|c# enabled).{0,360}'),
("INCOMPATIBLE",r'.{0,180}(?:incompatible|not compatible|conflict(?:s|ing)? with|do not use with|don.?t use with).{0,360}'),
("COMPATIBLE",r'.{0,180}(?:compatible with|works with|should be compatible).{0,360}'),
("VERSION",r'.{0,140}(?:1\.15\.[0-9.]+|current tested barotrauma version|barotrauma version|companion update|home & harbor).{0,240}'),
("CHINESE",r'.{0,140}(?:simplified chinese|chinese|简体中文|中文|汉化).{0,240}'),
]
def statements(desc):
    out=[]
    for label,pat in KEYS:
        for m in re.finditer(pat,desc,re.I|re.S):
            t=re.sub(r"\s+"," ",m.group(0)).strip()
            if t and (label,t) not in out:
                out.append((label,t))
            if len(out)>=35:return out
    return out

results={}
for i,wid in enumerate(all_ids,1):
    raw,err=fetch_page(wid)
    if not raw:
        results[wid]={"error":err}; print("FAIL",wid,err,flush=True); continue
    req,names=extract_required(raw,wid)
    desc=extract_desc(raw)
    results[wid]={
      "title":extract_title(raw),
      "required_ids":req,
      "required_names":names,
      "description":desc,
      "statements":[{"kind":k,"text":t} for k,t in statements(desc)],
      "bytes":len(raw),
      "error":"",
    }
    print("OK",i,"/",len(all_ids),wid,results[wid]["title"],"req",req,flush=True)
    time.sleep(3.2)

# Live metadata for discovered required IDs as well.
closure_ids=list(dict.fromkeys(all_ids+[x for d in results.values() for x in d.get("required_ids",[])]))
details=[]
for start in range(0,len(closure_ids),100):
    batch=closure_ids[start:start+100]
    form={"itemcount":len(batch)}
    for j,wid in enumerate(batch): form[f"publishedfileids[{j}]"]=wid
    req=urllib.request.Request(
      "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/",
      data=urllib.parse.urlencode(form).encode(),headers=HEAD)
    with urllib.request.urlopen(req,timeout=45) as resp:
        p=json.loads(resp.read().decode("utf-8","replace"))
    details.extend(p.get("response",{}).get("publishedfiledetails",[]))
by={str(d.get("publishedfileid")):d for d in details}

edges=[]
for wid,d in results.items():
    for rid in d.get("required_ids",[]):
        rd=by.get(rid,{})
        ts=rd.get("time_updated")
        edges.append({
          "RootId":wid,
          "RootTitle":d.get("title",""),
          "RequiredId":rid,
          "RequiredTitle":rd.get("title") or d.get("required_names",{}).get(rid,""),
          "RequiredApiResult":rd.get("result",""),
          "RequiredUpdatedUTC":datetime.datetime.fromtimestamp(ts,datetime.timezone.utc).isoformat() if ts else "",
          "RequiredLifetimeSubscriptions":rd.get("lifetime_subscriptions",""),
        })

import csv
with (OUT/"REQUIRED_EDGES_V2.csv").open("w",encoding="utf-8-sig",newline="") as f:
    fields=["RootId","RootTitle","RequiredId","RequiredTitle","RequiredApiResult","RequiredUpdatedUTC","RequiredLifetimeSubscriptions"]
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(edges)

with (OUT/"PAGE_AUDIT_V2.json").open("w",encoding="utf-8") as f:
    json.dump({"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"targets":TARGETS,"pages":results},f,ensure_ascii=False,indent=2)

# Profile-level closure summary.
target_set=set(all_ids)
summary={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "target_pages":len(all_ids),
 "fetched_pages":sum(not d.get("error") for d in results.values()),
 "failed_pages":[{"id":wid,"error":d.get("error")} for wid,d in results.items() if d.get("error")],
 "required_edges":len(edges),
 "external_required_ids":sorted(set(e["RequiredId"] for e in edges if e["RequiredId"] not in target_set)),
 "profiles":{},
}
for prof,ids in TARGETS.items():
    req=sorted(set(r for wid in ids for r in results.get(wid,{}).get("required_ids",[])))
    summary["profiles"][prof]={
      "roots":ids,
      "required_ids":req,
      "external_required_ids":[r for r in req if r not in ids],
    }
(OUT/"DEPENDENCY_SUMMARY_V2.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
