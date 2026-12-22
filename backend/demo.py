from datetime import datetime,timedelta,timezone
from pathlib import Path
from decimal import Decimal
import json,sys
from .engine import replay
from .portfolio import portfolio_replay
ROOT=Path(__file__).resolve().parents[1]
def make_case(name):
    header="timestamp,symbol,bid,ask,close,lot_size,expiry\n"
    start=datetime(2026,1,5,9,15,tzinfo=timezone(timedelta(hours=5,minutes=30)))
    rows=[]
    for i in range(76):
        p= (12 + (i%18)*.22 if name=="trend" else 17+(i%10)*.13-(i//10)*.48 if name=="choppy" else 65+i*.55)
        p=round(p,2); half=.05 if name!="choppy" or i%5 else .40
        rows.append(f"{(start+timedelta(minutes=5*i)).isoformat()},DEMO-{name.upper()},{p-half:.2f},{p+half:.2f},{p:.2f},25,2026-01-29")
    return header+"\n".join(rows)+"\n"
def export():
    cases={}
    for name in ["trend","choppy","unaffordable"]:
        raw=make_case(name); (ROOT/"data"/f"{name}.csv").write_text(raw)
        cases[name]=replay(raw,source=f"Synthetic engineering fixture: {name} (not historical market data)")
    (ROOT/"ui"/"public"/"demo.json").write_text(json.dumps(cases,separators=(",",":")))
    print({k:(v["trades"],v["net_pnl"],v["rejected"]) for k,v in cases.items()})
    portfolio=portfolio_replay([make_case("trend"),make_case("choppy"),make_case("unaffordable")],source="Synthetic parallel engineering fixture — not market history")
    (ROOT/"ui"/"public"/"portfolio.json").write_text(json.dumps(portfolio,separators=(",",":")))
    print("Parallel fixture:",portfolio["max_simultaneous_positions"],portfolio["net_pnl"],portfolio["allocations"])
if __name__=="__main__": export()
