import copy
import gzip
import json
import os
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient

from backend.api import app
from backend.intelligence import synthetic_universe
from backend.orderflow import (
    orderflow_demo, scan_at, replay_frames, synthetic_prints, evaluate_confluence,
    block_origins, classify_zone, alert_outcome, aggregate_tape, recorded_research
)


class OrderflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.universe=synthetic_universe()
        cls.data=orderflow_demo()
        cls.client=TestClient(app)

    def test_synthetic_print_volume_ohlc_and_depth(self):
        s=self.universe[0]
        for i,b in enumerate(s["bars"][:12]):
            tape,depth=synthetic_prints(s["symbol"],i,b)
            self.assertEqual(sum(t["quantity"] for t in tape),b["volume"])
            self.assertTrue(all(b["low"]<=t["price"]<=b["high"] for t in tape))
            self.assertTrue(all(t["side"] in ("BUY","SELL") for t in tape))
            self.assertEqual(len(depth["bid_levels"]),5)
            self.assertEqual(depth["bid_quantity"],sum(depth["bid_levels"]))
            self.assertEqual((tape,depth),synthetic_prints(s["symbol"],i,b))

    def test_missing_neutral_not_bearish(self):
        result=evaluate_confluence(100,vwap=100,poc=100,buy_pct=50,cvd=0,volume=1000)
        self.assertEqual(result["side"],"FLAT")
        self.assertEqual(result["score"],0)
        self.assertEqual(result["n"],4)
        self.assertEqual([s["state"] for s in result["signals"]],["NEUTRAL"]*4+["MISSING"])
        # 0.9 percent is not a 90% fractional imbalance!
        v=evaluate_confluence(100,book_imbalance=.9)
        self.assertEqual(v["signals"][-1]["state"],"NEUTRAL")
        v=evaluate_confluence(110,vwap=100,poc=100,buy_pct=75,cvd=50,volume=100,book_imbalance=25)
        self.assertEqual(v["score"],5)
        self.assertEqual(v["agree"],5)

    def test_profile_conservation_and_poc(self):
        for frame in self.data["frames"][::11]:
            for c in frame["candidates"]:
                self.assertEqual(c["observed_volume"],c["volume"])
                self.assertEqual(c["volume"],sum(p["volume"] for p in c["profile"]))
                self.assertEqual(c["cvd"],sum(p["buy"]-p["sell"] for p in c["profile"]))
                self.assertEqual(c["poc"],min(c["profile"],key=lambda p:(-p["volume"],p["price"]))["price"])
                self.assertAlmostEqual(c["buy_pct"],100*sum(p["buy"] for p in c["profile"])/c["volume"],places=3)
                self.assertTrue(0<=c["strength"]<=100)

    def test_frame_counts_and_abstention(self):
        self.assertEqual(len(self.data["frames"]),75)
        for f in self.data["frames"]:
            b=f["breadth"];self.assertEqual(b["bull"]+b["bear"]+b["flat"],24)
            self.assertEqual(sum(s["count"] for s in f["sectors"]),24)
            self.assertEqual(sum(s["bull"] for s in f["sectors"]),b["bull"])
            for c in f["candidates"]:
                self.assertIn(c["side"],("BULL","BEAR","FLAT"))
                self.assertEqual(c["specialist"]["stance"],"ABSTAIN")
                self.assertFalse(c["specialist"]["broker_orders"])
                self.assertEqual(c["specialist"]["observed_at"],f["time"])
                self.assertTrue(all(e["observed_at"]==f["time"] for e in c["specialist"]["evidence"]))
                if c["order_block"]:
                    z=c["order_block"]
                    self.assertLess(z["origin_index"],z["break_index"])
                    self.assertLessEqual(z["break_index"],f["index"])
                    if z["status"]=="MITIGATED": self.assertFalse(z["eligible"])
        self.assertFalse(self.data["broker_orders"])
        self.assertFalse(self.data["llm_active"])
        self.assertFalse(self.data["live_feed"])

    def test_future_mutation_and_truncation_invariance(self):
        index=12
        baseline=scan_at(self.universe,index)
        u=copy.deepcopy(self.universe)
        for s in u:
            s["bars"][index+1]["close"]=99999
        self.assertEqual(scan_at(u,index),baseline)
        for s in u: s["bars"]=s["bars"][:index+1]
        self.assertEqual(replay_frames(u,index),self.data["frames"][:index+1])

    def test_order_block_first_break_confirmed_and_non_repainting(self):
        t=datetime(2026,1,5,9,20,tzinfo=timezone(timedelta(hours=5,minutes=30)))
        def bar(i,o,h,l,c): return {"time":(t+timedelta(minutes=i*5)).isoformat(),"open":o,"high":h,"low":l,"close":c}
        bars=[bar(i,100,101,99,100.2) for i in range(6)]
        bars += [bar(6,100,100.3,98.9,99.5),bar(7,99.5,103.5,99.4,103),bar(8,103,106,102,105)]
        self.assertFalse(any(z["origin_index"]==6 for z in block_origins(bars[:7])))
        first=next(z for z in block_origins(bars[:8]) if z["origin_index"]==6)
        second=next(z for z in block_origins(bars) if z["origin_index"]==6)
        self.assertEqual(first,second)
        self.assertEqual(first["break_index"],7)
        self.assertEqual(classify_zone(first,bars)["status"],"UNTESTED")
        bars.append(bar(9,105,105.5,99.1,99.7))
        self.assertEqual(classify_zone(first,bars)["status"],"IN_ZONE")
        bars.append(bar(10,99.7,103,99.2,102.5))
        self.assertEqual(classify_zone(first,bars)["status"],"RETESTED_HELD")
        bars.append(bar(11,102.5,103,98,98.5))
        self.assertEqual(classify_zone(first,bars)["status"],"MITIGATED")
        bars.append(bar(12,98.5,103,98.4,102.3))
        self.assertEqual(classify_zone(first,bars)["status"],"MITIGATED")

    def test_outcome_no_future_or_prealert_extremes(self):
        bars=[{"close":100,"high":10000,"low":.01},{"close":100,"high":10000,"low":.01},
              {"close":102,"high":103,"low":98},{"close":99,"high":103,"low":98},
              {"close":105,"high":106,"low":99}]
        a={"index":1,"price":100,"side":"BULL","id":"x"}
        out=alert_outcome(a,bars[:2])
        self.assertIsNone(out["ret_5m"]);self.assertIsNone(out["mfe_pct"])
        out=alert_outcome(a,bars[:3])
        self.assertEqual(out["ret_5m"],2)
        self.assertIsNone(out["ret_15m"])
        self.assertEqual(out["mfe_pct"],3);self.assertEqual(out["mae_pct"],2)
        out=alert_outcome({**a,"side":"BEAR"},bars)
        self.assertEqual(out["ret_5m"],-2);self.assertEqual(out["ret_15m"],-5)
        self.assertEqual(out["mfe_pct"],2); self.assertEqual(out["mae_pct"],6)

    def test_alerts_and_edge_maturation(self):
        prev=0
        for f in self.data["frames"]:
            summary=f["edge_summary"];self.assertGreaterEqual(summary["total"],prev);prev=summary["total"]
            for h in (5,15,30,60):
                self.assertLessEqual(summary[f"matured_{h}m"],summary["total"])
                self.assertLessEqual(summary[f"positive_{h}m"],summary[f"matured_{h}m"])
            for a in f["edge"]:
                self.assertLessEqual(a["index"],f["index"])
                for h in (5,15,30,60):
                    self.assertEqual(a[f"ret_{h}m"] is None,f["index"]<a["index"]+h//5)
        self.assertGreater(prev,0)
        self.assertGreater(self.data["frames"][-1]["edge_summary"]["matured_60m"],0)

    def test_api_and_static_parity(self):
        r=self.client.get("/orderflow/demo")
        self.assertEqual(r.status_code,200)
        static=json.loads(gzip.decompress((Path(__file__).parents[1]/"ui/public/orderflow.json.gz").read_bytes()))
        self.assertEqual(r.json(),self.data)
        self.assertEqual(static,self.data)

    def test_recorded_missing_or_unknown_tape(self):
        p=[{"price":100,"quantity":10,"side":"BUY"},{"price":99,"quantity":2,"side":"UNKNOWN"}]
        complete=aggregate_tape(100,12,p,None)
        self.assertIsNotNone(complete["vwap"])
        self.assertIsNone(complete["buy_pct"]);self.assertIsNone(complete["cvd"])
        self.assertIsNone(complete["book_imbalance"])
        self.assertEqual(sum(b["unknown"] for b in complete["profile"]),2)
        partial=aggregate_tape(100,15,p,None)
        for key in ("vwap","poc","cvd","buy_pct","book_imbalance"): self.assertIsNone(partial[key])
        self.assertEqual(partial["profile"],[])

    def recorded(self):
        return {"symbol":"SAMPLE","bars":[{"time":"2026-01-05T03:50:00+00:00",
             "open":100,"high":102,"low":99,"close":101,"volume":10,
             "prints":[{"observed_at":"2026-01-05T03:49:59+00:00","price":101,"quantity":10,"side":"BUY"}],
             "depth":{"observed_at":"2026-01-05T03:49:50+00:00","bid_quantity":150,"ask_quantity":50}}]}

    def test_recorded_authorization_and_depth_freshness(self):
        req=self.recorded()
        with patch.dict(os.environ,{"AGENTIC_MARKET_PRIVATE_USE":"0","AGENTIC_MARKET_LOCAL_TOKEN":""}):
            self.assertEqual(self.client.post("/orderflow/research",json=req).status_code,403)
        token="this-is-only-a-test-local-token"
        with patch.dict(os.environ,{"AGENTIC_MARKET_PRIVATE_USE":"1","AGENTIC_MARKET_LOCAL_TOKEN":token}):
            resp=self.client.post("/orderflow/research",json=req,headers={"X-Local-Market-Token":token})
            self.assertEqual(resp.status_code,200)
            self.assertEqual(resp.headers["Cache-Control"],"no-store")
            body=resp.json()
            self.assertEqual(body["depth_status"],"OBSERVED");self.assertEqual(body["candidate"]["book_imbalance"],50)
            self.assertFalse(body["live_feed"]);self.assertEqual(body["candidate"]["specialist"]["stance"],"ABSTAIN")
            req["bars"][0]["depth"]["observed_at"]="2026-01-05T03:49:00+00:00"
            out=recorded_research(req)
            self.assertEqual(out["depth_status"],"STALE")
            self.assertIsNone(out["candidate"]["book_imbalance"])
            self.assertIn("book_imbalance",out["candidate"]["specialist"]["missing_fields"])
            req["bars"][0]["depth"]["observed_at"]="2026-01-05T03:51:00+00:00"
            self.assertEqual(self.client.post("/orderflow/research",json=req,headers={"X-Local-Market-Token":token}).status_code,422)

    def test_recorded_invalid_print_and_session(self):
        req=self.recorded()
        req["bars"][0]["prints"][0]["quantity"]=11
        with self.assertRaises(ValueError): recorded_research(req)
        req=self.recorded()
        req["bars"][0]["time"]="2026-01-05T03:55:00+00:00"
        with self.assertRaises(ValueError): recorded_research(req)
        req=self.recorded()
        req["bars"][0]["prints"][0]["observed_at"]="2026-01-05T03:50:01+00:00"
        with self.assertRaises(ValueError): recorded_research(req)

if __name__=="__main__": unittest.main()
