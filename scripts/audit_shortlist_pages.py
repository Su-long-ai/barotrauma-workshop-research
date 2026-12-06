import csv,re,pathlib,json,datetime,html,urllib.request,time,concurrent.futures

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/"projects"/"latest_unrestricted_cn_2026-12-07"
SRC=BASE/"selection"/"MANUAL_SHORTLIST.csv"
OUT=BASE/"page_audit"; OUT.mkdir(parents=True,exist_ok=True)

with SRC.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
HEAD={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"}

def strip_tags(s):
    s=re.sub(r"<br\s*/?>","\n",s,flags=re.I)
    s=re.sub(r"</(?:p|div|li|h\d)>","\n",s,flags=re.I)
    s=re.sub(r"<[^>]+>"," ",s)
    s=html.unescape(s)
    s=re.sub(r"[ \t\r\f\v]+"," ",s)
    s=re.sub(r"\n\s*\n+","\n",s)
    return s.strip()

def extract_desc(t):
    pats=[
      r'<div class="workshopItemDescription"[^>]*>(.*?)</div>\s*</div>',
      r'<div class="workshopItemDescription"[^>]*>(.*?)<div class="workshopItemPreviewArea',
      r'<div id="highlightContent"[^>]*>(.*?)</div>\s*</div>'
    ]
    for p in pats:
        m=re.search(p,t,re.S|re.I)
        if m:
            x=strip_tags(m.group(1))
            if len(x)>30:return x[:50000]
    return ""

def fetch(r):
    wid=r["WorkshopId"]; url=f"https://steamcommunity.com/sharedfiles/filedetails/?id={wid}&l=english"
    err=""
    for a in range(4):
        try:
            req=urllib.request.Request(url,headers=HEAD)
            with urllib.request.urlopen(req,timeout=40) as resp:
                t=resp.read().decode("utf-8","replace")
            desc=extract_desc(t)
            reqids=list(dict.fromkeys(re.findall(r'sharedfiles/filedetails/\?id=(\d{7,12})',t)))
            reqids=[x for x in reqids if x!=wid]
            # Focused author-statement snippets from visible page text.
            txt=strip_tags(t)
            keys=[]
            for pat,label in [
                (r'.{0,180}not (?:yet )?compatible.{0,240}',"NOT_COMPATIBLE"),
                (r'.{0,180}incompatible with.{0,240}',"INCOMPATIBLE"),
                (r'.{0,180}compatible with.{0,240}',"COMPATIBLE"),
                (r'.{0,180}load order.{0,300}',"LOAD_ORDER"),
                (r'.{0,180}requires?.{0,260}',"REQUIRES"),
                (r'.{0,180}simplified chinese.{0,220}',"SIMPLIFIED_CHINESE"),
                (r'.{0,180}outdated.{0,220}',"OUTDATED"),
                (r'.{0,180}replaced by.{0,220}',"REPLACED"),
            ]:
                for m in re.finditer(pat,desc or txt,re.I|re.S):
                    keys.append(label+": "+re.sub(r"\s+"," ",m.group(0)).strip())
                    if len(keys)>=20:break
                if len(keys)>=20:break
            return wid,{"url":url,"bytes":len(t),"description":desc,"linked_ids":reqids[:80],"statements":keys,"error":""}
        except Exception as e:
            err=repr(e);time.sleep(1.5*(a+1))
    return wid,{"url":url,"bytes":0,"description":"","linked_ids":[],"statements":[],"error":err}

out={}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
    futs=[ex.submit(fetch,r) for r in rows]
    for i,f in enumerate(concurrent.futures.as_completed(futs),1):
        wid,d=f.result();out[wid]=d
        if i%25==0:print("PROGRESS",i,"/",len(rows),flush=True)

(OUT/"pages.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
audit=[]
for r in rows:
    d=out.get(r["WorkshopId"],{})
    audit.append({
      **r,
      "PageDescription":d.get("description",""),
      "PageLinkedWorkshopIds":";".join(d.get("linked_ids",[])),
      "PageStatements":" || ".join(d.get("statements",[])),
      "PageFetchError":d.get("error",""),
      "PageBytes":d.get("bytes",0),
    })
fields=list(audit[0].keys())
with (OUT/"MANUAL_SHORTLIST_PAGE_AUDIT.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(audit)

summary={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "requested":len(rows),
 "fetched":sum(not d.get("error") for d in out.values()),
 "with_description":sum(bool(d.get("description")) for d in out.values()),
 "with_links":sum(bool(d.get("linked_ids")) for d in out.values()),
 "with_statements":sum(bool(d.get("statements")) for d in out.values()),
 "errors":[{"id":k,"error":v["error"]} for k,v in out.items() if v.get("error")][:30]
}
(OUT/"PAGE_AUDIT_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False,indent=2))
