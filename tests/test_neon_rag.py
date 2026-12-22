import unittest
from unittest.mock import patch
from backend.neon_rag import embedding, retrieve_neon, seed_rows
from backend.research import research
from backend.demo import make_case
class NeonRagTests(unittest.TestCase):
    def test_embedding_deterministic(self):
        v=embedding("quote spread")
        self.assertEqual(len(v),64)
        self.assertEqual(v,embedding("spread quote"))
        self.assertAlmostEqual(sum(x*x for x in v),1)
    def test_default_local(self):
        with patch.dict("os.environ", {"AGENTIC_NEON_DATABASE_URL":""}):
            self.assertEqual(retrieve_neon("quote","2026-01-01T00:00:00+00:00")["status"],"NOT_CONFIGURED")
    def test_fallback(self):
        with patch("backend.research.retrieve_neon",return_value={"status":"UNAVAILABLE","evidence":[]}):
            result=research(make_case("trend"),20)
        self.assertEqual(result["retrieval"]["mode"],"POINT_IN_TIME_LOCAL_RETRIEVAL")
        self.assertEqual(result["retrieval"]["neon_status"],"UNAVAILABLE")
    def test_seed_classification(self):
        self.assertTrue(all("Synthetic" in r[1] for r in seed_rows()))

    def test_wrong_db(self):
        self.assertEqual(retrieve_neon("quote","2026-01-01T00:00:00+00:00",dsn="postgresql://test:test@some.neon.tech/neondb")["status"],"WRONG_DATABASE")
    def test_http_adapter_schema(self):
        from types import SimpleNamespace
        import json
        row={"evidence_id":"note","source":"synthetic","observed_at":"2026-01-01T00:00:00Z","body":"test","similarity":0.5}
        with patch.dict("os.environ",{"AGENTIC_NEON_TRANSPORT":"http"}),patch("backend.neon_rag.subprocess.run",return_value=SimpleNamespace(stdout=json.dumps([row]))) as run:
            result=retrieve_neon("quote","2026-01-02T00:00:00+00:00",dsn="postgresql://test:test@some.neon.tech/agentic_trading")
            self.assertEqual(result["status"],"ACTIVE_SYNTHETIC_PGVECTOR_HTTP")
            self.assertEqual(result["evidence"][0]["evidence_id"],"note")
            self.assertNotIn("test:test"," ".join(run.call_args.args[0]))
