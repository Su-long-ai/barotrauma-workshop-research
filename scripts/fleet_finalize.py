#!/usr/bin/env python3
"""Create role-aware static fleet manifests from calibrated entity evidence."""
from __future__ import annotations
import argparse,csv,json,re
from collections import defaultdict, Counter
from pathlib import Path

CARRIER=re.compile(r"(carrier|mothership|航母|母舰)",re.I)
BATTLE=re.compile(r"(battleship|battlecruiser|dreadnought|战列|无畏|战巡)",re.I)
ATTACK=re.compile(r"(attack|assault|cruiser|destroyer|frigate|攻击|突击|巡洋|驱逐|护卫)",re.I)
SUPPORT=re.compile(r"(transport|support|science|research|mining|civilian|cargo|运输|支援|科研|研究|采矿|民用|货运)",re.I)
LINKED_PAYLOAD=re.compile(r"(icbm|missile|torpedo|rocket|bullet|warhead|projectile|munition|container|signal.?tower|decoy.?pod|mine|depth.?charge|p-39|shells?[\\/].*plate|(?:armor|armour).?plate|bay.?door|hatch|elevator|lift|collider|periscope|mechanic|engine|引擎|(?:^|[\\/_ -])hook|(?:^|[\\/_ -])motor(?=$|[\\/_ .-]|\\d)|plate[_ -]?\d|核弹|导弹|鱼雷|弹头|炮弹|子弹|货柜|集装箱|诱饵|外甲|装甲板|舱门|闸门|升降|电梯|轿厢|对撞机)",re.I)
CRAFT_REF=re.compile(r"(shuttle|drone|fighter|bomber|aircraft|motorcycle|fpv|艇|穿梭|无人机|战斗机|轰炸机|舰载机)",re.I)
NON_VESSEL_SEMANTIC=re.compile(r"(circuit|logic.?collection|component.?collection|assembly|template|example|demo|reactor|junction.?box|电路|逻辑组件|组件合集|模板|示例|演示|反应堆|配电箱|电梯轿厢|轨道电梯|对撞机)",re.I)
VISIBLE_ENGLISH_UI=re.compile(r"\b(undocking|docking|close\s+hatch|open\s+hatch|ammunition|railgun\s+ammo|medical\s+fabricator|research\s+station|navigation\s+terminal|ballast|reactor\s+room|battery\s+level|engine\s+room|automatic\s+door|manual\s+door|warning)\b",re.I)
CROSS_ROUTE_CONTENT=re.compile(r"(?:^|;)(?:character|missions?|randomevents?|factions?|npcsets?|npcconversations?|locationtypes?|outpostmodules?):",re.I)

def n(r,k):
    try:return float(r.get(k) or 0)
    except:return 0.0
