"""Deterministic long-only paper replay; no broker order methods or credentials."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import csv, io, hashlib, json
from .agents import technical_agent,liquidity_agent,entry_gate,exit_reviewer

D=Decimal
CENT=D("0.01")
def money(x): return D(x).quantize(CENT,rounding=ROUND_HALF_UP)
def f(x): return float(money(x))
@dataclass(frozen=True)
class Tick:
    time: datetime
    symbol: str
    bid: Decimal
    ask: Decimal
    close: Decimal
    lot: int
    expiry: str

def parse_csv(raw: str):
    if len(raw)>1_500_000: raise ValueError("CSV exceeds 1.5 MB")
    reader=csv.DictReader(io.StringIO(raw))
    required={"timestamp","symbol","bid","ask","close","lot_size","expiry"}
    if not reader.fieldnames or not required.issubset(reader.fieldnames): raise ValueError("Required columns: "+", ".join(sorted(required)))
    ticks=[]
    for row in reader:
        try:
            t=datetime.fromisoformat(row["timestamp"])
            if t.tzinfo is None: raise ValueError("Timestamp must include timezone")
            bid,ask,close=(D(row[k]) for k in ("bid","ask","close"))
            lot=int(row["lot_size"]); expiry=datetime.fromisoformat(row["expiry"]).date()
            if not all(x.is_finite() and x>0 and x<1_000_000 for x in (bid,ask,close)) or not bid<=close<=ask or lot<1 or lot>10000 or t.astimezone(timezone(timedelta(hours=5,minutes=30))).date()>expiry: raise ValueError("Invalid quote, lot or expiry")
            if not row["symbol"] or len(row["symbol"])>80: raise ValueError("Invalid symbol")
            item=Tick(t,row["symbol"],bid,ask,close,lot,expiry.isoformat())
            if ticks and (t<=ticks[-1].time or item.symbol!=ticks[0].symbol or item.lot!=ticks[0].lot or item.expiry!=ticks[0].expiry): raise ValueError("Replay needs one instrument, fixed lot/expiry and strictly increasing timestamps")
            ticks.append(item)
            if len(ticks)>10000: raise ValueError("Too many rows")
        except (KeyError,TypeError,InvalidOperation,ValueError) as ex: raise ValueError("Invalid row "+str(reader.line_num)+": "+str(ex)) from ex
    if len(ticks)<10: raise ValueError("At least 10 valid quotes required")
    return ticks

@dataclass(frozen=True)
class Config:
    capital: Decimal=D("5000")
    exposure_pct: Decimal=D("0.25")
    max_drawdown_pct: Decimal=D("0.10")
    max_spread_pct: Decimal=D("0.025")
    fee_bps: Decimal=D("20")
    fixed_fee: Decimal=D("0")
    def check(self):
        if not all(v.is_finite() for v in asdict(self).values()) or not D("100")<=self.capital<=D("10000000") or not D("0")<self.exposure_pct<=D("1") or not D("0")<self.max_drawdown_pct<=D("1") or not D("0")<self.max_spread_pct<=D("1") or not D("0")<=self.fee_bps<=D("500") or not D("0")<=self.fixed_fee<=D("1000"): raise ValueError("Invalid simulation settings")

def replay(raw: str, cfg=Config(), source="uploaded CSV — unverified provenance"):
    cfg.check(); q=parse_csv(raw); cash=money(cfg.capital); peak=cash; drawdown=D(0); position=None; pending=None; halted=False
    curve=[]; events=[]; fills=[]; closed=[]; rejected=0; fees=D(0)
    def fee(notional): return money(abs(notional)*cfg.fee_bps/D(10000)+cfg.fixed_fee)
    for i,t in enumerate(q):
        time=t.time.isoformat()
        if pending is not None:
            action,signal=pending; pending=None
            if action=="BUY":
                notional=money(t.ask*t.lot); charge=fee(notional); spread=(t.ask-t.bid)/t.close
                if entry_gate(cash=cash,minimum=notional+charge,cap=cfg.capital*cfg.exposure_pct,spread=spread,spread_limit=cfg.max_spread_pct,halted=halted):
                    rejected+=1; events.append({"index":i,"time":time,"agent":"Risk gate","decision":"REJECT","reason":"Execution quote exceeds spread, cash or exposure limit."})
                else:
                    cash-=notional+charge; fees+=charge; position=(i,t.lot,t.ask,notional,charge)
                    fills.append({"index":i,"signal_index":signal,"time":time,"side":"BUY","price":f(t.ask),"qty":t.lot,"fee":f(charge),"cash":f(cash)})
            elif action=="SELL" and position:
                ent,qty,entry,paid,entry_fee=position; gross=money(t.bid*qty); charge=fee(gross)
                cash+=gross-charge; fees+=charge; pnl=gross-charge-paid-entry_fee
                closed.append({"entry_index":ent,"exit_index":i,"pnl":f(pnl),"entry":f(entry),"exit":f(t.bid),"qty":qty})
                fills.append({"index":i,"signal_index":signal,"time":time,"side":"SELL","price":f(t.bid),"qty":qty,"fee":f(charge),"cash":f(cash)});position=None
        equity=cash+(money(t.bid*position[1])-fee(money(t.bid*position[1])) if position else D(0))
        peak=max(peak,equity); dd=(peak-equity)/peak; drawdown=max(drawdown,dd)
        if dd>=cfg.max_drawdown_pct: halted=True
        curve.append({"index":i,"time":time,"price":f(t.close),"bid":f(t.bid),"ask":f(t.ask),"equity":f(equity),"cash":f(cash),"open_qty":position[1] if position else 0,"halted":halted})
        if i==len(q)-1: break
        if i<4: continue
        technical=technical_agent(q[i-4:i+1]); liquidity=liquidity_agent(t,cfg.max_spread_pct)
        trend,spread=technical.value,liquidity.value
        for name,opinion in (("Technical agent",technical),("Liquidity agent",liquidity)):
            events.append({"index":i,"time":time,"agent":name,"decision":opinion.decision,"reason":opinion.evidence})
        if position:
            if exit_reviewer(index=i,terminal_index=len(q)-1,halted=halted,trend=trend,entry_index=position[0]):
                pending=("SELL",i);events.append({"index":i,"time":time,"agent":"Strategy reviewer","decision":"PAPER EXIT","reason":"Holding-period, reversal, risk or end-of-replay rule; next quote execution."})
        elif trend>D(".015") and i<len(q)-2:
            notional=money(t.ask*t.lot)
            reason=entry_gate(cash=cash,minimum=notional+fee(notional),cap=cfg.capital*cfg.exposure_pct,spread=spread,spread_limit=cfg.max_spread_pct,halted=halted)
            if reason:
                rejected+=1;events.append({"index":i,"time":time,"agent":"Risk gate","decision":"REJECT","reason":reason})
            else:
                pending=("BUY",i);events.append({"index":i,"time":time,"agent":"Risk gate","decision":"PAPER BUY","reason":"Illustrative momentum hypothesis; fills at next quote (not a real order)."})
    net=curve[-1]["equity"]-f(cfg.capital);wins=sum(t["pnl"]>0 for t in closed);n=len(closed)
    id_material=raw+json.dumps({k:str(v) for k,v in asdict(cfg).items()},sort_keys=True)+source
    return {"id":hashlib.sha256(id_material.encode()).hexdigest()[:16],"mode":"PAPER_ONLY","source":source,"symbol":q[0].symbol,"capital":f(cfg.capital),"equity":curve[-1]["equity"],"net_pnl":round(net,2),"fees":f(fees),"trades":n,"wins":wins,"win_rate":round(100*wins/n,2) if n else None,"expectancy":round(sum(t["pnl"] for t in closed)/n,2) if n else None,"max_drawdown_pct":round(float(drawdown*100),2),"rejected":rejected,"curve":curve,"events":events,"fills":fills,"closed":closed,"settings":{k:str(v) for k,v in asdict(cfg).items()},"limitations":["Illustrative deterministic signal, not a trained predictive model.","Opt-in CSV replay data may have unknown provenance; demo data is synthetic.","No broker API, live orders, leverage, short positions or cross-instrument portfolio.","Fee settings are assumptions, not a verified statutory cost calculator."]}
