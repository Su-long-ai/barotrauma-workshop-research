#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from xml.etree import ElementTree as ET
import validate_heavy_vessel_perf_receipt as sp1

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

def parse_replacement_token(token):
    token=str(token or "")
    if token.startswith("W:") and token[2:]:
        return ("Workshop",token[2:])
    if token.startswith("L:") and token[2:]:
        return ("Local",token[2:])
    raise Invalid("B0_REPLACEMENT_TOKEN_INVALID")

def replacement_map(specs):
    need(isinstance(specs,list),"B0_REPLACEMENT_SHAPE")
    out={}
    used=set()
    for spec in specs:
        need(isinstance(spec,dict),"B0_REPLACEMENT_SHAPE")
        remove=str(spec.get("remove") or "")
        raw_add=spec.get("add")
        add=None if raw_add is None or str(raw_add)=="" else str(raw_add)
        parse_replacement_token(remove)
        if add is not None:
            parse_replacement_token(add)
            need(remove!=add,"B0_REPLACEMENT_IDENTITY")
        need(remove not in out,"B0_REPLACEMENT_DUPLICATE_REMOVE")
        if add is not None:
            need(add not in used,"B0_REPLACEMENT_DUPLICATE_ADD")
            used.add(add)
        out[remove]=add
    return out

def target_replacement_map(target):
    merged={}
    used=set()
    for batch in target.get("batches") or []:
        for remove,add in replacement_map(batch.get("baseline_replacements") or []).items():
            if remove in merged:
                need(merged[remove]==add,"B0_REPLACEMENT_TARGET_CONFLICT")
                continue
            if add is not None:
                need(add not in used,"B0_REPLACEMENT_TARGET_DUPLICATE_ADD")
                used.add(add)
            merged[remove]=add
    return merged

