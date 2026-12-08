#!/usr/bin/env python3
"""Read archived receipts and the distributable (never run its installer or game)."""
import hashlib, json, sys, zipfile
from pathlib import Path, PurePosixPath
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
def digest(data): return hashlib.sha256(data).hexdigest()
def check(condition, label):
    if not condition: raise ValueError(label)
def canonical(obj): return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)+"\n").encode()
def verify(archive=None, root=ROOT):
    idx=json.loads((root/"STATUS.json").read_text())["first_playable"]
    ev=root/"docs/preplay/world-first/evidence/windows"
    manifest=(ev/"bundle-manifest.json").read_bytes(); approval=(ev/"approval.json").read_bytes()
    b=json.loads(manifest); approve=json.loads(approval); ph=idx['profile_sha256']; chk_sha=idx['source_commit']
    check(idx['classification']==b['classification']=='PREPLAY_CHECKED' and ph==b['profile_sha256']==approve['profile_sha256'] and chk_sha==b['source_commit']==approve['source_commit'],'frozen artifact identity')
    check(b['approval_sha256']==digest(approval) and approve['user_gameplay_unclaimed'] is True and idx['game_version']==b['game_version']==approve['game_version'] and b['steam_client_build_id']==approve['steam_client_build_id'],'approval scope/build')
    gates={'static_dependencies','windows_dedicated_server','true_round_start','installer_smoke','vessel_safety'}
    check(set(approve['gates'])==gates and all(r['status']=='PASS' and r['checked_out_sha']==chk_sha and r['profile_sha256']==ph for r in approve['gates'].values()),'gate identity/status')
    ws=b['workshop']['items']; active={w['id'] for w in ws if w['activation']=='ACTIVE'};packages=b['local_packages']
    check(len(active)==5 and len({w['id'] for w in ws})==7 and len(packages)==4 and len(b['profile_order'])==10,'active versus subscribe-only')
    for l in packages:
        check(digest(canonical(l['files']))==l['tree_sha256']==approve['local_tree_sha256'][l['directory']],'local checksums')
    data=root/"docs/preplay/world-first/evidence/linux"
    original=(data/"WORLD_LINUX_TWO_SEEDS.json").read_bytes()
    check(digest(original)==json.loads((data/"artifact.json").read_text())['json_sha256'],'Linux receipt digest')
    linux=json.loads(original);check(linux['profile_file_sha256']==ph and linux['status']=='PASS' and
        len({x['target_seed'] for x in linux['cases']})>=2 and all(x['status']=='PASS' and x['exact_sub_in_real_round'] and x['loader']['mod_lua_executed'] and x['loader']['mod_csharp_instance_created'] for x in linux['cases']),'Linux exact dedicated/loader/two seeds')
    keyed={row['folder']:row for row in linux['payloads']}
    for local in packages:
        linux_names=sorted(local['files'], key=lambda rel:PurePosixPath(rel).parts)
        rows=[[name,local['files'][name]] for name in linux_names]
        check(digest(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode())==keyed[local['directory']]['payload_sha256'], 'Linux versus archive local bytes')
    ev=root/"docs/preplay/world-first/evidence/windows"
    raw=(ev/"server.json").read_bytes(); srv=json.loads(raw)
    check(digest(raw)==approve['gates']['windows_dedicated_server']['evidence_sha256'] and srv['status']=='PASS' and srv['checked_out_sha']==chk_sha, 'actual Windows JSON')
    fresh=srv['fresh_windows_lifecycle']; rel=srv['reload_windows_lifecycle']
    check(fresh['round_after_campaign_creation'] and rel['round_after_reload'] and rel['listed_save_path_and_sha256_match'] and rel['loaded_campaign_status_observed'] and srv['reloaded_save_input']==fresh['fresh_campaign_save_receipts'][0] and not srv['package_payload_drift_before_reload'], 'fresh and exact reload')
    for case in (fresh,rel):
        check(case['status']=='PASS' and case['actual_round_submarine_confirmed'] and case['console_exit_confirmed'] and case['normal_exit_code']==0 and not case['material_errors'], 'Windows vessel/exit/errors')
    targ=(ev/"targeted-world-scenarios.json").read_bytes(); scene=json.loads(targ)
    check(digest(targ)==approve['specialized_lineage']['targeted_real_scenarios']['evidence_sha256'] and scene['medical_merchant']['pass'] and not scene['command_errors'] and not scene['active_file_drift'] and all(any(r[k] for r in scene['scenarios']) for k in ('TSM_mission_instantiated','new_wrecks_positive_localized','adv_positive_localized')),'in-game merchant/missions/generated world')
    for gate,filename in [('installer_smoke','installer-exact-summary.json'),('static_dependencies','required.json')]:
        check(digest((ev/filename).read_bytes())==approve['gates'][gate]['evidence_sha256'],gate+' raw receipt')
    # An actual graphical client is a separate gate, never promoted by server runs.
    check(idx['windows_graphical_client']=='NOT_RUN' and linux['client_and_gameplay']=='NOT_RUN','client boundary')
    corr=json.loads((ev/'WORLD_ADV_COUNT_CORRECTION.json').read_bytes());check(corr['checked_out_sha']==chk_sha and any(any(n>0 for n in row['adv_label_sweep_counts']) for row in corr['scenarios']), 'strict per-round beacon label hit, not cumulative')
    rule=approve['workshop_cache_policy'];vraw=(ev/'windows-luacs-variant-server.json').read_bytes(); v=json.loads(vraw)
    check(rule==b['workshop_cache_policy'] and rule['workshop_id']=='2559634234' and rule['runtime']['evidence_sha256']==digest(vraw) and rule['runtime']['evidence_checked_out_sha']==v['checked_out_sha'] and rule['runtime']['source_commit']==chk_sha and v['profile_file_sha256']==ph and v['status']=='PASS','tested Windows extracted cache variant')
    check(v['official_installed_luacs_variant']['original_settings_sha256']==v['official_installed_luacs_variant']['backup_sha256']==rule['settings_raw_sha256'] and v['official_installed_luacs_variant']['observed_installed_settings_sha256']==rule['settings_cache_sha256'],'exact changes to local LuaCs settings')
    check(all(v[k]['status']=='PASS' and not v[k]['material_errors'] and v[k]['normal_exit_code']==0 for k in ('fresh_windows_lifecycle','reload_windows_lifecycle')) and v['reload_windows_lifecycle']['listed_save_path_and_sha256_match'],'cache variant real campaign/reload')
    bridge=json.loads((ev/'WORLD_NO_BT_LINUX_TO_WINDOWS_PAYLOADS_2026-12-08.json').read_bytes())
    check(bridge['reference_sha256']==digest(original) and len(bridge['rows'])==5 and all(row['matches'] and row['linux_payload_sha256']==keyed[row['id']]['payload_sha256'] and row['tree_sha256']==approve['workshop'][row['id']]['tree_sha256'] for row in bridge['rows']),'Windows raw Steam versus Linux')
    host=json.loads((ev/'host-check-v2-summary.json').read_bytes());check(host['exit_code']==0 and host['zip_sha256']==idx['zip_sha256'] and host['bundle_sha256']==digest(manifest) and idx['private_host_preflight']['result']=='PRECHECK_PASS' and all(host[k] is True for k in ('live_config_unchanged','localmods_unchanged','modlists_unchanged','workshop_raw_unchanged','workshop_cache_unchanged','did_not_start_or_stop_game')), 'actual host final exact no-write check')
    status=json.loads((root/'STATUS.json').read_bytes()); steam=status['steam_collection']; native=idx['steam_native_delivery']
    r=json.loads((root/native['owner_receipt']).read_bytes());w=r['result'];again=r['independent']
    check(r['no_private_item_ids'] and r['collection_id']==steam['id'] and r['source_game_xml_sha256']==ph and again['checkedByIndependentDryRun'] and w['ownerVerified'] and again['ownerVerified'] and w['visibility']==again['visibility']==steam['visibility']=='Private','one private collection')
    check(w['unchangedOld']==w['before']==166 and w['after']==w['before']+w['added']==again['actualMembers']==status['whole_collection']['census_snapshot_members'] and w['duplicate']==again['duplicates']==again['missing']==0 and len(w['packages'])==4 and all(row['ownerPrivate'] and row['verifiedOnCollection'] for row in w['packages']),'actual owner membership')
    check(sum(bool(row['reused']) for row in w['packages'])==2 and native['game_enabled_workshop']==len(active)+4==9 and native['needed_collection_members']==again['verifiedFirstRunMembers']==11 and not any(r['boundaries'].values()),'scope or private asset mutation')
    # Existing raw published support files may use CRLF; this only transfers when
    # every effective relative path, raw download hash and LF canonical hash agree.
    locals_by_name={row['name']:row for row in packages}
    for pkg in w['packages']:
        original=locals_by_name[pkg['name']]['files'];files=pkg['installedFiles'];enc=r['encoding'][pkg['name']]
        check(files.keys()==pkg['expectedFiles'].keys()==enc.keys(),'unexpected Workshop support files')
        for n,h in files.items():
            row=enc[n];check(pkg['expectedFiles'][n]==original[n] and row['sha256']==h and row['canonicalsha256']==original[n] and not row['BOM'] and row['CR_only']==0,'different effective Workshop data')
    if archive is not None:
        check(archive.is_file() and archive.stat().st_size<8_000_000 and digest(archive.read_bytes())==idx['zip_sha256'],'private ZIP SHA256')
        with zipfile.ZipFile(archive) as z:
            names=z.namelist();check(len(set(names))==len(names) and z.testzip() is None,'ZIP integrity')
            check(z.read('BUNDLE.json')==manifest and z.read('evidence/preplay_approval.json')==approval and 'Install-QYZ.cmd' in names,'exact manifest/approval')
            raw=z.read('profile/'+b['profile_name']);e=ET.fromstring(raw)
            check(digest(raw)==ph and len(e)==10 and active=={x.get('id') for x in e if x.tag=='Workshop'},'original profile contents')
            expected={'local_packages/'+l['directory']+'/'+n:h for l in packages for n,h in l['files'].items()}
            check(set(expected)=={n for n in names if n.startswith('local_packages/')} and all(digest(z.read(n))==h for n,h in expected.items()),'local payload bytes')
    print('PASS: Windows campaign save/reload and target contents, two Linux seeds, 5 active + 2 subscribe only, 4 local supports. '+('Private ZIP bytes verified.' if archive is not None else 'Public receipts only; no private ZIP was supplied.'))
if __name__ == '__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('private_zip',nargs='?',type=Path)
    try: verify(p.parse_args().private_zip)
    except (OSError,ValueError,KeyError,zipfile.BadZipFile) as exc: sys.exit("FAIL: "+str(exc))
