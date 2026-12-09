#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PLAN = ROOT / "release" / "b1-final" / "PUBLIC_RELEASE_PLAN.json"

class Invalid(Exception): pass
def need(v, code):
    if not v: raise Invalid(code)
def load_json(p): return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def digest(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()

def parse_profile(path):
    r=ET.parse(path).getroot()
    need(r.tag=="mods" and len(r)>=1 and r[0].tag=="Vanilla","INVALID_PROFILE")
    out=[]
    for n in r[1:]:
        need(n.tag in {"Workshop","Local"},"INVALID_PROFILE_NODE")
        if n.tag=="Workshop":
            out.append(("Workshop",n.attrib["id"],n.attrib["name"]))
        else:
            out.append(("Local",n.attrib["name"],n.attrib["name"]))
    return out

def subsequence(needles, haystack):
    it=iter(haystack)
    return all(any(x==y for y in it) for x in needles)

def validate(root: Path, plan_path: Path):
    p=load_json(plan_path)
    target=load_json(root/"docs/governance/PRODUCT_TARGET.json")
    binding=load_json(root/"projects/product_candidate/B1_FINAL_V1_BINDING.json")
    owner=load_json(root/"docs/preplay/collection/B0-final-owner.json")
    lock=load_json(root/"docs/preplay/collection/B0-public-payload-lock.json")
    status=load_json(root/"STATUS.json")
    b1=root/p["candidate"]["composition"]; b0=root/p["b0_rollback"]["composition"]
    b1_nodes=parse_profile(b1); b0_nodes=parse_profile(b0)
    workshops=[k for t,k,_ in b1_nodes if t=="Workshop"]
    locals_=[k for t,k,_ in b1_nodes if t=="Local"]
    errors=[]
    def chk(v,code):
        if not v: errors.append(code)
    chk(p.get("schema")=="qyz.b1-final-release-plan.v1","PLAN_SCHEMA")
    chk(p["collection"]["id"]=="3852311895","COLLECTION_ID_DRIFT")
    chk(p["collection"]["visibility"]=="Private","COLLECTION_VISIBILITY_DRIFT")
    chk(p["collection"]["existing_collection_only"] is True and p["collection"]["create_new_collection"] is False,"NEW_COLLECTION_FORBIDDEN")
    chk(owner["collectionId"]==p["collection"]["id"] and owner["visibility"]=="Private" and owner["ownerVerified"] is True,"B0_OWNER_IDENTITY_DRIFT")
    chk(status["steam_collection"]["id"]==p["collection"]["id"] and status["steam_collection"]["visibility"]=="Private","STATUS_COLLECTION_DRIFT")
    actual=digest(b1)
    chk(p["candidate"].get("composition_hash_mode")=="sha256_lf_canonical","B1_HASH_MODE_DRIFT")
    chk(actual==p["candidate"]["composition_sha256"]==binding["composition_sha256"],"B1_HASH_DRIFT")
    chk(binding["candidate"]=="B1_FINAL","B1_BINDING_CANDIDATE_DRIFT")
    final=target["final_candidate"]
    chk(final["id"]=="B1_FINAL" and final["artifacts"]["composition"]==p["candidate"]["composition"],"B1_TARGET_DRIFT")
    chk(final["stage"]==p["candidate"]["stage"]==binding["stage"],"B1_STAGE_DRIFT")
    chk(len(b1_nodes)+1==p["candidate"]["nodes_including_vanilla"]==binding["enabled_nodes_including_vanilla"],"B1_NODE_COUNT_DRIFT")
    chk(len(workshops)==p["candidate"]["active_workshop_count"]==binding["workshop_nodes"],"B1_WORKSHOP_COUNT_DRIFT")
    chk(len(locals_)==p["candidate"]["active_local_support_count"]==binding["local_support_nodes"],"B1_SUPPORT_COUNT_DRIFT")
    chk(workshops==p["active_order"]["workshop_ids"],"B1_WORKSHOP_ORDER_DRIFT")
    chk(locals_==p["active_order"]["local_support_names"],"B1_SUPPORT_ORDER_DRIFT")
    chk(p["b0_rollback"].get("composition_hash_mode")=="sha256_lf_canonical","B0_HASH_MODE_DRIFT")
    chk(digest(b0)==p["b0_rollback"]["composition_sha256"],"B0_PROFILE_HASH_DRIFT")
    chk(subsequence([(t,k) for t,k,_ in b0_nodes],[(t,k) for t,k,_ in b1_nodes]),"B0_RELATIVE_ORDER_DRIFT")
    chk(p["b0_rollback"]["relative_order_must_be_preserved"] is True and binding["invariants"]["preserves_b0_relative_order"] is True,"B0_ORDER_INVARIANT_MISSING")
    chk(p["b0_rollback"]["desired_member_set_sha256"]==owner["fullTargetSHA"],"B0_MEMBERSET_ROLLBACK_DRIFT")
    chk(p["b0_rollback"]["owner_collection_order_sha256"]==owner["finalSteamOrderSHA"],"B0_COLLECTION_ORDER_ROLLBACK_DRIFT")
    chk(p["b0_rollback"]["released_native_preset_sha256"]==owner["releasedNativePresetSHA256"],"B0_NATIVE_PRESET_ROLLBACK_DRIFT")
    chk(p["b0_rollback"]["source_profile_sha256"]==lock["profile_sha256"],"B0_SOURCE_PROFILE_ROLLBACK_DRIFT")
    chk(p["b0_rollback"]["active_order_sha256"]==status["whole_collection"]["current_release"]["active_order_sha256"],"B0_ACTIVE_ORDER_ROLLBACK_DRIFT")

    gates=p["release_gates"]
    gate_ready=(gates["subscription_dependency_closure"]["status"]=="PASS_EXACT" and
                gates["owner_private_support_bindings"]["status"]=="PASS_EXACT" and
                gates["exact_final_runtime"]["status"]=="PASS_EXACT" and bool(gates["exact_final_runtime"]["evidence"]) and
                gates["exact_final_windows_client"]["status"]=="PASS_EXACT" and bool(gates["exact_final_windows_client"]["evidence"]) and
                gates["exact_final_g8"]["status"]=="PASS_EXACT" and bool(gates["exact_final_g8"]["evidence"]) and
                gates["owner_double_readback"]["status"]=="PASS_TWICE")
    target_ready=(final["stage"]=="READY" and bool(final["artifacts"]["runtime_evidence"]) and
                  bool(final["artifacts"]["client_evidence"]) and bool(final["artifacts"]["g8_evidence"]))
    ready=gate_ready and target_ready and not errors
    claims_ready=bool(p["decision"]["ready"] or p["decision"]["steam_update_allowed"] or p["collection"]["steam_write_authorized"])
    if claims_ready and not ready: errors.append("PREMATURE_READY_CLAIM")
    if final["stage"]!="READY" and p["collection"]["steam_write_authorized"] is True: errors.append("STEAM_WRITE_BEFORE_READY")
    blockers=[]
    if gates["subscription_dependency_closure"]["status"]!="PASS_EXACT": blockers.append("SUBSCRIPTION_DEPENDENCY_CLOSURE")
    if gates["owner_private_support_bindings"]["status"]!="PASS_EXACT": blockers.append("OWNER_PRIVATE_SUPPORT_BINDINGS")
    if not final["artifacts"]["runtime_evidence"] or gates["exact_final_runtime"]["status"]!="PASS_EXACT": blockers.append("EXACT_FINAL_RUNTIME")
    if not final["artifacts"]["client_evidence"] or gates["exact_final_windows_client"]["status"]!="PASS_EXACT": blockers.append("EXACT_FINAL_WINDOWS_CLIENT")
    if not final["artifacts"]["g8_evidence"] or gates["exact_final_g8"]["status"]!="PASS_EXACT": blockers.append("EXACT_FINAL_G8")
    if gates["owner_double_readback"]["status"]!="PASS_TWICE": blockers.append("OWNER_DOUBLE_READBACK")
    return {"status":"FAIL" if errors else ("READY" if ready else "PASS_STRUCTURAL_NOT_READY"),
            "ready":ready,"candidate_stage":final["stage"],"composition_sha256":actual,
            "active_workshop":len(workshops),"active_local_support":len(locals_),
            "errors":errors,"blockers":blockers,"steam_writes_authorized":bool(p["collection"]["steam_write_authorized"])}

def main(argv=None):
    ap=argparse.ArgumentParser(); ap.add_argument("--plan",type=Path,default=DEFAULT_PLAN); a=ap.parse_args(argv)
    try: out=validate(ROOT,a.plan)
    except (Invalid,OSError,KeyError,ValueError,ET.ParseError,TypeError) as e:
        print(json.dumps({"status":"FAIL","ready":False,"errors":[str(e) or "MALFORMED_INPUT"]}))
        return 2
    print(json.dumps(out,ensure_ascii=False,sort_keys=True))
    return 2 if out["errors"] else 0
if __name__=="__main__": sys.exit(main())
