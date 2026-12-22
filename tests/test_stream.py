import unittest,tempfile,os,json
from fastapi.testclient import TestClient
from backend.api import app
from backend.demo import make_case
class SignalStream(unittest.TestCase):
 def test_actual_backend_events(self):
  with tempfile.TemporaryDirectory() as d:
   os.environ["PAPER_DB"]=d+"/stream.db"
   try:
    client=TestClient(app)
    raw="\n".join(make_case("trend").splitlines()[:13])+"\n"
    r=client.post("/replay",json={"csv":raw}).json()
    stream=client.get("/runs/"+r["id"]+"/stream?interval_ms=20")
    self.assertEqual(stream.status_code,200);self.assertIn("text/event-stream",stream.headers["content-type"])
    data=[json.loads(line[6:]) for line in stream.text.splitlines() if line.startswith("data: ")]
    self.assertEqual([s["index"] for s in data[:-1]],list(range(len(r["curve"]))))
    self.assertEqual(data[-2]["snapshot"],r["curve"][-1]);self.assertEqual(data[-1]["mode"],"PAPER_REPLAY_STREAM")
    self.assertEqual(client.get("/runs/unknown/stream").status_code,404)
   finally:os.environ.pop("PAPER_DB",None)
