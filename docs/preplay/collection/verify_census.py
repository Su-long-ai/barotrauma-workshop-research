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
    need(state['observed_members'] == n and state['private_visibility_required'], 'index identity')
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

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--owner-snapshot',type=Path); p.add_argument('--private-ledger',type=Path); a=p.parse_args()
    root = HERE.parents[2]
    verify(read(HERE/'census.json'), read(root/'STATUS.json')['whole_collection'], a.owner_snapshot, a.private_ledger)
    print('Collection census: PASS (scope only; not game or Steam release).')
