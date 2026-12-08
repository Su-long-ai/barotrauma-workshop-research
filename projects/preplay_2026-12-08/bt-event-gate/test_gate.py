from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
import unittest

from run import cursor_queries,load_plan,parse_trace
from static import events,scan,wire_target


class GateTests(unittest.TestCase):
    def test_frozen_B0_relative_order(self):
        before,old,p0=load_plan("baseline")
        after,new,p1=load_plan("stock")
        self.assertEqual(len(old),15)
        self.assertEqual(len(new),16)
        self.assertEqual([x for x in after if x[1].get("id")!="2518816103"],before)
        self.assertEqual(p0["profile_file_sha256"],p1["profile_file_sha256"])
        self.assertNotEqual(p0["test_active_order_sha256"],p1["test_active_order_sha256"])

    def test_linux_cursor_requests_survive_chunk_boundaries(self):
        self.assertEqual(cursor_queries("", "a\x1b[6"), (0, "\x1b[6"))
        self.assertEqual(cursor_queries("\x1b[6", "n\x1b[6n\x1b["), (2, "\x1b["))
        self.assertEqual(cursor_queries("\x1b[", "1m"), (0, ""))

    def test_force_receipt_does_not_use_same_id_with_wrong_production_node(self):
        data=(
            "QYZBT|EVENT|1|background|swarm-1-1|seaurchinqueen|Barotraumatic|2518816103/Events/randommissionevents.xml|swarm-1|0|1|1,2,3\n"
            "QYZBT|EVENT|2|forced|swarm-1-1|charybdisdol|Barotraumatic|2518816103/Events/randommissionevents.xml|-|1|1|5,10,1,1,1\n"
            "QYZBT|FORCE_RESULT|swarm-1-1|ACTIVATED|1\n"
        )
        proof=parse_trace(data)
        self.assertEqual(proof["force_results"],[{"event_id":"swarm-1-1","status":"ACTIVATED","count":1}])
        self.assertEqual([(e["xml_index"],e["species_requested"]) for e in proof["event_instances"] if e["phase"]=="forced"],
                         [("5,10,1,1,1","charybdisdol")])

    def test_event_ids_use_sibling_positions_and_explicit_named_prefabs(self):
        doc=ET.fromstring("""
        <randomEvents><Override><EventSet identifier="root"><Other identifier="already-existing"/>
        <EventSet><commonness commonness="2"/><MonsterEvent characterfile="Watcherold" amount="2"/>
        <MonsterEvent identifier="other" characterfile="Charybdisdol"/></EventSet>
        </EventSet></Override></randomEvents>""")
        rows=events(doc,"test","LocalMods/2518816103/Events/randommissionevents.xml","sha")
        self.assertEqual(wire_target(rows,"watcherold")["native_identifier"],"root-1-1")
        self.assertEqual(wire_target(rows,"charybdisdol")["native_identifier"],"other")
        self.assertEqual(rows[0]["xml_index"],[0,0,1,1])
        self.assertEqual(rows[0]["spec"]["amount"],"2")

    def test_file_basename_does_not_prove_internal_registry_name(self):
        with TemporaryDirectory() as d:
            q=Path(d)
            (q/"manifest.xml").write_text('<contentpackage name="mock"><Character file="%ModDir%/WatcherOld.xml"/></contentpackage>')
            (q/"WatcherOld.xml").write_text('<Character speciesname="Watcher"/>')
            row=scan(q,q/"manifest.xml","mock")
            self.assertEqual(row["declared_character_files"],1)
            self.assertEqual(row["registered_target_files"][0]["root_declared_names"],["watcher"])
            self.assertEqual(row["registered_target_files"][0]["filename_match"],"watcherold")

    def test_trace_does_not_conflate_created_and_active(self):
        text=("\nQYZBT|EVENT|4|forced|ready-1|watcherold|Barotraumatic|2518816103/Events/randommissionevents.xml|-|1|1\n"
              "QYZBT|CREATED|4|forced|ready-1|233|watcherold|0\nQYZBT|INITCOUNT|4|1\n"
              "QYZBT|ACTIVE|4|natural|ready-1|233|watcherold|live\n")
        x=parse_trace(text)["event_instances"][0]
        self.assertEqual(x["native_init_count"],1)
        self.assertEqual(len(x["created"]),1)
        self.assertEqual(len(x["active"]),0)

if __name__=="__main__":unittest.main()