def read(path):
    with Path(path).open("r",encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def read_overrides(path):
    p=Path(path)
    if not p.exists(): return {}
    return {r["WorkshopId"]:r for r in read(p) if r.get("WorkshopId")}
def read_sub_overrides(path):
    p=Path(path)
    if not p.exists(): return {}
    return {(r.get("WorkshopId",""),r.get("SubName","")):r for r in read(p) if r.get("WorkshopId") and r.get("SubName")}

def linked_entity_breakdown(r):
    refs=[x.strip() for x in str(r.get("LinkedSubmarineRefs","") or "").split(";") if x.strip()]
    if refs:
        payload=sum(1 for x in refs if LINKED_PAYLOAD.search(x) and not CRAFT_REF.search(x))
        return max(0,len(refs)-payload),payload
    total=int(n(r,"LinkedSubmarineCount"))
    return total,0
def semantic_craft_count(r):
    refs=[x.strip() for x in str(r.get("LinkedSubmarineRefs","") or "").split(";") if x.strip()]
    return sum(1 for x in refs if CRAFT_REF.search(x))


def visible_english_ui(r):
    samples=str(r.get("VisibleTextSamples","") or "")
    if not samples:
        return False
    if VISIBLE_ENGLISH_UI.search(samples):
        return True
    # A pure-English multiword literal in a visible text field is a review blocker.
    # Bilingual labels remain allowed because the Chinese rendering is present alongside it.
    for segment in samples.split("||"):
        s=" ".join(segment.split()).strip()
        if not s or re.search(r"[\u3400-\u9fff]",s):
            continue
        words=re.findall(r"[A-Za-z]{2,}",s)
        if len(words)>=2 and sum(len(x) for x in words)>=8:
            return True
    return False

def vessel_fingerprint(r):
    keys=("Width","Height","HullCount","StructureCount","ItemCount","TurretCount","LargeTurretCount",
          "EngineCount","DockingPortCount","LogicItemCount","FabricatorCount","DeconstructorCount",
          "MedicalFacilityCount","LinkedSubmarineRefs")
    return "|".join(str(r.get(k,"") or "") for k in keys)

def vessel_family_key(r):
    s=str(r.get("SubName","") or "").lower()
    s=re.sub(r"\[[^\]]*(?:fps|version|ver\.?)[^\]]*\]"," ",s,flags=re.I)
    s=re.sub(r"\b(?:mk|mark|ver(?:sion)?|v)\s*[-_. ]*[a-z0-9ivx]+\b"," ",s,flags=re.I)
    s=re.sub(r"\b(?:pro|plus|remade|fixed?|fix|dlc|fps)\b"," ",s,flags=re.I)
    s=re.sub(r"[\s_\-–—:：/\\()（）\[\]{}]+","",s)
    return s[:160]

def role(r, override=None):
    if override and override.get("ForceRole"):
        return override["ForceRole"]
    name=" ".join((r.get("PackageName",""),r.get("SubName",""),r.get("SubClass","")))
    sh=int(n(r,"PackageShuttleCount")); linked,_=linked_entity_breakdown(r); semantic_craft=semantic_craft_count(r); docks=int(n(r,"DockingPortCount")); tur=int(n(r,"TurretCount"))
    if CARRIER.search(name) or semantic_craft>=3:return "CARRIER"
    if BATTLE.search(name) or tur>=20:return "BATTLESHIP"
    if SUPPORT.search(name):return "SUPPORT"
    if ATTACK.search(name) or tur>=8:return "ATTACK"
    if n(r,"FabricatorCount")+n(r,"DeconstructorCount")+n(r,"MedicalFacilityCount")>=3:return "SUPPORT"
    return "GENERAL"
def role_reason(r, override=None):
    if override and override.get("ForceRole"):
        return "external_role_override"
    name=" ".join((r.get("PackageName",""),r.get("SubName",""),r.get("SubClass","")))
    linked,_=linked_entity_breakdown(r)
    semantic_craft=semantic_craft_count(r)
    tur=int(n(r,"TurretCount"))
    if CARRIER.search(name): return "explicit_carrier_or_mothership_name"
    if semantic_craft>=3: return f"semantic_linked_craft_count={semantic_craft}"
    if BATTLE.search(name): return "explicit_battleship_or_dreadnought_name"
    if tur>=20: return f"heavy_turret_count={tur}"
    if SUPPORT.search(name): return "explicit_support_research_logistics_name"
    if ATTACK.search(name): return "explicit_attack_cruiser_destroyer_name"
    if tur>=8: return f"attack_turret_count={tur}"
    facilities=int(n(r,"FabricatorCount")+n(r,"DeconstructorCount")+n(r,"MedicalFacilityCount"))
    if facilities>=3: return f"support_facilities={facilities}"
    return "balanced_or_unclassified_general"

def current(r):return r.get("VersionCompat") in {"EXACT","CURRENT_LINE"}
def default_ok(r):return current(r) and r.get("FleetEnvironment") in {"GENERIC","NEUTRAL_EA"}
def performance_load(r):
    return (
        n(r,"ItemCount")
        + n(r,"StructureCount")*0.45
        + n(r,"LogicItemCount")*3.0
        + n(r,"TurretCount")*8.0
        + n(r,"LinkedSubmarineCount")*150.0
    )
def performance_risk(load):
    if load < 2200: return "LOW"
    if load < 4000: return "MODERATE"
    if load < 6500: return "HIGH"
    return "EXTREME"
def selection_penalty(load):
    return max(0.0,load-2000.0)*0.06 + max(0.0,load-5000.0)*0.06
def role_score(r,rr):
    base=n(r,"FleetScore")
    if rr=="CARRIER":
        linked,_=linked_entity_breakdown(r)
        return base+linked*110+n(r,"PackageShuttleCount")*45+n(r,"DockingPortCount")*8
    if rr=="BATTLESHIP":return base+n(r,"LargeTurretCount")*12+n(r,"ArmorScore")*2
    if rr=="ATTACK":return base+n(r,"CombatScore")*.25+n(r,"MobilityScore")*3
    if rr=="SUPPORT":return base+n(r,"SupportScore")*5+n(r,"StorageItemCount")*2+n(r,"FabricatorCount")*25+n(r,"DeconstructorCount")*20+n(r,"MedicalFacilityCount")*20
    return base+n(r,"AutomationScore")*2

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--scan-dir",required=True)
    ap.add_argument("--out-dir",required=True)
    ap.add_argument("--overrides",default="projects/latest_unrestricted_cn_2026-12-07/fleet/EXTERNAL_COMPAT_OVERRIDES_V1.csv")
    ap.add_argument("--steam-dependency-flags",default="")
    ap.add_argument("--runtime-evidence",default="projects/latest_unrestricted_cn_2026-12-07/fleet/EXTERNAL_RUNTIME_EVIDENCE_V1.csv")
    ap.add_argument("--sub-overrides",default="projects/latest_unrestricted_cn_2026-12-07/fleet/EXTERNAL_SUB_OVERRIDES_V1.csv")
    ap.add_argument("--carrier-integrity",default="projects/latest_unrestricted_cn_2026-12-07/fleet/EXTERNAL_CARRIER_INTEGRITY_V1.csv")
    ap.add_argument("--accepted-runtime",default="projects/latest_unrestricted_cn_2026-12-07/fleet/runtime_full_v4_v1/RESULT.json")
    a=ap.parse_args()
    scan=Path(a.scan_dir);out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True)
    runtime_rows=read(a.runtime_evidence) if a.runtime_evidence and Path(a.runtime_evidence).exists() else []
    runtime_by_exact={(r.get("WorkshopId",""),r.get("SubName","")):r for r in runtime_rows}
    overrides=read_overrides(a.overrides)
    sub_overrides=read_sub_overrides(a.sub_overrides)
    carrier_integrity=read_sub_overrides(a.carrier_integrity)
    steam_flags=read_overrides(a.steam_dependency_flags) if a.steam_dependency_flags else {}
    accepted_pairs=set()
    accepted_runtime_present=False
    arp=Path(a.accepted_runtime) if a.accepted_runtime else None
    if arp and arp.exists():
        try:
            ar=json.loads(arp.read_text(encoding="utf-8"))
            if ar.get("pass"):
                accepted_pairs={(str(x.get("workshop_id","")),str(x.get("submarine",""))) for x in ar.get("results",[]) if x.get("pass")}
                accepted_runtime_present=bool(accepted_pairs)
        except Exception:
            accepted_pairs=set();accepted_runtime_present=False
    rs=read(scan/"FLEET_PLAYER_SUBS_V1.csv")
    for r in rs:
        wid=r.get("WorkshopId","")
        root_ov=overrides.get(wid,{})
        sub_ov=sub_overrides.get((wid,r.get("SubName","")),{})
        ov=dict(root_ov)
        ov.update({k:v for k,v in sub_ov.items() if v not in {"",None}})
        sf=steam_flags.get(wid,{})
        r["ExternalOverrideReason"]=ov.get("Reason","")
        r["ExternalRequiredWorkshopIds"]=ov.get("RequiredWorkshopIds","")
        r["SteamRequiredWorkshopIds"]=sf.get("RequiredWorkshopIds","")
        r["SteamRequiredTitles"]=sf.get("RequiredTitles","")
        r["SteamRequiredItemCount"]=sf.get("ResolvedChildCount","")
        r["SteamNumChildrenReported"]=sf.get("NumChildrenReported","")
        r["SteamDetectedMilitaryEnvironment"]=sf.get("DetectedMilitaryEnvironment","")
        r["SteamTimeUpdatedUTC"]=sf.get("SteamTimeUpdatedUTC","")
        base_env=ov.get("ForceEnvironment") or r.get("FleetEnvironment","GENERIC")
        auto_env=sf.get("DetectedMilitaryEnvironment","GENERIC") or "GENERIC"
        if auto_env!="GENERIC":
            if base_env in {"","GENERIC"}:
                base_env=auto_env
            elif base_env!=auto_env:
                base_env="MILITARY_CONFLICT"
        r["FleetEnvironment"]=base_env
        linked_craft,linked_payload=linked_entity_breakdown(r)
        r["LinkedCraftCountV2"]=linked_craft
        r["LinkedPayloadCountV2"]=linked_payload
        r["FleetRoleV2"]=role(r,ov)
        r["FleetRoleReason"]=role_reason(r,ov)
        ci=carrier_integrity.get((wid,r.get("SubName","")),{})
        if r["FleetRoleV2"]=="CARRIER":
            r["CarrierIntegrityGate"]=ci.get("CarrierIntegrityGate","NOT_AUDITED")
            r["ResolvedLinkedCraftCount"]=ci.get("ResolvedCraftCount","")
            r["UnresolvedLinkedCraftCount"]=ci.get("UnresolvedCraftCount","")
            r["CarrierIntegrityEvidence"]=ci.get("EvidenceFile","")
        else:
            r["CarrierIntegrityGate"]="NOT_APPLICABLE"
            r["ResolvedLinkedCraftCount"]=""
            r["UnresolvedLinkedCraftCount"]=""
            r["CarrierIntegrityEvidence"]=""
        r["RoleScoreV2"]=round(role_score(r,r["FleetRoleV2"]),2)
        load=performance_load(r)
        r["PerformanceLoadProxy"]=round(load,2)
        r["PerformanceRisk"]=performance_risk(load)
        ev=runtime_by_exact.get((wid,r.get("SubName","")))
        r["StaticRuntimeGate"]=ev.get("RuntimeGate","NOT_RUNTIME_VALIDATED") if ev else "NOT_RUNTIME_VALIDATED"
        r["RuntimeEvidenceCommit"]=ev.get("EvidenceCommit","") if ev else ""
        r["RuntimeEvidenceFile"]=ev.get("EvidenceFile","") if ev else ""
        runtime_pass=str(r["StaticRuntimeGate"]).startswith("PASS_") and "SELECTED_ROUND" in str(r["StaticRuntimeGate"])
        runtime_bonus=80.0 if runtime_pass else 0.0
        r["RuntimeConfidenceBonus"]=runtime_bonus
        r["MainSelectionScore"]=round(r["RoleScoreV2"]-selection_penalty(load)+runtime_bonus,2)
        loc=r.get("LocalizationStatus","")
        if visible_english_ui(r):
            r["LocalizationGate"]="HOLD_VISIBLE_ENGLISH_REVIEW"
        elif loc in {"CHINESE_PRESENT","CHINESE_VISIBLE_OR_PACKAGE"}:
            r["LocalizationGate"]="PASS_CN_EVIDENCE"
        elif loc=="LOW_VISIBLE_TEXT":
            r["LocalizationGate"]="PASS_LOW_VISIBLE_TEXT"
        elif loc=="VISIBLE_ENGLISH_REVIEW":
            r["LocalizationGate"]="HOLD_VISIBLE_ENGLISH_REVIEW"
        else:
            r["LocalizationGate"]="REVIEW_VISIBLE_TEXT"
        r["VisibleEnglishUIGate"]="HOLD" if visible_english_ui(r) else "PASS"
        r["VesselFingerprint"]=vessel_fingerprint(r)
        r["VesselFamilyKey"]=vessel_family_key(r)
        no_vessel_core=(
            n(r,"HullCount") == 0
            and n(r,"EngineCount") == 0
            and n(r,"CrewMin") == 0
            and n(r,"CrewMax") == 0
        )
        micro_or_assembly=(
            n(r,"HullCount") <= 2
            and n(r,"EngineCount") == 0
            and n(r,"CrewMin") == 0
            and n(r,"CrewMax") == 0
            and n(r,"FabricatorCount")+n(r,"DeconstructorCount")+n(r,"MedicalFacilityCount") == 0
        )
        vessel_evidence = sum((
            n(r,"HullCount") >= 6,
            n(r,"EngineCount") >= 1,
            n(r,"CrewMax") >= 3,
            n(r,"ItemCount") >= 200,
            n(r,"StructureCount") >= 50,
            n(r,"AreaProxy") >= 1_000_000,
        ))
        r["FleetVesselEvidenceScore"]=int(vessel_evidence)
        incomplete_fleet_vessel = vessel_evidence < 4
        semantic_blob=" ".join((r.get("PackageName",""),r.get("SubName",""),r.get("SubClass","")))
        semantic_non_vessel=bool(
            NON_VESSEL_SEMANTIC.search(semantic_blob)
            and (n(r,"CrewMax") <= 2 or str(r.get("SubClass","")).lower() in {"","undefined"})
        )
        cross_route_mega=bool(CROSS_ROUTE_CONTENT.search(str(r.get("ContentTypes","") or ""))) and wid != "2852411866"
        if semantic_non_vessel:
            r["MainEligibilityGate"]="HOLD_NON_VESSEL_SEMANTIC"
        elif cross_route_mega:
            r["MainEligibilityGate"]="OPTIONAL_CROSS_ROUTE_MEGA_ROOT"
        elif n(r,"CrewMax") < 3:
            r["MainEligibilityGate"]="OPTIONAL_SMALL_CREW"
        else:
            r["MainEligibilityGate"]="PASS"
        if ov.get("ForceBucket"):
            r["FinalBucket"]=ov["ForceBucket"]
            r["FinalBucketReason"]="external_runtime_or_compatibility_override"
        elif no_vessel_core:
            r["FinalBucket"]="HOLD_NON_FLEET_NO_VESSEL_CORE"
            r["FinalBucketReason"]="no_hull_no_engine_no_recommended_crew_vessel_core"
        elif micro_or_assembly:
            r["FinalBucket"]="HOLD_NON_FLEET_MICRO_OR_ASSEMBLY"
            r["FinalBucketReason"]="tiny_or_assembly_like_sub_payload"
        elif semantic_non_vessel:
            r["FinalBucket"]="HOLD_NON_FLEET_SEMANTIC"
            r["FinalBucketReason"]="package_or_sub_name_indicates_saved_circuit_module_template_or_other_non_vessel_payload"
        elif incomplete_fleet_vessel:
            r["FinalBucket"]="HOLD_NON_FLEET_INCOMPLETE_VESSEL_EVIDENCE"
            r["FinalBucketReason"]="insufficient_complete_vessel_evidence_for_super_fleet"
        elif r.get("VersionCompat")=="OLDER_LINE":
            r["FinalBucket"]="HOLD_VERSION"
            r["FinalBucketReason"]="saved_gameversion_outside_current_1.15_line"
        elif r.get("FleetEnvironment")=="MILITARY_CONFLICT":
            r["FinalBucket"]="HOLD_MILITARY_CONFLICT"
            r["FinalBucketReason"]="EK_and_Enhanced_Armaments_route_conflict"
        elif r.get("FleetEnvironment")=="EK_REMASTERED":
            r["FinalBucket"]="HOLD_EK_RUNTIME" if current(r) else "HOLD_EK_VERSION"
            r["FinalBucketReason"]="isolated_EK_fleet_route_requires_separate_runtime_gate"
        elif default_ok(r) and r.get("LocalizationGate")=="HOLD_VISIBLE_ENGLISH_REVIEW":
            r["FinalBucket"]="HOLD_LOCALIZATION_REVIEW"
            r["FinalBucketReason"]="explicit_player_visible_English_requires_CN_patch_or_review"
        elif default_ok(r):
            r["FinalBucket"]="OPTIONAL"
            r["FinalBucketReason"]="current_static_candidate_pending_role_selection_or_runtime_gate"
        else:
            r["FinalBucket"]="HOLD_REVIEW"
            r["FinalBucketReason"]="unresolved_static_compatibility_or_version_evidence"

    groups=defaultdict(list)
    for r in rs:
        if (
            r["FinalBucket"]=="OPTIONAL"
            and r.get("FleetRoleV2") in {"BATTLESHIP","CARRIER","ATTACK","SUPPORT"}
            and r.get("LocalizationGate") in {"PASS_CN_EVIDENCE","PASS_LOW_VISIBLE_TEXT"}
            and r.get("MainEligibilityGate")=="PASS"
            and (r.get("FleetRoleV2")!="CARRIER" or r.get("CarrierIntegrityGate")=="PASS")
        ):
            groups[r["FleetRoleV2"]].append(r)

    main=[]
    chosen_global=set()
    chosen_fingerprints=set()
    chosen_families=set()

    # Once a full-V4 exact-roster accepted baseline exists, static rescoring must not
    # silently replace it. Preserve accepted incumbents and route all new challengers
    # through successor/replacement runtime validation first.
    if accepted_runtime_present:
        for r in rs:
            pair=(str(r.get("WorkshopId","")),str(r.get("SubName","")))
            if pair not in accepted_pairs:
                continue
            if r["FinalBucket"]!="OPTIONAL":
                # Do not override a new static HOLD. The validator/status should expose
                # an incumbent that became ineligible rather than hiding the regression.
                continue
            if r.get("FleetRoleV2") not in {"BATTLESHIP","CARRIER","ATTACK","SUPPORT"}:
                continue
            if r.get("LocalizationGate") not in {"PASS_CN_EVIDENCE","PASS_LOW_VISIBLE_TEXT"}:
                continue
            if r.get("MainEligibilityGate")!="PASS":
                continue
            if r.get("FleetRoleV2")=="CARRIER" and r.get("CarrierIntegrityGate")!="PASS":
                continue
            r["FinalBucket"]="MAIN"
            r["FinalBucketReason"]="accepted_full_v4_incumbent_pinned_against_static_rescore"
            main.append(r)
            chosen_global.add(r.get("WorkshopId",""))
            if r.get("VesselFingerprint"):chosen_fingerprints.add(r["VesselFingerprint"])
            if r.get("VesselFamilyKey"):chosen_families.add(r["VesselFamilyKey"])
    else:
        for rr in ("BATTLESHIP","CARRIER","ATTACK","SUPPORT"):
            arr=groups.get(rr,[])
            arr.sort(key=lambda x:n(x,"MainSelectionScore"),reverse=True)
            take=2
            chosen_workshops=set()
            for r in arr:
                wid=r.get("WorkshopId","")
                fp=r.get("VesselFingerprint","")
                family=r.get("VesselFamilyKey","")
                if wid in chosen_workshops or wid in chosen_global or (fp and fp in chosen_fingerprints) or (family and family in chosen_families):
                    continue
                r["FinalBucket"]="MAIN"
                r["FinalBucketReason"]="bootstrap_top_globally_distinct_workshop_for_role_by_performance_adjusted_selection_score"
                main.append(r)
                chosen_workshops.add(wid)
                chosen_global.add(wid)
                if fp: chosen_fingerprints.add(fp)
                if family: chosen_families.add(family)
                if len(chosen_workshops)>=take:
                    break
    for r in rs:
        if r.get("WorkshopId")=="2852411866" and "关外" in r.get("SubName",""):
            r["FinalBucket"]="MAIN_BASELINE"
            r["FinalBucketReason"]="authoritative_TSM_Guanwai_comparison_baseline"
            if r not in main:main.append(r)

    rs.sort(key=lambda x:(x["FinalBucket"].startswith("HOLD"),x["FleetRoleV2"],-n(x,"RoleScoreV2")))
    fields=list(rs[0].keys()) if rs else []
    def write(name,data):
        with (out/name).open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
    write("FLEET_STATIC_RANKING_V3.csv",rs)
    write("FLEET_DEFAULT_MAIN_V3.csv",sorted(main,key=lambda x:(x["FleetRoleV2"],-n(x,"RoleScoreV2"))))
    ek=sorted([r for r in rs if r.get("FleetEnvironment")=="EK_REMASTERED"],key=lambda x:-n(x,"RoleScoreV2"))
    write("FLEET_EK_ROUTE_V3.csv",ek)
    write("FLEET_OPTIONAL_V3.csv",[r for r in rs if r["FinalBucket"]=="OPTIONAL"])
    write("FLEET_HOLD_V3.csv",[r for r in rs if r["FinalBucket"].startswith("HOLD")])
    for rr in ("BATTLESHIP","CARRIER","ATTACK","SUPPORT"):
        write(f"FLEET_MAIN_{rr}_V3.csv",[r for r in main if r["FleetRoleV2"]==rr])

    md=["# Static fleet manifest V3","",
        "Scope: actual .sub entity evidence for Barotrauma 1.15.34.1. This is a static/cloud gate, not a claim of in-client runtime validation.",
        "","## Default EA + T.S.M fleet","",
        "| Bucket | Role | Workshop | Submarine | Raw role | MAIN | Perf | Crew | Armor | Mobility | Logic | Guns | Large | Craft | Fab/Decon/Med | Game | Chinese gate |",
        "|---|---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|---|"]
    for r in sorted(main,key=lambda x:(x["FleetRoleV2"],-n(x,"RoleScoreV2"))):
        crew=f"{r.get('CrewMin','')}-{r.get('CrewMax','')}"
        facilities=f"{r.get('FabricatorCount','')}/{r.get('DeconstructorCount','')}/{r.get('MedicalFacilityCount','')}"
        md.append(f"| {r['FinalBucket']} | {r['FleetRoleV2']} | {r['WorkshopId']} | {r['SubName'].replace('|','/')} | {r['RoleScoreV2']} | {r['MainSelectionScore']} | {r['PerformanceRisk']} | {crew} | {r.get('ArmorScore','')} | {r.get('MobilityIndex','')} | {r.get('LogicItemCount','')} | {r['TurretCount']} | {r['LargeTurretCount']} | {r.get('LinkedCraftCountV2','')} | {facilities} | {r['GameVersion']} | {r['LocalizationGate']} |")
    md+=["","## Role shortlists (default route MAIN + OPTIONAL)","",
         "These are static candidates ranked by performance-adjusted MAIN selection score; runtime acceptance remains a separate gate."]
    for rr in ("BATTLESHIP","CARRIER","ATTACK","SUPPORT"):
        shortlist=[
            r for r in rs
            if r.get("FleetRoleV2")==rr
            and r.get("FinalBucket") in {"MAIN","MAIN_BASELINE","OPTIONAL"}
            and r.get("FleetEnvironment") in {"GENERIC","NEUTRAL_EA"}
        ]
        shortlist.sort(key=lambda x:n(x,"MainSelectionScore"),reverse=True)
        md += ["",f"### {rr}","",
               "| Bucket | Workshop | Submarine | MAIN score | vs 关外 | Perf | Version | Language | Why role |",
               "|---|---:|---|---:|---:|---|---|---|---|"]
        for r in shortlist[:10]:
            md.append(
                f"| {r['FinalBucket']} | {r['WorkshopId']} | {r['SubName'].replace('|','/')} | "
                f"{r.get('MainSelectionScore','')} | {r.get('VsGuanwaiScore','')} | {r.get('PerformanceRisk','')} | "
                f"{r.get('VersionCompat','')} | {r.get('LocalizationGate','')} | {r.get('FleetRoleReason','')} |"
            )

    hold_counts=Counter(r.get("FinalBucket","") for r in rs if r.get("FinalBucket","").startswith("HOLD"))
    md += ["","## HOLD distribution","",
           "| HOLD bucket | Count |","|---|---:|"]
    for bucket,count in sorted(hold_counts.items(),key=lambda x:(-x[1],x[0])):
        md.append(f"| {bucket} | {count} |")

    md+=["","## EK isolated route","",
         "EK candidates are separate from the default Enhanced Armaments fleet. Old saved game-version metadata remains HOLD until a client/runtime acceptance pass.",
         "","| Bucket | Role | Workshop | Submarine | Score | Game | Dependencies |","|---|---|---:|---|---:|---|---|"]
    for r in ek[:15]:
        md.append(f"| {r['FinalBucket']} | {r['FleetRoleV2']} | {r['WorkshopId']} | {r['SubName'].replace('|','/')} | {r['RoleScoreV2']} | {r['GameVersion']} | {r.get('DependencyIds','')} |")
    md+=["","## Gates","",
         "- MAIN is restricted to BATTLESHIP / CARRIER / ATTACK / SUPPORT, requires crew capacity >=3, and is deduplicated by Workshop root, exact vessel fingerprint, and normalized vessel family. Saved circuits/modules/templates are held out even when serialized as Player submarines.",
         "- MAIN/OPTIONAL requires exact 1.15.34.1 or current 1.15.x-line static metadata and no detected EK/EA military-route conflict.",
         "- Explicit high-confidence English UI literals (for example Docking/Undocking, hatch controls, ammunition/fabricator labels) force HOLD_LOCALIZATION_REVIEW even when the same .sub also contains Chinese. Branding/internal identifiers alone do not trigger this gate.",
         "- HOLD_VERSION is a compatibility hold, not proof that a ship fails on 1.15.34.1.",
         "- External Workshop dependency and recent runtime-bug evidence can force a stricter HOLD than the embedded filelist alone. Steam PublishedFileDetails required-item evidence is merged when available; detected EK vs Enhanced Armaments disagreement becomes MILITARY_CONFLICT.",
         "- LinkedSubmarine is split into craft vs payload/structural child. Declared craft references are only capability claims until their files/dependencies resolve; a per-sub override can HOLD dangling carrier links without suppressing the rest of the Workshop root.",
         "- A deployable CARRIER MAIN slot additionally requires CarrierIntegrityGate=PASS from a current-root linked-craft resolution audit; unaudited or dangling craft claims cannot take a default carrier slot.",
         "- Automatic carrier role from linked children now requires at least three semantically craft-like references (shuttle/drone/fighter/bomber/艇/无人机 etc.); generic modular .sub children do not establish carrier identity.",
         "- When a full-V4 exact-roster accepted runtime exists, its eligible incumbents are pinned as MAIN; static rescoring alone cannot replace them. Challengers remain successors until an explicit replacement/full-profile runtime promotion.",
         "- Mega content roots that also inject missions/factions/characters/world systems remain OPTIONAL for fleet purposes instead of taking default MAIN slots; the fleet route should not drag in an unrelated overhaul just to obtain one embedded ship.",
         "- PerformanceLoadProxy is a static complexity proxy, not measured FPS. It only applies a moderate MAIN-selection penalty; strong ships are retained as OPTIONAL/HOLD rather than discarded.",
         "- PASS_GLOBAL_FLEET_SELECTED_ROUND means a separate global FLEET profile proved exact selection plus real Round started with no hard server error. It is reusable evidence, but it does not replace the final default-fleet dedicated/client gate.",
         "- A reusable exact selected-round PASS contributes only a small +80 MAIN-selection confidence bonus; it cannot rescue language, dependency, version, military-route, semantic-vessel, or known-runtime blockers.",
         "- Runtime gameplay, pathfinding and performance acceptance still require an actual Barotrauma client pass.",
         "","## Counts","",
         f"- parsed player candidates: **{len(rs)}**",
         f"- default MAIN (including baseline): **{len(main)}**",
         f"- OPTIONAL: **{sum(r['FinalBucket']=='OPTIONAL' for r in rs)}**",
         f"- HOLD: **{sum(r['FinalBucket'].startswith('HOLD') for r in rs)}**",
         f"- EK-route candidates: **{len(ek)}**",
         "",
         "Files emitted: full ranking, default MAIN, per-role MAIN, OPTIONAL, HOLD, and isolated EK-route CSVs."]
    (out/"FLEET_STATIC_MANIFEST_V3.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    status={"player_candidates":len(rs),"default_main":len(main),"optional":sum(r["FinalBucket"]=="OPTIONAL" for r in rs),
            "hold":sum(r["FinalBucket"].startswith("HOLD") for r in rs),"ek_candidates":len(ek),
            "roles":{k:sum(r["FleetRoleV2"]==k for r in rs) for k in sorted({r["FleetRoleV2"] for r in rs})}}
    (out/"FLEET_MANIFEST_STATUS_V3.json").write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(status,ensure_ascii=False))

if __name__=="__main__":main()
