import os, unittest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from backend.api import app
from backend.market_data import (parse_quote, fetch_quote, market_research, MarketError,
                                 local_llm_review, snapshot_evidence)

NOW=datetime(2026,12,23,7,0,0,tzinfo=timezone.utc)
def coin(when=NOW):
 return {"bid":"100","ask":"101","price":"100.50","time":when.isoformat()}
def nubra(when=NOW):
 return {"quotes":[{"refId":71878,"ticker":"RELIANCE","exchange":"NSE","assetType":"STOCKS",
 "timestamp":int(when.timestamp()*1_000_000_000),"lastTradedPrice":131330,
 "bids":[{"price":131330,"quantity":775}],"asks":[{"price":131340,"quantity":176}],"marketState":"CONTINUOUS"}]}
KEY="NSE_EQ|INE848E01016"
def upstox(when=NOW):
 return {"status":"success","data":{"NSE_EQ:NHPC":{
 "instrument_token":KEY,"symbol":"NHPC","timestamp":NOW.isoformat(),
 "last_trade_time":str(int(when.timestamp()*1000)),"last_price":75.8,
 "depth":{"buy":[{"price":75.75,"quantity":10}],"sell":[{"price":75.85,"quantity":20}]}}}}
class MarketDataTests(unittest.TestCase):
 def test_coinbase_source_time(self):
  q=parse_quote("coinbase","BTC-USD",coin(),NOW)
  self.assertEqual(q.currency,"USD");self.assertEqual(q.freshness,"FRESH")
  self.assertEqual(q.observed_at,NOW.isoformat());self.assertIn("crypto",q.market)
 def test_nubra_paise_ns(self):
  q=parse_quote("nubra","71878",nubra(),NOW)
  self.assertEqual(str(q.bid),"1313.3");self.assertEqual(q.currency,"INR")
  self.assertEqual(q.freshness,"FRESH");self.assertEqual(q.bid_quantity,775)
 def test_upstox_last_trade_not_response_clock(self):
  q=parse_quote("upstox",KEY,upstox(NOW-timedelta(seconds=60)),NOW)
  self.assertEqual(q.freshness,"STALE");self.assertEqual(q.age_seconds,60)
 def test_stale_future_and_closed_skip_model(self):
  spy=MagicMock()
  for t in (NOW-timedelta(seconds=31), NOW+timedelta(seconds=3)):
   q=parse_quote("coinbase","BTC-USD",coin(t),NOW)
   self.assertEqual(market_research(q,True,spy)["llm"]["status"],"ABSTAIN")
  body=nubra();body["quotes"][0]["marketState"]="POST_CLOSE"
  q=parse_quote("nubra","71878",body,NOW)
  self.assertEqual(market_research(q,True,spy)["llm"]["status"],"ABSTAIN")
  spy.assert_not_called()
 def test_bad_quotes(self):
  for change in ({"bid":"NaN"},{"ask":"99"},{"time":"2026-12-23T07:00:00"},{"time":None},{"price":True}):
   with self.subTest(change=change), self.assertRaises(MarketError):
    parse_quote("coinbase","BTC-USD",{**coin(),**change},NOW)
 def test_mismatch_and_unsupported_asset(self):
  with self.assertRaises(MarketError):parse_quote("nubra","999",nubra(),NOW)
  with self.assertRaises(MarketError):parse_quote("upstox","NSE_FO|123",upstox(),NOW)
  with self.assertRaises(MarketError):parse_quote("coinbase","NIFTY",coin(),NOW)
 def test_market_disabled_by_default(self):
  with patch.dict(os.environ,{},clear=True):
   c=TestClient(app);r=c.post("/market/research",json={"provider":"coinbase","instrument":"BTC-USD"})
   self.assertEqual(r.status_code,403)
 def test_private_market_route_mocked_provider(self):
  with patch.dict(os.environ,{"AGENTIC_MARKET_PRIVATE_USE":"1","AGENTIC_MARKET_LOCAL_TOKEN":"x"*24},clear=True), patch("backend.api.fetch_quote",return_value=parse_quote("coinbase","BTC-USD",coin(),NOW)):
   c=TestClient(app);r=c.post("/market/research",headers={"X-Local-Market-Token":"x"*24},json={"provider":"coinbase","instrument":"BTC-USD"})
   self.assertEqual(r.status_code,200);self.assertEqual(r.headers["cache-control"],"no-store");out=r.json()
   self.assertEqual(out["mode"],"PRIVATE_MARKET_RESEARCH_ONLY")
   self.assertEqual(out["llm"]["status"],"DISABLED");self.assertIn("NONE",out["execution_effect"])
   self.assertEqual(c.post("/market/research",headers={"X-Local-Market-Token":"wrong"},json={"provider":"coinbase","instrument":"BTC-USD"}).status_code,403)
 def test_broker_auth_gated_before_network(self):
  with patch.dict(os.environ,{},clear=True),patch("backend.market_data.httpx.Client") as client:
   for src,instrument in [("nubra","71878"),("upstox",KEY)]:
    with self.assertRaises(MarketError):fetch_quote(src,instrument)
   client.assert_not_called()
 def test_llm_local_only_and_evidence_schema(self):
  ev=snapshot_evidence(parse_quote("coinbase","BTC-USD",coin(),NOW))
  with patch.dict(os.environ,{"AGENTIC_MARKET_LOCAL_LLM":"ollama","AGENTIC_MARKET_LOCAL_LLM_OFFLINE_CONFIRMED":"1"},clear=True),patch("backend.market_data.httpx.Client") as client:
   c=client.return_value.__enter__.return_value
   c.get.return_value.json.return_value={"models":[{"name":"qwen2.5:3b","size":123456789}]}
   c.post.return_value.json.return_value={"message":{"content":'{"specialist":"Reviewer","stance":"OBSERVE","evidence_ids":["bid"],"explanation":"One private quote only.","caveat":"No history."}'}}
   self.assertEqual(local_llm_review(ev)["status"],"LOCAL_SHADOW_UNVERIFIED_NARRATIVE")
   self.assertTrue(c.post.call_args.args[0].startswith("http://127.0.0.1:11434/"))
   c.post.return_value.json.return_value={"message":{"content":'{"specialist":"Reviewer","stance":"OBSERVE","evidence_ids":["fake"],"explanation":"test","caveat":"test"}'}}
   self.assertEqual(local_llm_review(ev)["status"],"ABSTAIN")
 def test_llamacpp_local_only_structured_schema(self):
  ev=snapshot_evidence(parse_quote("coinbase","BTC-USD",coin(),NOW))
  with patch.dict(os.environ,{"AGENTIC_MARKET_LOCAL_LLM":"llamacpp","AGENTIC_MARKET_LOCAL_LLM_OFFLINE_CONFIRMED":"1"},clear=True),patch("backend.market_data.httpx.Client") as client:
   c=client.return_value.__enter__.return_value
   c.get.return_value.json.return_value={"data":[{"id":"qwen2.5-local","owned_by":"llamacpp","meta":{"size":415182688}}]}
   c.post.return_value.json.return_value={"choices":[{"message":{"content":'{"specialist":"Reviewer","stance":"OBSERVE","evidence_ids":["bid"],"explanation":"One quote only.","caveat":"No history."}'}}]}
   self.assertEqual(local_llm_review(ev)["status"],"LOCAL_SHADOW_UNVERIFIED_NARRATIVE")
   self.assertEqual(c.post.call_args.args[0],"http://127.0.0.1:11435/v1/chat/completions")
   self.assertIn("bid",c.post.call_args.kwargs["json"]["response_format"]["json_schema"]["schema"]["properties"]["evidence_ids"]["items"]["enum"])
   self.assertFalse(client.call_args.kwargs["trust_env"])
 def test_ollama_rejects_remote_model_metadata(self):
  ev=snapshot_evidence(parse_quote("coinbase","BTC-USD",coin(),NOW))
  with patch.dict(os.environ,{"AGENTIC_MARKET_LOCAL_LLM":"ollama","AGENTIC_MARKET_LOCAL_LLM_OFFLINE_CONFIRMED":"1"},clear=True),patch("backend.market_data.httpx.Client") as client:
   c=client.return_value.__enter__.return_value
   c.get.return_value.json.return_value={"models":[{"name":"qwen2.5:3b","size":123456789,"remote_host":"example.com"}]}
   self.assertEqual(local_llm_review(ev)["status"],"UNAVAILABLE")
   c.post.assert_not_called()
 def test_remote_llm_never_used(self):
  with patch.dict(os.environ,{"AGENTIC_GROQ_API_KEY":"unrelated","AGENTIC_LLM_DATA_OPT_IN":"1"},clear=True),patch("backend.market_data.httpx.Client") as client:
   q=parse_quote("coinbase","BTC-USD",coin(),NOW)
   self.assertEqual(market_research(q,True)["llm"]["status"],"UNAVAILABLE")
   client.assert_not_called()
if __name__=="__main__":unittest.main()
