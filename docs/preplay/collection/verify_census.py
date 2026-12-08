"""Verify the public aggregate, optionally against local owner-only originals. Prints no member data."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

def need(condition, code):
    if not condition:
        raise ValueError(code)

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def verify_release_declaration(state):
    """Archival census need not change when a later release is accepted."""
    need(type(state['whole_collection_released']) is bool, 'explicit current release decision')
    if not state['whole_collection_released']:
        return
    rel = state.get('current_release') or {}
    def h(x):
        return isinstance(x,str) and re.fullmatch(r'[0-9a-f]{64}',x) is not None
    need(all(h(rel.get(k)) for k in ('desired_member_set_sha256','owner_readback_member_set_sha256','active_order_sha256','validated_active_order_sha256')), 'missing release hashes')
    need(rel['desired_member_set_sha256'] == rel['owner_readback_member_set_sha256'] and rel['active_order_sha256'] == rel['validated_active_order_sha256'], 'Steam readback or ordering differs')
    need(type(rel.get('members')) is int and type(rel.get('active')) is int and 0 < rel['active'] <= rel['members'], 'invalid release scope')
    required = ('final_membership','dependency_closure','package_fingerprints','save_and_reopen','native_preset','remaining_limits')
    for k in required:
        need(isinstance(rel.get('evidence',{}).get(k), str) and bool(rel['evidence'][k].strip()),'release evidence required: '+k)
    need(rel.get('visibility') == 'Private','release must remain private')

def verify(summary, state, owner=None, ledger=None):
    n = summary['members']
    cats = summary['categories']
    need(n == sum(cats.values()) == summary['public_baseline'] + summary['owned_private'], 'census partition')
    need(sum(summary['scoped_route_claims_joined'].values()) == 246, 'source row total')
    need(summary['collection_visibility'] == 'Private', 'visibility')
    need(summary['confirmed_pruning_done'] is False, 'historical observation must stay immutable')
    verify_release_declaration(state)
    need(state['census_snapshot_members'] == n and state['private_visibility_required'], 'archived census identity')
    need(type(state['observed_members']) is int and state['observed_members'] >= 0, 'live member count')
    if state['whole_collection_released']:
        need(state['observed_members'] == state['current_release']['members'], 'published count vs owner readback')
    need(state['world_subscription_closure'] == cats['WORLD_ACTIVE_9'] + cats['SUBSCRIBE_ONLY_2'], 'world scope')
    for tag, entry in summary['exact_expanded_groups'].items():
        expected = state['candidates'][tag]
        need(entry['profile_sha256'] == expected['profile_sha256'], 'profile hash')
        need(expected['active_if_all_workshop'] == entry['workshop_active'] + entry['local_supports'], 'native slots')
        need(expected['subscriptions_including_soft'] == entry['workshop_active_plus_recursive_steam_subscriptions'] + entry['local_supports'], 'native closure')
    need((owner is None) == (ledger is None), 'both private inputs required')
    if owner is None:
        return
    need(sha256(owner.read_bytes()).hexdigest() == state['private_snapshot_sha256'], 'snapshot integrity')
    need(sha256(ledger.read_bytes()).hexdigest() == state['private_ledger_sha256'], 'ledger integrity')
    s, d = read(owner), read(ledger)
    need(s['ownerVerified'] is True and s['visibility'] == 'Private', 'owner/private')
    need(d['snapshot_sha256'] == state['private_snapshot_sha256'] and d['ordered_members_sha256'] == s['expectedOrderedMembersSha256'], 'ledger linkage')
    rows = s['orderedMembers']; details = d['members']
    ordered = [str(r['id']) for r in rows]; ids = set(ordered)
    need(len(ids) == len(rows) == n and len(details) == n and len(ids) == s['uniqueMembers'], 'unique membership')
    need(ordered == [str(r['workshop_id']) for r in details], 'ordered membership')
    need(Counter(r['disposition'] for r in details) == cats, 'per-member disposition')
    need(Counter(r['visibility'] for r in rows) == {'Public': summary['public_baseline'], 'Private': summary['owned_private']}, 'visibility breakdown')
    edges = [(str(r['id']),str(x)) for r in rows for x in r['workshopRequired']]
    need(len(edges) == len(set(edges)) == summary['workshop_dependency_link_count'], 'recursive requirement inputs')
    external = {x for _,x in edges} - ids
    need(len(external) == summary['distinct_external_dependency_targets'] and external == {str(r['id']) for r in s['externalReferences'] if r['available']}, 'external requirements')
    need(d['summary'] == summary, 'public aggregate vs private ledger')

def verify_selection(root, state):
    sel=state['selected_first_release']
    raw=(root/sel['server_evidence_path']).read_bytes()
    need(sha256(raw).hexdigest()==sel['server_evidence_sha256'], 'selected server record')
    ev=json.loads(raw)
    need(ev['runtime_source_git_sha']==sel['ref'] and ev['profile_sha256']==sel['source_profile_sha256'] and ev['qualifying_run']==sel['windows_run'], 'selected run/profile identity')
    need(ev['gameplay_mod_packages']==sel['intended_active'] and ev['future_verified_native_closure_target']==sel['intended_subscriptions'], 'selected slots/closure')
    need(len(ev['public_workshop_active'])+len(ev['required_local_support_names_in_profile_order'])==sel['intended_active'], 'native component count')
    need(sel['owner_native_downloadable_packages_checked']==sel['intended_active'] and sel['owner_native_client_cache_recognized']+sel['owner_native_client_cache_import_waiting']==sel['intended_active'], 'host downloads vs installed')
    trials=ev['both_ship_reloaded_same_archived_save_bytes']
    need({a['windows_job'] for a in trials}=={sel['windows_bastion_job'],sel['windows_d15_job']} and len(trials)==2,'two exact ship jobs')
    for a in trials:
        save=a['same_save_readback']
        need(save['size']>0 and re.fullmatch('[0-9a-f]{64}',save['sha256']), 'save identity')
        rounds=a['rounds']
        need([r['phase'] for r in rounds]==['fresh_windows_lifecycle','reload_windows_lifecycle'],'two independent phases')
        need(all(r['ship_name']==a['ship'] and r['native_ship_identity_verified'] and r['native_exit_code']==0 and r['hold_seconds']>=20 for r in rounds), 'actual vessel/lifecycle')
    control=ev['why_rebound_is_optional']
    need(all(v['same_observed_level_seed'] and v['other_package_payloads_identical'] and v['payloads_removed']==['3848036735'] and not v['shared_payloads_changed'] and not v['performance_comparison_claimed'] for v in control.values()),'single-change comparison scope')

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--owner-snapshot',type=Path); p.add_argument('--private-ledger',type=Path); a=p.parse_args()
    root = HERE.parents[2]
    verify(read(HERE/'census.json'), read(root/'STATUS.json')['whole_collection'], a.owner_snapshot, a.private_ledger)
    verify_selection(root,read(root/'STATUS.json')['whole_collection'])
    print('Collection census: PASS (scope only; not game or Steam release).')
