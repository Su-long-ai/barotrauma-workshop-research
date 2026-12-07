#!/usr/bin/env python3
import argparse,json,pathlib,re,datetime

SYMBOLS=[
    "IsEnemySubmarine",
    "ActiveUser",
    "PirateMission",
    "InitPirates",
    "GUIStyle",
    "SetLevel",
]
def context(lines,i,radius=10):
    lo=max(0,i-radius); hi=min(len(lines),i+radius+1)
    return {
        "line":i+1,
        "start_line":lo+1,
        "end_line":hi,
        "context":[{"line":n+1,"text":lines[n][:260]} for n in range(lo,hi)]
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("moddir",type=pathlib.Path)
    ap.add_argument("--out",type=pathlib.Path,required=True)
    a=ap.parse_args()
    hits=[]
    files=[]
    for p in a.moddir.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in {".cs",".lua"}: continue
        rel=str(p.relative_to(a.moddir)).replace("\\","/")
        try: txt=p.read_text(encoding="utf-8",errors="replace")
        except Exception: continue
        lines=txt.splitlines()
        symhits=[]
        for i,line in enumerate(lines):
            for sym in SYMBOLS:
                if sym in line:
                    h={"symbol":sym,"file":rel,**context(lines,i)}
                    hits.append(h); symhits.append(h)
        if symhits: files.append({"file":rel,"hits":len(symhits)})
    exact_patterns={
        "quoted_pirate_type":'"Barotrauma.PirateMission"',
        "quoted_gui_style_type":'"Barotrauma.GUIStyle"',
        "quoted_init_pirates":'"InitPirates"',
        "quoted_set_level":'"SetLevel"'
    }
    exact_counts={}
    for key,needle in exact_patterns.items():
        per_file={}
        for p in a.moddir.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in {".cs",".lua"}: continue
            try: txt=p.read_text(encoding="utf-8",errors="replace")
            except Exception: continue
            n=txt.count(needle)
            if n: per_file[str(p.relative_to(a.moddir)).replace("\\","/")]=n
        exact_counts[key]=per_file
    report={
        "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "package":"3790825866",
        "symbols":SYMBOLS,
        "exact_counts":exact_counts,
        "files":files,
        "hits":hits
    }
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"files":files,"hit_count":len(hits)},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
