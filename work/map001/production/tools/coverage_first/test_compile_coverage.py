import copy, json, pathlib, unittest, os
from compile_coverage import compile_plan, load_manifest, affected_gates
class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load_manifest(pathlib.Path(os.environ.get("MAP001_MANIFEST", str(pathlib.Path(__file__).parents[2]/"manifest"))))
    def test_exact_inventory_preserved(self):
        old=copy.deepcopy(self.rows)
        plan=compile_plan(self.rows,"12bea3a8")
        self.assertEqual(old,self.rows)
        members=[m for f in plan["families"] for m in f["members"]]
        self.assertEqual(len(members),1067)
        self.assertEqual(len({m["id"] for m in members}),1067)
        self.assertEqual(plan["canonical_state_counts"].get("INTEGRATED",0),sum(r["current_status"]=="INTEGRATED" for r in self.rows))
        self.assertEqual(plan["quality_approval_changes"],0)
        self.assertFalse(any(m["dispatch_verified"] for m in members))
        self.assertEqual(sum(plan["coverage_actions"].values()),1067)
    def test_bad_duplicate_rejected(self):
        r=copy.deepcopy(self.rows);r[-1]["id"]=r[0]["id"]
        with self.assertRaises(ValueError):compile_plan(r,"bad")
    def test_missing_slot_rejected(self):
        with self.assertRaises(ValueError):compile_plan(self.rows[:-1],"bad")
    def test_pin_invalidation(self):
        rec=[{"gate_id":"A-native","inputs":{"shared-material":"a","geometry-A":"1"}},
             {"gate_id":"B-native","inputs":{"shared-material":"a","geometry-B":"2"}},
             {"gate_id":"C-native","inputs":{"other-material":"b"}},
             {"gate_id":"unsafe-no-pins"}]
        self.assertEqual(affected_gates(rec,{"shared-material":"new"}),["A-native","B-native","unsafe-no-pins"])
        self.assertEqual(affected_gates(rec,{"shared-material":"a"}),["unsafe-no-pins"])
if __name__=="__main__":unittest.main()
