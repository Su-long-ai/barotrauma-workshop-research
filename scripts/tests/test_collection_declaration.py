from pathlib import Path
import importlib.util
import unittest

PATH = Path(__file__).resolve().parents[2] / 'docs/preplay/collection/verify_census.py'
spec = importlib.util.spec_from_file_location('collection_census', PATH)
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)

class TestDeclaration(unittest.TestCase):
    def good(self):
        return {'whole_collection_released':True,'current_release':{
            'desired_member_set_sha256':'f'*64,'owner_readback_member_set_sha256':'f'*64,
            'active_order_sha256':'e'*64,'validated_active_order_sha256':'e'*64,
            'visibility':'Private','members':24,'active':22,
            'evidence':{k:'fixture/'+k for k in ('final_membership','dependency_closure','package_fingerprints','save_and_reopen','native_preset','remaining_limits')}}}
    def test_pending_not_a_release(self):
        c.verify_release_declaration({'whole_collection_released':False})
    def test_valid_decl_does_not_forbid_future_release(self):
        c.verify_release_declaration(self.good())
    def test_wrong_order_or_result_refused(self):
        for k,v in [('validated_active_order_sha256','a'*64),('owner_readback_member_set_sha256','0'*64),('members',1),('visibility','Public'),('evidence',{})]:
            s = self.good(); s['current_release'][k]=v
            with self.subTest(k=k), self.assertRaises(ValueError): c.verify_release_declaration(s)
    def test_unsupported_early_promotion(self):
        with self.assertRaises(ValueError): c.verify_release_declaration({'whole_collection_released': True})

class TestPublishedRoles(unittest.TestCase):
    def setUp(self):
        self.roles=c.read(PATH.parent/'B0-route-membership.json')
        self.selection=c.read(PATH.parent/'B0-server-evidence.json')
        self.route_names=c.read(PATH.parents[3]/'STATUS.json')['route_entries']
    def check(self):
        c.verify_published_roles(self.roles,self.selection,self.route_names)
    def test_real_map(self):
        self.check()
    def test_unreleased_candidate_disallowed(self):
        self.roles['route_public_active']['military'].append('missing-test-item')
        with self.assertRaisesRegex(ValueError,'unpublished'): self.check()
    def test_duplicate_primary_role_disallowed(self):
        self.roles['route_public_active']['military'].append(self.selection['public_workshop_active'][0])
        with self.assertRaisesRegex(ValueError,'duplicate'): self.check()
    def test_dependency_activation_disallowed(self):
        self.roles['route_public_active']['military'].append(self.roles['subscribe_only_public_ids'][0])
        with self.assertRaises(ValueError): self.check()
    def test_prior_release_or_support_order_disallowed(self):
        self.roles['support_names'].reverse()
        with self.assertRaisesRegex(ValueError,'supports'): self.check()
    def test_unpublished_cross_route_claim_disallowed(self):
        self.roles['secondary_roles']['hostile_ecology']['missing-test-item']='claimed'
        with self.assertRaisesRegex(ValueError,'secondary'): self.check()
