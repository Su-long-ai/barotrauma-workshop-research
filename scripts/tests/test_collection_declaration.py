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
