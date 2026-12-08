import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET
from b1_gate import BASE_PROFILE, BASE_PROFILE_SHA, BASE_REF, REPO, SUPPORTS, blob, freeze, safe_parts

class B1Planning(unittest.TestCase):
    def plan(self):
        rows=[{"workshop_id":w,"after_active_workshop_id":"3850067179","name":n,
          "filelist_sha256":"1"*64,"required_items":[],"filelist_must_enable_public_ids":[],
          "original_workshop_dependency_evidence":"synthetic","chinese_evidence":"synthetic"} for w,n in
          (("3330701878","海夜曲护航型无人机母舰"),("3701257910","Simple Scannable Plants"))]
        return {"schema":"qyz.preplay.b1.freeze.v1","status":"FROZEN_FOR_ISOLATED_SMOKE_NOT_RELEASED",
            "baseline_profile_sha256":BASE_PROFILE_SHA,"game_version":"1.15.34.1",
            "campaign_vessel":"海夜曲级洋誓歌号","same_coordinate_support_revisions":list(SUPPORTS),
            "additions":rows,"extra_subscribe_only":[]}
    def base(self): return blob(REPO,BASE_REF,BASE_PROFILE)
    def test_candidate_diff(self):
        xml,locks,diff=freeze(self.plan(),self.base())
        ids=[e.get("id") for e in ET.fromstring(xml) if e.tag=="Workshop"]
        i=ids.index("3850067179")
        self.assertEqual(ids[i:i+4],["3850067179","3330701878","3701257910","3116931023"])
        self.assertNotIn("2772926011",ids)
        self.assertEqual(diff["public_removals"],[])
        self.assertEqual(diff["active_mods_excluding_vanilla"],23)
        self.assertEqual(diff["proposed_subscribe_member_count_if_owner_verified"],25)
        self.assertEqual(len(locks),17)
    def test_hard_dependency_never_becomes_subscription_only(self):
        plan=self.plan()
        plan["additions"][0]["filelist_must_enable_public_ids"]=["2772926011"]
        with self.assertRaisesRegex(ValueError,"dependency"): freeze(plan,self.base())
    def test_missing_or_unneeded_soft_never_added(self):
        plan=self.plan()
        plan["additions"][0]["required_items"]=["2795927223"]
        with self.assertRaisesRegex(ValueError,"dependency"): freeze(plan,self.base())
        plan=self.plan()
        plan["extra_subscribe_only"]=["2795927223"]
        plan["extra_subscribe_only_evidence"]={"2795927223":{"source":"mock","required_items":[]}}
        with self.assertRaisesRegex(ValueError,"unnecessary"): freeze(plan,self.base())
    def test_asset_rejects_path_escape(self):
        self.assertEqual(safe_parts("Textures/Stable.xml"),("Textures","Stable.xml"))
        for bad in ("../setup","C:/drive","/private","text\\other"):
            with self.assertRaises(ValueError): safe_parts(bad)

if __name__=="__main__":unittest.main()
