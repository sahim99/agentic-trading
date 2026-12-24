from fastapi import FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,Field
from decimal import Decimal
from pathlib import Path
import json, sqlite3, os
from .engine import Config,replay
from .portfolio import portfolio_replay
app=FastAPI(title="Agentic Trading — Paper Replay",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:3000","http://127.0.0.1:3000"],allow_methods=["GET","POST"],allow_headers=["Content-Type"])
class ReplayRequest(BaseModel):
    csv: str=Field(min_length=1,max_length=1500000)
    capital: Decimal=Decimal("5000")
    exposure_pct: Decimal=Decimal("0.25")
    max_drawdown_pct: Decimal=Decimal("0.10")
    max_spread_pct: Decimal=Decimal("0.025")
    fee_bps: Decimal=Decimal("20")
    fixed_fee: Decimal=Decimal("0")
def db():
    p=Path(os.environ.get("PAPER_DB","data/paper.db"));p.parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(str(p));con.execute("CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, payload TEXT NOT NULL)");return con
@app.get("/health")
def health(): return {"status":"ok","mode":"PAPER_ONLY","broker_orders":False}
@app.post("/replay")
def run(req: ReplayRequest):
    try:
        cfg=Config(**req.model_dump(exclude={"csv"})); result=replay(req.csv,cfg)
    except ValueError as ex: raise HTTPException(422,str(ex))
    with db() as con: con.execute("INSERT OR IGNORE INTO runs VALUES (?,?)",(result["id"],json.dumps(result)))
    return result
@app.get("/runs/{run_id}")
def get_run(run_id:str):
    with db() as con: row=con.execute("SELECT payload FROM runs WHERE id=?",(run_id,)).fetchone()
    if not row: raise HTTPException(404,"Unknown paper run")
    return json.loads(row[0])

class PortfolioRequest(BaseModel):
    csvs:list[str]=Field(min_length=2,max_length=6)
    capital:Decimal=Decimal("5000")
@app.post("/portfolio/replay")
def portfolio(req:PortfolioRequest):
    try:
        result=portfolio_replay(req.csvs,Config(capital=req.capital))
    except ValueError as ex:raise HTTPException(422,str(ex))
    with db() as con:con.execute("INSERT OR IGNORE INTO runs VALUES (?,?)",(result["id"],json.dumps(result)))
    return result
from .research import ResearchRequest,research
@app.post("/research")
def research_endpoint(req:ResearchRequest):
    try:return research(req.csv,req.observation,req.enable_provider)
    except ValueError as ex:raise HTTPException(422,str(ex))

from fastapi.responses import StreamingResponse
from fastapi import Query
import asyncio
@app.get("/runs/{run_id}/stream")
def stream_replay(run_id:str,interval_ms:int=Query(default=150,ge=20,le=1500)):
    run=get_run(run_id)
    rows=run.get("curve") or run.get("timeline")
    if not rows:raise HTTPException(422,"Invalid paper run")
    async def generate():
        for index,row in enumerate(rows):
            payload={"run_id":run_id,"mode":"PAPER_REPLAY_STREAM","index":index,"total":len(rows),"snapshot":row}
            if "curve" in run:
                payload["events"]=[x for x in run["events"] if x["index"]==index]
                payload["fills"]=[x for x in run["fills"] if x["index"]==index]
            else:payload["lanes"]=[{"symbol":r["symbol"],"events":[x for x in r["events"] if x["index"]==index],"fills":[x for x in r["fills"] if x["index"]==index]} for r in run["runs"]]
            yield "event: snapshot\ndata: "+json.dumps(payload,separators=(",",":"))+"\n\n"
            await asyncio.sleep(interval_ms/1000)
        yield "event: complete\ndata: "+json.dumps({"run_id":run_id,"mode":"PAPER_REPLAY_STREAM"})+"\n\n"
    return StreamingResponse(generate(),media_type="text/event-stream",headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})

# Private read-only market research; intentionally not part of public replay.
from fastapi import Header, Response
from .market_data import MarketRequest, MarketError, authorize_local, fetch_quote, market_research
@app.post("/market/research")
def market_research_endpoint(req:MarketRequest, response:Response, x_local_market_token:str|None=Header(default=None)):
    response.headers["Cache-Control"]="no-store"
    response.headers["Pragma"]="no-cache"
    try:authorize_local(x_local_market_token)
    except PermissionError as ex:raise HTTPException(403,str(ex))
    try:return market_research(fetch_quote(req.provider,req.instrument),req.enable_local_llm)
    except MarketError as ex:raise HTTPException(422,str(ex))

# Synthetic research dashboard only: deterministic calculations with no provider,
# model, credentials, persistence, or execution side effects.
from .intelligence import intelligence_demo
@app.get("/intelligence/demo")
def intelligence_demo_endpoint():
    return intelligence_demo()

# Read-only synthetic flow research; no broker/feed/model execution authority.
from .orderflow import orderflow_demo
@app.get("/orderflow/demo")
def orderflow_demo_endpoint():
    return orderflow_demo()

# Local authorization uses the same fail-closed private market gate, without
# accessing any remote providers or persisting imported tape data.
from .orderflow import RecordedFlowRequest, recorded_research
@app.post("/orderflow/research")
def orderflow_research_endpoint(req:RecordedFlowRequest, response:Response, x_local_market_token:str|None=Header(default=None)):
    response.headers["Cache-Control"]="no-store"
    response.headers["Pragma"]="no-cache"
    try: authorize_local(x_local_market_token)
    except PermissionError as ex: raise HTTPException(403,str(ex))
    try: return recorded_research(req)
    except ValueError as ex: raise HTTPException(422,str(ex))
