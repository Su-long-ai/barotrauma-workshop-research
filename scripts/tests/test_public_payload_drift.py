import importlib.util,json,sys,tempfile,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'verify_b0_public_payload.py'
spec=importlib.util.spec_from_file_location('b0drift',P); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class Drift(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.id='1234567';self.d=self.root/self.id;self.d.mkdir()
    self.man=self.d/'filelist.xml';self.man.write_text('<contentpackage name="Synthetic" steamworkshopid="1234567" modversion="1.0"/>')
    self.x=self.d/'feature.txt';self.x.write_text('before'); self.record={'id':self.id,'files':2,'filelist_sha256':m.filehash(self.man),'tree_sha256':'0'*64}
    self.record['tree_sha256']=m.inspect(self.root,self.record)['actual_tree']
    self.lock={'active_public':[self.record],'subscribe_only_public_ids':[],'profile_sha256':'a'*64}
    self.ev={'public_workshop_active':[self.id],'public_workshop_subscription_only':[],'profile_sha256':'a'*64}
 def test_real_lock_is_15_plus_2(self):
    l=m.load(m.DATA/'B0-public-payload-lock.json');e=m.load(m.DATA/'B0-server-evidence.json');self.assertEqual(len(m.plan(l,e)),17)
    self.assertEqual([x['id'] for x in l['older_windows_receipt']['changed_public_trees']],['3822006749'])
 def test_matches_exact_tree(self):
    self.assertEqual(m.run(self.lock,self.ev,[self.root])['outcome'],'MATCH')
 def test_unchanged_version_and_manifest_not_an_oracle(self):
    self.x.write_text('after');r=m.run(self.lock,self.ev,[self.root]);self.assertEqual(r['active'][0]['result'],'DRIFT');self.assertTrue(r['active'][0]['manifest_matches'])
 def test_added_file_and_removed_file_are_drift(self):
    (self.d/'extra').write_text('a');self.assertEqual(m.inspect(self.root,self.record)['result'],'DRIFT')
    self.x.unlink();self.assertEqual(m.inspect(self.root,self.record)['result'],'DRIFT')
 def test_unavailable_does_not_pass(self):
    self.man.unlink();self.assertEqual(m.run(self.lock,self.ev,[self.root])['outcome'],'NOT_MATCHED')
 def test_mismatch_id_rejected(self):
    self.man.write_text('<contentpackage steamworkshopid="7654321"/>');self.assertEqual(m.inspect(self.root,self.record,soft=True)['result'],'IDENTITY_MISMATCH')
 def test_soft_is_never_tree_accepted(self):
    self.assertEqual(m.inspect(self.root,self.record,soft=True)['result'],'DOWNLOAD_ONLY_PRESENT')
 def test_private_or_unsafe_ids_never_enter_plan(self):
    for val in ['../other','000000','abc']:
     with self.subTest(val=val):
        rec={**self.record,'id':val};l={**self.lock,'active_public':[rec]};e={**self.ev,'public_workshop_active':[val]}
        with self.assertRaises(ValueError): m.plan(l,e)
 def test_soft_and_active_cannot_overlap(self):
    l={**self.lock,'subscribe_only_public_ids':[self.id]};e={**self.ev,'public_workshop_subscription_only':[self.id]}
    with self.assertRaises(ValueError):m.plan(l,e)
 def test_content_symlink_refused(self):
    try:(self.d/'outside').symlink_to(P)
    except OSError:self.skipTest('host lacks symlink permission')
    self.assertEqual(m.inspect(self.root,self.record)['result'],'UNAVAILABLE')
 def test_new_unpublished_version_does_not_inherit_old_pass(self):
    l=m.load(m.DATA/'B0-public-payload-lock.json');w=m.load(m.HERE/'STATUS.json')['whole_collection'];m.require_current(l,w)
    w['current_release']['version']='B1'
    with self.assertRaisesRegex(ValueError,'STALE_GATE'):m.require_current(l,w)
 def test_unreviewed_profile_update_does_not_inherit_old_pass(self):
    l=m.load(m.DATA/'B0-public-payload-lock.json');w=m.load(m.HERE/'STATUS.json')['whole_collection']
    w['selected_first_release']['source_profile_sha256']='a'*64
    with self.assertRaisesRegex(ValueError,'STALE_GATE'):m.require_current(l,w)
