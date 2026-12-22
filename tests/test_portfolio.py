import unittest
from decimal import Decimal
from backend.portfolio import portfolio_replay
from backend.demo import make_case
class PortfolioTests(unittest.TestCase):
 def setUp(self):
  self.inputs=[make_case(k) for k in ('trend','choppy','unaffordable')]
 def test_concurrent_and_budget(self):
  r=portfolio_replay(self.inputs);self.assertEqual(sum(Decimal(str(x)) for x in r['allocations']),Decimal('5000'));self.assertGreaterEqual(r['max_simultaneous_positions'],2)
  self.assertTrue(all(x['cash']>=0 for x in r['timeline']))
  self.assertAlmostEqual(sum(x['equity'] for x in r['runs']),r['equity'],places=2)
  self.assertEqual(r['timeline'][-1]['active'],0)
 def test_reproducibility(self): self.assertEqual(portfolio_replay(self.inputs),portfolio_replay(self.inputs))
 def test_bad_alignment(self):
  with self.assertRaises(ValueError):portfolio_replay([self.inputs[0],self.inputs[1].replace('09:15:00','09:14:00',1)])
 def test_duplicate_contract(self):
  with self.assertRaises(ValueError):portfolio_replay([self.inputs[0],self.inputs[0]])
 def test_portfolio_api(self):
  import tempfile,os
  from fastapi.testclient import TestClient
  from backend.api import app
  with tempfile.TemporaryDirectory() as d:
   os.environ["PAPER_DB"]=d+"/runs.db"
   try:
    c=TestClient(app);res=c.post("/portfolio/replay",json={"csvs":self.inputs});self.assertEqual(res.status_code,200);data=res.json()
    self.assertEqual(data,c.get("/runs/"+data["id"]).json())
    self.assertEqual(data["id"],c.post("/portfolio/replay",json={"csvs":self.inputs}).json()["id"])
    self.assertEqual(c.post("/portfolio/replay",json={"csvs":[self.inputs[0],self.inputs[0]]}).status_code,422)
   finally:os.environ.pop("PAPER_DB",None)
