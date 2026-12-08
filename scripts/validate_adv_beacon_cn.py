import json,pathlib,re,sys,xml.etree.ElementTree as ET

ROOT=pathlib.Path(__file__).resolve().parents[1]
audit=ROOT/"projects"/"world_exploration_2026-12-08"/"cloud_adv_visible"/"ADV_VISIBLE_TEXT_SUMMARY_V1.json"
static_audit=ROOT/"projects"/"world_exploration_2026-12-08"/"cloud_beacon_family"/"BEACON_FAMILY_STATIC_V1.json"
pkg=ROOT/"projects"/"world_exploration_2026-12-08"/"generated_support"/"QYZ_ADV_Beacon_CN_Runtime_1.0"
out=ROOT/"projects"/"world_exploration_2026-12-08"/"adv_cn_validation"
out.mkdir(parents=True,exist_ok=True)

j=json.loads(audit.read_text(encoding="utf-8"))
labels={h["value"] for h in j["visible"] if h["tag"]=="ItemLabel" and h["attribute"]=="Text"}
dynamic_tokens={"[CurrentBiomeName]"}
expected=labels-dynamic_tokens

def unesc(s):
    return s.replace("\\t","\t").replace("\\r","\r").replace("\\n","\n").replace("\\\\","\\")

translations={}
raw_lines=(pkg/"ADV_LABEL_TRANSLATIONS.tsv").read_text(encoding="utf-8").splitlines()
if not raw_lines or raw_lines[0] != "source\tzh-Hans":
    raise SystemExit("invalid ADV translation TSV header")
for line in raw_lines[1:]:
    if not line: continue
    parts=line.split("\t",1)
    if len(parts)!=2:
        raise SystemExit(f"invalid ADV translation TSV row: {line!r}")
    src=unesc(parts[0]); zh=unesc(parts[1])
    if src in translations:
        raise SystemExit(f"duplicate source: {src!r}")
    translations[src]=zh

missing=sorted(expected-set(translations))
extra=sorted(set(translations)-expected)
empty=sorted(k for k,v in translations.items() if not v.strip())
unchanged=sorted(k for k,v in translations.items() if k==v)

# Long English words are not allowed in final translations. Standard units and
# alphanumeric model codes are allowed.
english_residue=[]
for k,v in translations.items():
    scrub=re.sub(r"\b(?:kW|MHz|km|bar|min|C|PWR)\b","",v,flags=re.I)
    scrub=re.sub(r"\b[A-Z]?\d+[A-Z0-9-]*\b","",scrub)
    words=re.findall(r"[A-Za-z]{4,}",scrub)
    if words: english_residue.append({"source":k,"translation":v,"words":words})

tree=ET.parse(pkg/"Texts"/"SimplifiedChinese.xml")
keys={str(e.tag).split("}")[-1]:("".join(e.itertext()).strip()) for e in tree.getroot()}
static_j=json.loads(static_audit.read_text(encoding="utf-8"))["2544952900"]
all_adv_subs=set(static_j["names"])
subs=[x["name"] for x in static_j["sub_descriptions"] if x.get("type")=="Player" and x.get("description")]
missing_sub_keys=[]
for s in subs:
    for prefix in ("Submarine.Name.","Submarine.Description."):
        k=prefix+s
        if not keys.get(k): missing_sub_keys.append(k)

lua=(pkg/"Lua"/"Autorun"/"adv_beacon_cn_runtime.lua").read_text(encoding="utf-8")
missing_scope_names=sorted(n for n in all_adv_subs if ('["'+n.replace("\\","\\\\").replace('"','\\"')+'"] = true') not in lua)
guards={
    "all_exact_sub_names":not missing_scope_names,
    "round_start":'Hook.Add("roundStart"' in lua,
    "item_created":'Hook.Add("item.created"' in lua,
    "signal_received":'Hook.Add("signalReceived"' in lua,
    "set_text_scope":'"set_text"' in lua,
    "itemlabel":'GetComponentString("ItemLabel")' in lua,
    "dynamic_pump_state":'PUMP%s+(%d+)%s+OFF' in lua,
    "dynamic_storage_lock":'STORAGE LOCKED' in lua,
    "dynamic_shuttle_destination":'NEXT SHUTTLE TO' in lua,
}

errors=[]
if missing: errors.append(f"missing {len(missing)} exact label translations")
if extra: errors.append(f"extra translation keys: {len(extra)}")
if empty: errors.append(f"empty translations: {len(empty)}")
if unchanged: errors.append(f"unchanged translations: {len(unchanged)}")
if english_residue: errors.append(f"English word residue in translations: {len(english_residue)}")
if missing_sub_keys: errors.append(f"missing support-sub localization keys: {len(missing_sub_keys)}")
if missing_scope_names: errors.append(f"missing ADV runtime scope names: {len(missing_scope_names)}")
if not all(guards.values()): errors.append("runtime guard/hook missing")

report={
    "audit_visible_count":j["visible_count"],
    "audit_itemlabel_count":sum(1 for h in j["visible"] if h["tag"]=="ItemLabel" and h["attribute"]=="Text"),
    "unique_itemlabels":len(labels),
    "dynamic_tokens":sorted(dynamic_tokens),
    "expected_exact_translations":len(expected),
    "translation_rows":len(translations),
    "missing":missing,
    "extra":extra,
    "empty":empty,
    "unchanged":unchanged,
    "english_residue":english_residue,
    "adv_sub_names_required":len(all_adv_subs),
    "missing_scope_names":missing_scope_names,
    "support_sub_keys_required":len(subs)*2,
    "support_sub_internal_names":subs,
    "missing_support_sub_keys":missing_sub_keys,
    "guards":guards,
    "errors":errors,
    "pass":not errors
}
(out/"ADV_CN_STATIC_GATE_V1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
if errors: sys.exit(1)
