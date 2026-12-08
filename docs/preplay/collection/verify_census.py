"""Verify the public aggregate, optionally against local owner-only originals. Prints no member data."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

def need(condition, code):
    if not condition:
        raise ValueError(code)

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def verify(summary, state, owner=None, ledger=None):
    n = summary['members']
    cats = summary['categories']
    need(n == sum(cats.values()) == summary['public_baseline'] + summary['owned_private'], 'census partition')
    need(sum(summary['scoped_route_claims_joined'].values()) == 246, 'source row total')
    need(summary['collection_visibility'] == 'Private', 'visibility')
    need(summary['confirmed_pruning_done'] is False and not state['whole_collection_released'], 'historical census is not a release')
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
