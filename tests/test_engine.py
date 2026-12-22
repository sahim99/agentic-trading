import unittest, tempfile, os, json, re
from decimal import Decimal as D
from backend.engine import replay,parse_csv,Config
from backend.demo import make_case
from fastapi.testclient import TestClient
from backend.api import app
class EngineTests(unittest.TestCase):
    def test_determinism(self):
        r=replay(make_case("trend")); self.assertEqual(r,replay(make_case("trend")));self.assertTrue(r["trades"]>0)
    def test_no_lookahead(self):
        r=replay(make_case("trend"))
        for x in r["fills"]: self.assertEqual(x["index"],x["signal_index"]+1)
        self.assertEqual(r["curve"][-1]["open_qty"],0)
    def test_wallet_reconciles(self):
        r=replay(make_case("trend"))
        self.assertAlmostEqual(sum(x["pnl"] for x in r["closed"]),r["net_pnl"],places=2)
        self.assertAlmostEqual(sum(x["fee"] for x in r["fills"]),r["fees"],places=2)
        self.assertGreaterEqual(min(x["cash"] for x in r["curve"]),0)
        for x in r["fills"]: self.assertEqual(x["qty"],25)
    def test_expensive(self):
        r=replay(make_case("unaffordable"));self.assertEqual(r["trades"],0);self.assertGreater(r["rejected"],0);self.assertEqual(r["equity"],5000)
    def test_spread(self):
        r=replay(make_case("choppy"));self.assertGreater(r["rejected"],0)
    def test_input(self):
        raw=make_case("trend")
        cases=["wrong\n1",raw.replace("12.00","NaN",1),raw.replace("11.95,12.05","13.95,12.05",1),raw.replace("+05:30","",1),raw.replace("DEMO-TREND","OTHER",1),raw.replace(",25,2026",",24,2026",1),raw.replace("2026-01-29","2025-01-29",1)]
        rows=raw.splitlines();cases.append("\n".join([rows[0],rows[2],rows[1],*rows[3:]]))
        for c in cases:
            with self.subTest(c=c[:40]),self.assertRaises(ValueError):parse_csv(c)
    def test_risk_cap(self):
        r=replay(make_case("trend"),Config(exposure_pct=D("0.01")));self.assertEqual(r["trades"],0);self.assertGreater(r["rejected"],0)
    def test_halt(self):
        r=replay(make_case("choppy"),Config(max_drawdown_pct=D("0.002")))
        first=next((x["index"] for x in r["curve"] if x["halted"]),None)
        self.assertIsNotNone(first);self.assertFalse(any(x["side"]=="BUY" and x["index"]>first for x in r["fills"]))
    def test_api(self):
        with tempfile.TemporaryDirectory() as d:
            os.environ["PAPER_DB"]=d+"/runs.db"
            try:
                c=TestClient(app)
                self.assertEqual(c.get("/health").json(),{"status":"ok","mode":"PAPER_ONLY","broker_orders":False})
                body={"csv":make_case("trend")};a=c.post("/replay",json=body);self.assertEqual(a.status_code,200)
                r=a.json();self.assertEqual(c.post("/replay",json=body).json()["id"],r["id"])
                self.assertEqual(c.get("/runs/"+r["id"]).json(),r)
                self.assertEqual(c.post("/replay",json={"csv":"invalid"}).status_code,422)
                self.assertEqual(c.post("/orders",json={}).status_code,404)
            finally:os.environ.pop("PAPER_DB",None)
if __name__=="__main__":unittest.main()
