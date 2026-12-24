import copy
import json
import gzip
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.api import app
from backend.intelligence import synthetic_universe, scan_at, intelligence_demo, BARS, STAGES

class MarketIntelligenceTests(unittest.TestCase):
    def setUp(self): self.u=synthetic_universe()
    def test_fixture_deterministic(self):
        self.assertEqual(self.u,synthetic_universe())
        self.assertEqual(len(self.u),24)
        self.assertTrue(all(len(s["bars"])==75 for s in self.u))
    def test_prefix_only_future_invariance(self):
        first=scan_at(self.u,10)
        mutated=copy.deepcopy(self.u)
        for s in mutated:
            s["bars"]=s["bars"][:11]
        self.assertEqual(first,scan_at(mutated,10))
    def test_future_mutation_invariance(self):
        expected=scan_at(self.u,5)
        for s in self.u: s["bars"][6]["close"]=999999
        self.assertEqual(expected,scan_at(self.u,5))
    def test_invalid_prefix(self):
        self.u[0]["bars"][0]["bid"]=999999
        with self.assertRaises(ValueError): scan_at(self.u,0)
    def test_unaligned_time_rejected(self):
        self.u[0]["bars"][0]["time"]="2026-01-05T09:21:00+05:30"
        with self.assertRaises(ValueError): scan_at(self.u,0)
    def test_counts_and_rank(self):
        for i in (0,5,30,BARS-1):
            frame=scan_at(self.u,i); b=frame["breadth"]
            self.assertEqual(b["up"]+b["down"]+b["flat"],b["total"])
            self.assertEqual(sum(s["count"] for s in frame["sectors"]),24)
            self.assertEqual(sum(s["up"] for s in frame["sectors"]),b["up"])
            self.assertEqual([c["score"] for c in frame["candidates"]],sorted([c["score"] for c in frame["candidates"]],reverse=True))
    def test_stage_evidence_risk_never_orders(self):
        for c in scan_at(self.u,13)["candidates"]:
            self.assertEqual([e["stage"] for e in c["events"]],list(STAGES))
            self.assertEqual(c["events"][-1]["state"],"ABSTAIN")
            self.assertEqual(c["events"][-2]["state"],"DETERMINISTIC")
            self.assertTrue(all(e["time"]==self.u[0]["bars"][13]["time"] for e in c["events"]))
    def test_insufficient_history(self):
        self.assertTrue(all(c["status"]=="Await history" for c in scan_at(self.u,0)["candidates"]))
    def test_api_and_export_parity(self):
        api=TestClient(app).get("/intelligence/demo")
        self.assertEqual(api.status_code,200)
        data=api.json(); self.assertFalse(data["live_feed"]); self.assertFalse(data["llm_active"]); self.assertFalse(data["broker_orders"])
        self.assertEqual(data,intelligence_demo())
        static=json.loads(gzip.decompress((Path(__file__).parents[1]/"ui/public/intelligence.json.gz").read_bytes()))
        self.assertEqual(data,static)

if __name__ == "__main__": unittest.main()
