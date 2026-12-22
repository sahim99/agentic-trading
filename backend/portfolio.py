"""Parallel paper sleeves, statically allocated from one shared virtual budget.
No cross-sleeve borrowing, no broker connections, no dynamic shared margin.
"""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D
from dataclasses import replace
from .engine import Config,replay,parse_csv,money,f
import hashlib,json
def portfolio_replay(inputs, cfg=Config(), source="Imported CSVs — unverified provenance"):
    cfg.check()
    if not 2<=len(inputs)<=6:raise ValueError("Two to six contracts required")
    ticks=[parse_csv(raw) for raw in inputs]
    names=[t[0].symbol for t in ticks]
    if len(set(names))!=len(names):raise ValueError("Contracts must have distinct symbols")
    stamps=[[t.time for t in ts] for ts in ticks]
    if any(s!=stamps[0] for s in stamps[1:]):raise ValueError("Portfolio V1 requires aligned timestamps across contracts")
    total=money(cfg.capital); cents=int(total*100); q,r=divmod(cents,len(inputs))
    alloc=[D(q+(i<r))/100 for i in range(len(inputs))]
    with ThreadPoolExecutor(max_workers=len(inputs),thread_name_prefix="paper-sleeve") as pool:
        jobs=[pool.submit(replay,raw,replace(cfg,capital=a),source) for raw,a in zip(inputs,alloc)]
        runs=[j.result() for j in jobs]
    timeline=[];peak=total;maxdd=D(0)
    for i,t in enumerate(stamps[0]):
        rows=[v["curve"][i] for v in runs]
        equity=sum(D(str(row["equity"])) for row in rows); cash=sum(D(str(row["cash"])) for row in rows)
        peak=max(peak,equity);maxdd=max(maxdd,(peak-equity)/peak)
        timeline.append({"index":i,"time":t.isoformat(),"equity":f(equity),"cash":f(cash),"active":sum(row["open_qty"]>0 for row in rows),"positions":[{"symbol":run["symbol"],"qty":row["open_qty"],"equity":row["equity"],"cash":row["cash"],"price":row["price"]} for run,row in zip(runs,rows)]})
    return {"id":hashlib.sha256(json.dumps([v["id"] for v in runs]).encode()).hexdigest()[:16],"mode":"PAPER_ONLY","source":source,"capital":f(total),"allocations":[f(v) for v in alloc],"equity":timeline[-1]["equity"],"net_pnl":round(timeline[-1]["equity"]-f(total),2),"max_drawdown_pct":round(float(maxdd*100),2),"max_simultaneous_positions":max(v["active"] for v in timeline),"rejected":sum(v["rejected"] for v in runs),"runs":runs,"timeline":timeline,"limitations":["Fixed independent capital sleeves. Not dynamic cross-margin, global kill switch or a live parallel broker workflow.","Aligned input timestamps required; shown events are actual deterministic simulation records."]}
