import unittest
from backend.rag import Document,retrieve
from backend.research import research
from backend.demo import make_case
class RagTests(unittest.TestCase):
 def test_time_licence(self):
  past=Document("old","quote and spread","2026-01-01T09:00:00+05:30","test",True)
  future=Document("future","quote and spread","2026-01-02T09:00:00+05:30","test",True)
  unlicensed=Document("private","quote and spread","2026-01-01T09:00:00+05:30","test",False)
  self.assertEqual([e["evidence_id"] for e in retrieve("quote spread",[past,future,unlicensed],"2026-01-01T10:00:00+05:30")],["old"])
 def test_coverage_not_probability(self):
  d=research(make_case("trend"),0)["retrieval"]
  self.assertIsNone(d["coverage"]["calibrated_win_probability"]);self.assertLess(d["coverage"]["coverage_pct"],100)
  self.assertTrue(d["evidence"]);self.assertEqual(d["mode"],"POINT_IN_TIME_LOCAL_RETRIEVAL")

 def test_similar_cases_cannot_see_future(self):
  from backend.rag import similar_windows
  from backend.engine import parse_csv
  ticks=parse_csv(make_case("trend"));out=similar_windows(ticks,40)
  self.assertGreater(len(out),0)
  self.assertTrue(all(e["outcome_index"]<36 for e in out))
  self.assertTrue(all(e["observed_at"]<ticks[36].time.isoformat() for e in out))
  self.assertEqual(similar_windows(ticks[:41],40),out)
