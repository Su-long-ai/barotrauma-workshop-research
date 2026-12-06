import pathlib,csv,urllib.request,urllib.parse,json,time,datetime
b=pathlib.Path(__file__).resolve().parents[1] / "data" / "latest"
with (b/"COLLECTION_MEMBERSHIP_EXPANDED.csv").open(encoding="utf-8-sig",newline="") as f: mem=list(csv.DictReader(f))
with (b/"BROWSE_SAMPLE_EXPANDED.csv").open(encoding="utf-8-sig",newline="") as f: sample=list(csv.DictReader(f))
known={r["WorkshopId"] for r in sample}
ids=list(dict.fromkeys(r["ChildID"] for r in mem if r["ChildID"] and r["ChildID"] not in known))
details=[]
for start in range(0,len(ids),100):
 batch=ids[start:start+100]; form={"itemcount":len(batch)}
 for i,wid in enumerate(batch):form[f"publishedfileids[{i}]"]=wid
 req=urllib.request.Request("https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/",data=urllib.parse.urlencode(form).encode(),headers={"User-Agent":"Mozilla/5.0"})
 err=None
 for attempt in range(3):
  try:
   with urllib.request.urlopen(req,timeout=45) as resp: payload=json.loads(resp.read().decode("utf-8"))
   ds=payload.get("response",{}).get("publishedfiledetails",[]);details.extend(ds)
   print("BATCH",start//100+1,"requested",len(batch),"returned",len(ds),flush=True);err=None;break
  except Exception as e:
   err=repr(e);print("RETRY",start//100+1,attempt+1,err,flush=True);time.sleep(2*(attempt+1))
 if err:print("FAILED",start//100+1,err,flush=True)
 time.sleep(.35)
(b/"COLLECTION_CHILD_DETAILS_EXPANDED.json").write_text(json.dumps(details,ensure_ascii=False,indent=2),encoding="utf-8")
rows=[]
for d in details:
 ts=d.get("time_updated")
 rows.append({"WorkshopId":d.get("publishedfileid",""),"Title":d.get("title",""),"Result":d.get("result",""),
  "Tags":"; ".join(x.get("tag","") for x in d.get("tags",[]) or [] if isinstance(x,dict)),
  "Subscriptions":d.get("subscriptions",""),"LifetimeSubscriptions":d.get("lifetime_subscriptions",""),
  "UpdatedUTC":datetime.datetime.fromtimestamp(ts,datetime.timezone.utc).isoformat() if ts else "",
  "Description":d.get("file_description",""),"URL":"https://steamcommunity.com/sharedfiles/filedetails/?id="+str(d.get("publishedfileid",""))})
with (b/"COLLECTION_CHILD_DETAILS_EXPANDED.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ["WorkshopId","Title","Result","Tags"]);w.writeheader();w.writerows(rows)
print("DONE CHILD IDS",len(ids),"DETAILS",len(details),"VALID",sum(1 for d in details if d.get("result")==1))

