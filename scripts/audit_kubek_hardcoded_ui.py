import pathlib,sys,re,json,datetime,collections

APPID="602960";WID="3822006749"
steamlib=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/steamlib")
md=steamlib/"steamapps"/"workshop"/"content"/APPID/WID
repo=pathlib.Path(__file__).resolve().parents[1]
out=repo/"projects"/"latest_unrestricted_cn_2026-12-07"/"kubek_cn_audit"/"KUBEK_HARDCODED_UI_AUDIT_V1.json"

# APIs/patterns that commonly produce player-visible UI/chat text.
visible_markers=re.compile(
 r"(GUITextBlock|GUIButton|GUIMessageBox|GUIFrame|GUICustomComponent|AddChatMessage|ChatMessage|"
 r"CreateMessage|CreateText|ShowMessage|DisplayMessage|GameMain\.Client\.ChatBox|"
 r"GameMain\.GameSession|Hint|Tooltip|ToolTip|description|label|title|button|dialog)",
 re.I)
loc_markers=re.compile(r"(TextManager\.|LocalizedString|GetLocalized|GetText|GetTranslation|GetString)",re.I)
string_re=re.compile(r'(?<!@)"((?:\\.|[^"\\])*)"|\'((?:\\.|[^\'\\])*)\'')

records=[]
for p in md.rglob("*"):
    if not p.is_file() or p.suffix.lower() not in (".cs",".lua"):continue
    try: lines=p.read_text(encoding="utf-8",errors="ignore").splitlines()
    except:continue
    for i,line in enumerate(lines,1):
        if not visible_markers.search(line):continue
        strings=[]
        for m in string_re.finditer(line):
            s=(m.group(1) if m.group(1) is not None else m.group(2) or "").strip()
            if len(s)<2:continue
            strings.append(s)
        if not strings:continue
        # Filter obvious identifiers/paths/format fragments.
        likely=[]
        for s in strings:
            low=s.lower()
            if re.fullmatch(r"[A-Za-z0-9_.:/\\{}\[\](),+*?!<>=\-]+",s):
                continue
            if low.startswith(("http://","https://")):continue
            if re.search(r"[A-Za-z]{2}",s):
                likely.append(s)
        if not likely:continue
        records.append({
          "file":str(p.relative_to(md)).replace("\\","/"),
          "line":i,
          "uses_localization_api":bool(loc_markers.search(line)),
          "strings":likely,
          "line_excerpt":line.strip()[:600]
        })

# Also identify localization calls by key so we can quantify how common localization is in UI-producing files.
localization_calls=[]
key_re=re.compile(r'(?:TextManager\.(?:Get|GetWithVariable)|GetLocalized\w*|GetText\w*)\s*\(\s*["\']([^"\']+)["\']',re.I)
for p in md.rglob("*"):
    if not p.is_file() or p.suffix.lower() not in (".cs",".lua"):continue
    try:txt=p.read_text(encoding="utf-8",errors="ignore")
    except:continue
    keys=key_re.findall(txt)
    if keys:localization_calls.append({"file":str(p.relative_to(md)).replace("\\","/"),"keys":sorted(set(keys))[:500],"count":len(keys)})

report={
 "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "likely_visible_hardcoded_lines":len(records),
 "records":records,
 "localization_call_files":localization_calls,
 "localization_call_count":sum(x["count"] for x in localization_calls),
}
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({
 "likely_visible_hardcoded_lines":len(records),
 "records":records[:250],
 "localization_call_count":report["localization_call_count"],
 "localization_call_files":localization_calls
},ensure_ascii=False,indent=2))
