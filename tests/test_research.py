import unittest,json
from backend.demo import make_case
from backend.research import research,structured_validate
from backend.engine import replay
from backend.api import app
from fastapi.testclient import TestClient
class ResearchTests(unittest.TestCase):
 def test_future_not_used(self):
  raw=make_case("trend");lines=raw.splitlines();alt="\n".join(lines[:42]+[line.replace("DEMO-TREND","DEMO-TREND") for line in lines[42:]])+"\n"
  # Change valid future quotes only, retain same instrument identity.
  fields=lines[-1].split(",");fields[2:5]=["100","102","101"];lines[-1]=",".join(fields)
  changed="\n".join(lines)+"\n"
  self.assertEqual(research(raw,30)["snapshot"],research(changed,30)["snapshot"])
 def test_missing_data_abstention(self):
  d=research(make_case("trend"),0);self.assertTrue(any(o["stance"]=="ABSTAIN" for o in d["specialists"]));self.assertEqual(d["llm"]["status"],"DISABLED")
  self.assertIsNone(next(v["value"] for v in d["snapshot"]["evidence"] if v["id"]=="sma_20"))
 def test_no_fake_model(self):
  d=research(make_case("trend"),40);self.assertIn("NOT_LOADED",d["model_readiness"]["Kronos"]["status"]);self.assertEqual(d["execution_effect"].split()[0],"NONE")
 def test_bad_evidence(self):
  with self.assertRaises(ValueError):structured_validate({"specialist":"Mock","stance":"OBSERVE","evidence_ids":["invented"],"explanation":"test","caveat":"test"},{"bid"})
 def test_provider_shadow(self):
  raw=make_case("trend");baseline=replay(raw)
  d=research(raw,40,True,provider=lambda evidence:{"status":"MOCK_TEST_ONLY"})
  self.assertEqual(d["llm"]["status"],"MOCK_TEST_ONLY");self.assertEqual(replay(raw),baseline)
 def test_api(self):
  c=TestClient(app);r=c.post("/research",json={"csv":make_case("trend"),"observation":40});self.assertEqual(r.status_code,200);self.assertEqual(r.json()["mode"],"PAPER_RESEARCH_SHADOW")
  self.assertEqual(c.post("/research",json={"csv":make_case("trend"),"observation":9999}).status_code,422)