def project_b0_order(b0_nodes, replacements):
    out=[]
    baseline_tokens=set()
    for t,k,_ in b0_nodes:
        tok=("W:" if t=="Workshop" else "L:")+k
        baseline_tokens.add(tok)
        mapped=replacements.get(tok,tok)
        if mapped is None:
            continue
        out.append(parse_replacement_token(mapped))
    for remove in replacements:
        need(remove in baseline_tokens,"B0_REPLACEMENT_REMOVE_NOT_BASELINE")
    return out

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
    target_game_version=target["game_version"]
    chk(final["id"]=="B1_FINAL" and final["artifacts"]["composition"]==p["candidate"]["composition"],"B1_TARGET_DRIFT")
    chk(final["stage"]==p["candidate"]["stage"],"B1_STAGE_DRIFT")
    chk(binding["stage"]==p["candidate"]["stage"],"B1_BINDING_STAGE_DRIFT")
    chk(len(b1_nodes)+1==p["candidate"]["nodes_including_vanilla"]==binding["enabled_nodes_including_vanilla"],"B1_NODE_COUNT_DRIFT")
    chk(len(workshops)==p["candidate"]["active_workshop_count"]==binding["workshop_nodes"],"B1_WORKSHOP_COUNT_DRIFT")
    chk(len(locals_)==p["candidate"]["active_local_support_count"]==binding["local_support_nodes"],"B1_SUPPORT_COUNT_DRIFT")
    chk(workshops==p["active_order"]["workshop_ids"],"B1_WORKSHOP_ORDER_DRIFT")
    chk(locals_==p["active_order"]["local_support_names"],"B1_SUPPORT_ORDER_DRIFT")
    chk(p["b0_rollback"].get("composition_hash_mode")=="sha256_lf_canonical","B0_HASH_MODE_DRIFT")
    chk(digest(b0)==p["b0_rollback"]["composition_sha256"],"B0_PROFILE_HASH_DRIFT")
    binding_replacements=replacement_map(binding.get("baseline_replacements") or [])
    target_replacements=target_replacement_map(target)
    chk(binding_replacements==target_replacements,"B0_REPLACEMENT_BINDING_DRIFT")
    projected_b0=project_b0_order(b0_nodes,binding_replacements)
    b1_order=[(t,k) for t,k,_ in b1_nodes]
    chk(subsequence(projected_b0,b1_order),"B0_RELATIVE_ORDER_DRIFT")
    b1_tokens={("W:" if t=="Workshop" else "L:")+k for t,k,_ in b1_nodes}
    chk(all(remove not in b1_tokens and (add is None or add in b1_tokens) for remove,add in binding_replacements.items()),"B0_REPLACEMENT_APPLICATION_DRIFT")
    chk(p["b0_rollback"]["relative_order_must_be_preserved"] is True and binding["invariants"]["preserves_b0_relative_order"] is True,"B0_ORDER_INVARIANT_MISSING")
    chk(p["b0_rollback"]["desired_member_set_sha256"]==owner["fullTargetSHA"],"B0_MEMBERSET_ROLLBACK_DRIFT")
    chk(p["b0_rollback"]["owner_collection_order_sha256"]==owner["finalSteamOrderSHA"],"B0_COLLECTION_ORDER_ROLLBACK_DRIFT")
    chk(p["b0_rollback"]["released_native_preset_sha256"]==owner["releasedNativePresetSHA256"],"B0_NATIVE_PRESET_ROLLBACK_DRIFT")
    chk(p["b0_rollback"]["source_profile_sha256"]==lock["profile_sha256"],"B0_SOURCE_PROFILE_ROLLBACK_DRIFT")
    chk(p["b0_rollback"]["active_order_sha256"]==status["whole_collection"]["current_release"]["active_order_sha256"],"B0_ACTIVE_ORDER_ROLLBACK_DRIFT")

    gates=p["release_gates"]

    dep_gate=gates["subscription_dependency_closure"]
    if dep_gate["status"]=="PASS_EXACT":
        dep=load_json(root/dep_gate["evidence"])
        dep_schema_ok=dep.get("schema")=="qyz.b1-release-dependency-closure.v1"
        chk(dep_schema_ok,"DEPENDENCY_RECEIPT_SCHEMA")
        if dep_schema_ok:
            chk(dep.get("candidate")=="B1_FINAL" and dep.get("composition_sha256")==actual,"DEPENDENCY_RECEIPT_BINDING_DRIFT")
            chk(dep.get("closure_status")=="PASS_EXACT" and dep.get("all_public_readbacks_ok") is True,"DEPENDENCY_RECEIPT_NOT_EXACT")
            chk(dep.get("active_public_workshop_count")==len(workshops),"DEPENDENCY_RECEIPT_WORKSHOP_COUNT_DRIFT")
            chk(dep.get("active_private_support_count")==len(locals_),"DEPENDENCY_RECEIPT_SUPPORT_COUNT_DRIFT")
            chk(dep.get("private_support_ids_exposed") is False,"DEPENDENCY_RECEIPT_PRIVATE_ID_EXPOSURE")
            sub_ids=dep.get("subscription_only_ids",[])
            chk(sub_ids==dep_gate.get("subscription_only_ids",[]),"DEPENDENCY_RECEIPT_SUBSCRIPTION_ONLY_DRIFT")
            chk(dep.get("subscription_only_count")==len(sub_ids) and not (set(sub_ids) & set(workshops)),"DEPENDENCY_RECEIPT_SUBSCRIPTION_ONLY_INVALID")
            expected_members=len(workshops)+len(locals_)+len(sub_ids)
            chk(dep.get("exact_collection_member_count_when_released")==expected_members==dep_gate.get("exact_collection_member_count"),"DEPENDENCY_RECEIPT_MEMBER_COUNT_DRIFT")

    live_required_gate=gates.get("live_steam_required_items")
    live_required_ready=False
    if live_required_gate is None:
        errors.append("LIVE_STEAM_REQUIRED_ITEMS_GATE_MISSING")
    else:
        receipt_path=live_required_gate.get("evidence")
        chk(bool(receipt_path),"LIVE_STEAM_REQUIRED_ITEMS_RECEIPT_MISSING")
        if receipt_path:
            live=load_json(root/receipt_path)
            schema_ok=live.get("schema")=="qyz.steam-required-items-cm-audit.v1"
            chk(schema_ok,"LIVE_STEAM_REQUIRED_ITEMS_RECEIPT_SCHEMA")
            if schema_ok:
                chk(live.get("transport")=="anonymous Steam CM PublishedFile.GetDetails#1 includechildren=true","LIVE_STEAM_REQUIRED_ITEMS_TRANSPORT")
                chk(live.get("profile")==p["candidate"]["composition"],"LIVE_STEAM_REQUIRED_ITEMS_PROFILE_DRIFT")
                sub_ids=dep_gate.get("subscription_only_ids",[]) or []
                expected_audit_roots=list(dict.fromkeys(workshops+sub_ids))
                live_active=live.get("active_workshop_ids",workshops if not sub_ids else [])
                live_sub=live.get("subscription_only_ids",[] if not sub_ids else None)
                chk(live_active==workshops,"LIVE_STEAM_REQUIRED_ITEMS_ACTIVE_ROOT_DRIFT")
                chk(live_sub==sub_ids,"LIVE_STEAM_REQUIRED_ITEMS_SUBSCRIPTION_ONLY_DRIFT")
                chk(live.get("explicit_workshop_ids")==expected_audit_roots,"LIVE_STEAM_REQUIRED_ITEMS_ROOT_DRIFT")
                chk(live.get("explicit_workshop_count")==len(expected_audit_roots),"LIVE_STEAM_REQUIRED_ITEMS_COUNT_DRIFT")
                chk(live.get("errors")==[],"LIVE_STEAM_REQUIRED_ITEMS_TRANSPORT_ERRORS")
                receipt_missing=live.get("missing_required_items") or []
                gate_missing=live_required_gate.get("missing_required_items") or []
                chk(receipt_missing==gate_missing,"LIVE_STEAM_REQUIRED_ITEMS_MISSING_DRIFT")
                chk(live.get("missing_required_count")==len(receipt_missing),"LIVE_STEAM_REQUIRED_ITEMS_MISSING_COUNT_DRIFT")
                live_required_ready=(live_required_gate.get("status")=="PASS_EXACT" and live.get("pass") is True and not receipt_missing)
                if live_required_gate.get("status")=="PASS_EXACT":
                    chk(live.get("pass") is True and not receipt_missing,"LIVE_STEAM_REQUIRED_ITEMS_NOT_CLOSED")

    runtime_gate=gates["exact_final_runtime"]
    if runtime_gate["status"]=="PASS_EXACT":
        runtime_paths=runtime_gate.get("evidence",[])
        chk(runtime_paths==final["artifacts"]["runtime_evidence"] and bool(runtime_paths),"RUNTIME_RECEIPT_LIST_DRIFT")
        runtime_docs=[load_json(root/x) for x in runtime_paths]
        runtime_by_schema={d.get("schema"):d for d in runtime_docs}
        rr=runtime_by_schema.get("qyz.product-b1-final-runtime.v1")
        rb=runtime_by_schema.get("qyz.product-runtime-binding.v1")
        ra=runtime_by_schema.get("qyz.actions-receipt.v1")
        chk(rr is not None and rb is not None and ra is not None,"RUNTIME_RECEIPT_SCHEMA")
        if rr is not None and rb is not None and ra is not None:
            chk(rr.get("composition_repo_sha256")==actual and rr.get("binding",{}).get("composition_repo_sha256")==actual,"RUNTIME_RECEIPT_HASH_DRIFT")
            chk(rr.get("game_version")==target_game_version,"RUNTIME_RECEIPT_GAME_VERSION")
            runtime_info=rr.get("runtime",{})
            chk(runtime_info.get("reference_observed_game_version")==target_game_version and runtime_info.get("candidate_observed_game_version")==target_game_version,"RUNTIME_OBSERVED_GAME_VERSION")
            chk(rb.get("composition_repo_sha256")==actual and rb.get("runtime_profile_sha256")==actual,"RUNTIME_BINDING_HASH_DRIFT")
            chk(rb.get("game_version")==target_game_version,"RUNTIME_BINDING_GAME_VERSION")
            chk(ra.get("game_version")==target_game_version,"RUNTIME_ACTIONS_GAME_VERSION")
            chk(rb.get("workshop_count")==len(workshops) and rb.get("local_count")==len(locals_) and rb.get("package_count")==len(workshops)+len(locals_),"RUNTIME_BINDING_COUNT_DRIFT")
            chk(ra.get("gate")=="B1_FINAL_RUNTIME_PASS" and ra.get("composition_sha256")==actual and ra.get("workflow_conclusion")=="success","RUNTIME_ACTIONS_RECEIPT_NOT_EXACT")
            chk(ra.get("enabled_packages_excluding_vanilla")==len(workshops)+len(locals_) and ra.get("workshop_packages")==len(workshops) and ra.get("local_support_packages")==len(locals_),"RUNTIME_ACTIONS_COUNT_DRIFT")
            chk(ra.get("assertions",{}).get("hard_errors")==0,"RUNTIME_ACTIONS_HARD_ERRORS")

    perf_gate=gates["exact_final_server_performance"]
    chk(perf_gate.get("required") is True,"SERVER_PERF_GATE_NOT_REQUIRED")
    chk(perf_gate.get("gate")=="SP1","SERVER_PERF_GATE_ID")
    perf_candidate=str(perf_gate.get("candidate") or "")
    candidate_workshop={"海夜曲护航型无人机母舰":"3330701878","DTV-N":"3851090051"}
    chk(perf_candidate in candidate_workshop,"SERVER_PERF_CANDIDATE_DRIFT")
    if perf_candidate in candidate_workshop:
        chk(candidate_workshop[perf_candidate] in workshops,"SERVER_PERF_CANDIDATE_NOT_IN_COMPOSITION")
    perf_reference=str(perf_gate.get("reference") or "")
    reference_matches=[k for t,k,n in b1_nodes if t=="Workshop" and n==perf_reference]
    chk(len(reference_matches)==1,"SERVER_PERF_REFERENCE_NOT_IN_COMPOSITION")
    if perf_gate.get("status")=="PASS_EXACT":
        perf_paths=perf_gate.get("evidence",[])
        chk(isinstance(perf_paths,list) and len(perf_paths)==1,"SERVER_PERF_RECEIPT_LIST")
        if isinstance(perf_paths,list) and len(perf_paths)==1:
            perf_doc=load_json(root/perf_paths[0])
            perf_result=sp1.validate_document(perf_doc,actual,perf_gate["candidate"],target_game_version)
            for code in perf_result["errors"]:
                errors.append("SERVER_PERF_"+code)

    support_gate=gates["owner_private_support_bindings"]
    if support_gate["status"]=="PASS_EXACT":
        support=load_json(root/support_gate["evidence"])
        support_schema_ok=support.get("schema")=="qyz.b1-owner-support-binding-public.v1"
        chk(support_schema_ok,"SUPPORT_RECEIPT_SCHEMA")
        if support_schema_ok:
            chk(support.get("candidate")=="B1_FINAL" and support.get("composition_sha256")==actual,"SUPPORT_RECEIPT_BINDING_DRIFT")
            chk(support.get("collection_id")==p["collection"]["id"] and support.get("collection_visibility")=="Private","SUPPORT_RECEIPT_COLLECTION_DRIFT")
            chk(support.get("private_ids_in_public_receipt") is False,"SUPPORT_RECEIPT_PRIVATE_ID_EXPOSURE")
            chk(support.get("active_support_count")==len(locals_)==support_gate.get("expected_active_supports"),"SUPPORT_RECEIPT_COUNT_DRIFT")
            chk(support.get("b0_inherited_support_count")+support.get("b1_addition_support_count")==len(locals_),"SUPPORT_RECEIPT_SPLIT_DRIFT")
            chk(support.get("b1_addition_owner_private_count")==support.get("b1_addition_support_count") and support.get("b1_addition_payload_exact_count")==support.get("b1_addition_support_count"),"SUPPORT_RECEIPT_PAYLOAD_NOT_EXACT")
            chk(support.get("download_preserved_subscription_state") is True and support.get("steam_collection_write_during_support_prep") is False,"SUPPORT_RECEIPT_PREP_MUTATED_STATE")
            membership=support.get("collection_membership_after_support_prep",{})
            chk(membership.get("status")=="UNCHANGED_B0" and membership.get("member_count")==23 and membership.get("expected_member_count")==23 and membership.get("exact_member_set_match") is True,"SUPPORT_RECEIPT_B0_DRIFT")
            chk(support.get("status")=="PASS_EXACT" and support.get("private_binding_ledger_sha256")==support_gate.get("private_binding_ledger_sha256"),"SUPPORT_RECEIPT_PRIVATE_LEDGER_DRIFT")

    public_lock=gates.get("public_workshop_byte_lock")
    public_lock_ready=(public_lock is None or public_lock.get("required") is not True or public_lock.get("status")=="PASS_EXACT")
    if public_lock is not None:
        chk(public_lock.get("required") is True,"PUBLIC_WORKSHOP_BYTE_LOCK_NOT_REQUIRED")

    gate_ready=(public_lock_ready and live_required_ready and gates["subscription_dependency_closure"]["status"]=="PASS_EXACT" and
                gates["owner_private_support_bindings"]["status"]=="PASS_EXACT" and
                gates["exact_final_runtime"]["status"]=="PASS_EXACT" and bool(gates["exact_final_runtime"]["evidence"]) and
                gates["exact_final_server_performance"]["status"]=="PASS_EXACT" and bool(gates["exact_final_server_performance"]["evidence"]) and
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
    if not public_lock_ready: blockers.append("PUBLIC_WORKSHOP_BYTE_LOCK")
    if not live_required_ready: blockers.append("LIVE_STEAM_REQUIRED_ITEMS")
    if gates["subscription_dependency_closure"]["status"]!="PASS_EXACT": blockers.append("SUBSCRIPTION_DEPENDENCY_CLOSURE")
    if gates["owner_private_support_bindings"]["status"]!="PASS_EXACT": blockers.append("OWNER_PRIVATE_SUPPORT_BINDINGS")
    if not final["artifacts"]["runtime_evidence"] or gates["exact_final_runtime"]["status"]!="PASS_EXACT": blockers.append("EXACT_FINAL_RUNTIME")
    if gates["exact_final_server_performance"]["status"]!="PASS_EXACT" or not gates["exact_final_server_performance"]["evidence"]: blockers.append("EXACT_FINAL_SERVER_PERFORMANCE")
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
