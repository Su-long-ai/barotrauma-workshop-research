import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import ea_merchant_compat as ea

MF=b'''<contentpackage steamworkshopid="2764968387" gameversion="1.15.34.1" modversion="1.46">
<NPCSets file="%ModDir%/NPCs/outpostnpcs.xml" />
<Item file="%ModDir%/Weapons/Enhanced_Armaments.xml" />
</contentpackage>'''
NPC=b'''<npcsets><Override><npcset identifier="outpostnpcs1">
<npc identifier="merchantmedical"><ItemSet commonness="1"><Item identifier="idcard" /></ItemSet>
<ItemSet commonness="0.3"><Item identifier="other" /></ItemSet>
<ItemSet commonness="0.3"><Item identifier="scp_python"><Item identifier="scp_357mag" amount="6" /></Item></ItemSet>
</npc></npcset></Override></npcsets>'''
ARMS=b'''<Items><Item identifier="scp_python"><ProjectileWeapon><RequiredItems items="357ammo,revolverround"
type="Contained" /></ProjectileWeapon><ItemContainer><Containable items="357ammo,revolverround" />
</ItemContainer></Item><Item identifier="scp_357round" tags="smallitem,357ammo"><PreferredContainer
primary="scp_python" minamount="6" maxamount="6" /></Item></Items>'''


class MerchantEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
        self.source=self.base/"source"
        self.copy=self.base/"depot"/"LocalMods"/ea.EA
        for p in (self.source,self.copy):
            (p/"NPCs").mkdir(parents=True); (p/"Weapons").mkdir()
            (p/"filelist.xml").write_bytes(MF)
            (p/"NPCs/OutpostNpcs.xml").write_bytes(NPC)
            (p/ea.ARMS).write_bytes(ARMS)
        self.lock={"filelist.xml":ea.digest(MF),ea.NPC:ea.digest(NPC),ea.ARMS:ea.digest(ARMS)}

    def test_only_one_identifier_changes_and_source_is_read_only(self):
        rel, out, result=ea.prepare_overlay(self.source,locks=self.lock)
        self.assertEqual(rel.as_posix(),"NPCs/OutpostNpcs.xml")
        self.assertEqual(out,NPC.replace(ea.ENTRY_OLD,ea.ENTRY_NEW,1))
        self.assertEqual(result["amount"],6)
        self.assertEqual(result["patched_npc_xml_sha256"],ea.digest(out))
        self.assertNotEqual(result["status"],"RUNTIME_PASS")
        self.assertEqual((self.source/rel).read_bytes(),NPC)

    def test_version_hash_change_refuses(self):
        (self.source/"filelist.xml").write_bytes(MF+b"\n")
        with self.assertRaisesRegex(ValueError,"content drift"):
            ea.prepare_overlay(self.source,locks=self.lock)

    def test_loaded_past_unguarded_dlc_required(self):
        broken=MF.replace(b'<Item file="%ModDir%/Weapons/Enhanced_Armaments.xml" />',
                          b'<steamapp><Item file="%ModDir%/Weapons/Enhanced_Armaments.xml" /></steamapp>')
        (self.source/"filelist.xml").write_bytes(broken)
        with self.assertRaisesRegex(ValueError,"unconditional"):
            ea.prepare_overlay(self.source,locks=dict(self.lock,**{"filelist.xml":ea.digest(broken)}))

    def test_cart_must_be_existing_and_fit_exact_container(self):
        b=ARMS.replace(b'357ammo,revolverround',b'9mmammo')
        (self.source/ea.ARMS).write_bytes(b)
        with self.assertRaisesRegex(ValueError,"fits firearm"):
            ea.prepare_overlay(self.source,locks=self.lock|{ea.ARMS:ea.digest(b)})

    def test_unscoped_second_stale_reference_refuses(self):
        b=NPC.replace(b"</npcset>",b'<npc identifier="other"><Item identifier="scp_357mag" /></npc></npcset>')
        (self.source/"NPCs/OutpostNpcs.xml").write_bytes(b)
        with self.assertRaisesRegex(ValueError,"another stale"):
            ea.prepare_overlay(self.source,locks=self.lock|{ea.NPC:ea.digest(b)})

    def test_ammo_preference_and_original_quantity_are_not_reinvented(self):
        b=ARMS.replace(b'maxamount="6"',b'maxamount="5"')
        (self.source/ea.ARMS).write_bytes(b)
        with self.assertRaisesRegex(ValueError,"six-unit preference"):
            ea.prepare_overlay(self.source,locks=self.lock|{ea.ARMS:ea.digest(b)})

    def test_runner_gate_requires_disposable_boundary(self):
        with patch.dict("os.environ",{"GITHUB_ACTIONS":"true","RUNNER_TEMP":str(self.source)},clear=True):
            with self.assertRaisesRegex(ValueError,"RUNNER_TEMP"):
                ea.patch_runner_copy(self.base/"depot")

    def test_runner_rejects_changes_outside_disposable_copy(self):
        env={"GITHUB_ACTIONS":"true","RUNNER_TEMP":str(self.base)}
        patch_prepare=ea.prepare_overlay
        with patch.dict("os.environ",env,clear=True),patch.object(ea,"LOCK",self.lock), \
             patch.object(ea,"prepare_overlay",side_effect=lambda p:patch_prepare(p,locks=self.lock)):
            result=ea.patch_runner_copy(self.base/"depot")
        patched=self.copy/"NPCs/OutpostNpcs.xml"
        self.assertEqual(patched.read_bytes(),NPC.replace(ea.ENTRY_OLD,ea.ENTRY_NEW,1))
        self.assertEqual((self.copy/ea.ARMS).read_bytes(),ARMS)
        self.assertEqual(ea.digest(patched.read_bytes()),result["patched_npc_xml_sha256"])
        self.assertEqual((self.source/"NPCs/OutpostNpcs.xml").read_bytes(),NPC)
        self.assertEqual((self.copy/"filelist.xml").read_bytes(),MF)


if __name__=="__main__":
    unittest.main()
