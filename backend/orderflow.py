"""Read-only, point-in-time market-flow research on explicitly synthetic inputs.

Independent implementation of the public quantitative concepts described by
rohitprasad-code/tredye-noti (see docs/ORDERFLOW_INTEGRATION.md).
No upstream code, exchange data, live orders, forecasts or LLM calls.
"""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import gzip
import json
import math
import random

from .intelligence import BARS, synthetic_universe, validate_prefix

MODE = "SYNTHETIC_ORDERFLOW_REPLAY"
SOURCE = "Synthetic 5-minute candles, simulated aggressor prints and simulated depth; not NSE history"
HORIZONS = (5, 15, 30, 60)
FEATURE_KEYS = ("vwap", "poc", "buy_pct", "cvd", "book_imbalance")
LIMITATION = "Synthetic replay: not genuine exchange tape, confidence, liquidity, fill or profitability evidence."


def finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def rounded(x, digits=3):
    return round(x, digits) if finite(x) else None


def ratio_delta(price, reference):
    if not finite(price) or not finite(reference) or price <= 0 or reference <= 0:
        return None
    return 100 * (price - reference) / reference


def evaluate_confluence(price, *, vwap=None, poc=None, buy_pct=None, cvd=None,
                         book_imbalance=None, volume=None):
    """Evaluate five correlated evidence fields; absent inputs are MISSING.

    Buy share and CVD are algebraically linked at constant cumulative volume;
    VWAP and POC share prints. Votes are not independent confirmations.

    Book imbalance is explicitly expressed on the [-100,100] percent scale;
    do not reinterpret small percentages as fractions or use price change as
    disguised depth. Missing and neutral checks never vote bearish.
    """
    if not finite(buy_pct) or not 0 <= buy_pct <= 100:
        buy_pct = None
    if not finite(book_imbalance) or not -100 <= book_imbalance <= 100:
        book_imbalance = None
    if finite(volume) and (volume < 0 or (finite(cvd) and abs(cvd) > volume)):
        cvd = None
    if not finite(cvd):
        cvd = None
    checks = (
        ("vwap", "Price vs VWAP", vwap, ratio_delta(price, vwap), .03),
        ("poc", "Price vs POC", poc, ratio_delta(price, poc), .03),
        ("buy_pct", "Aggressor buy %", buy_pct, None if buy_pct is None else buy_pct-50, 1),
        ("cvd", "Cumulative volume delta", cvd, cvd, max(0, volume)*.001 if finite(volume) else 0),
        ("book_imbalance", "Order-book imbalance", book_imbalance, book_imbalance, 2),
    )
    signals = []
    for key, label, value, delta, band in checks:
        state = ("MISSING" if not finite(delta) else "NEUTRAL" if abs(delta) <= band
                 else "BULL" if delta > 0 else "BEAR")
        signals.append({"key":key, "label":label, "state":state,
                        "value":rounded(value, 4) if state != "MISSING" else None})
    bull = sum(s["state"] == "BULL" for s in signals)
    bear = sum(s["state"] == "BEAR" for s in signals)
    n = sum(s["state"] != "MISSING" for s in signals)
    return {"score":bull-bear, "agree":max(bull,bear), "n":n, "bull":bull,"bear":bear,
            "neutral":n-bull-bear, "side":"BULL" if bull>bear else "BEAR" if bear>bull else "FLAT",
            "signals":signals}


def synthetic_prints(symbol, index, bar):
    """Deterministic *simulated* discrete transactions within one completed bar.

    Each print has an explicit synthetic aggressor label and quantity; the
    total equals bar volume. Depth is a distinct simulated observation,
    not another use of buy-selling volume.
    """
    seed = int.from_bytes(sha256(f"flow-fixture|{symbol}|{index}".encode()).digest()[:8], "big")
    rng = random.Random(seed)
    volume = bar["volume"]
    if type(volume) is not int or volume < 6:
        raise ValueError("Synthetic source bar must have integer volume >= 6")
    cuts = sorted(rng.sample(range(1,volume),5))
    quantities = [b-a for a,b in zip([0]+cuts,cuts+[volume])]
    prices = [bar["open"],bar["high"],bar["low"],
              round(rng.uniform(bar["low"],bar["high"]),2),
              round(rng.uniform(bar["low"],bar["high"]),2),bar["close"]]
    # Simulate imperfect correlation with direction. These labels are invented
    # for engineering validation, never an inferred real aggressor side.
    direction = 1 if bar["close"] > bar["open"] else -1 if bar["close"] < bar["open"] else 0
    probability = .5 + .10 * direction
    prints = [{"price":min(bar["high"],max(bar["low"],p)),"quantity":q,
               "side":"BUY" if rng.random()<probability else "SELL"} for p,q in zip(prices, quantities)]
    # independent five-level resting bid/ask quantities
    bids = [rng.randint(10,1300) for _ in range(5)]
    asks = [rng.randint(10,1300) for _ in range(5)]
    return prints, {"bid_quantity":sum(bids),"ask_quantity":sum(asks),
                    "bid_levels":bids,"ask_levels":asks}


def aggregate_tape(opening, expected_volume, prints, depth):
    """Shared price-profile and order-flow calculation for synthetic or recorded tape.

    Partial volume: VWAP/POC/aggressor metrics stay unavailable rather than being
    represented as full-session figures. Unknown aggressors do not become sells.
    """
    buckets = defaultdict(lambda:[0,0,0])
    # Opening quote determines a fixed bin size for the replay, independent of later bars.
    step = max(1,round(opening * .25))  # paise; 0.25% of opening price
    qty = 0; total_buy = 0; unknown = 0; turnover = 0.0
    for trade in prints:
        p = trade["price"]; q = trade["quantity"]
        bucket = round(round(p*100)/step)*step
        bucket_side = 0 if trade["side"]=="BUY" else 1 if trade["side"]=="SELL" else 2
        buckets[bucket][bucket_side] += q
        qty += q; turnover += p*q
        if bucket_side==0: total_buy += q
        elif bucket_side==2: unknown+=q
    complete = qty==expected_volume and qty>0
    classified=complete and unknown==0
    profile = [{"price":price/100, "buy":sides[0],"sell":sides[1],"volume":sum(sides), "unknown":sides[2]}
               for price,sides in sorted(buckets.items())] if complete else []
    poc = min(profile,key=lambda b:(-b["volume"],b["price"]))["price"] if profile else None
    bidq,askq = (depth["bid_quantity"],depth["ask_quantity"]) if depth is not None else (None,None)
    imbalance=100*(bidq-askq)/(bidq+askq) if finite(bidq) and finite(askq) and bidq+askq>0 else None
    return {"volume":expected_volume,"observed_volume":qty,"unclassified_volume":unknown,
            "vwap":turnover/qty if complete else None,"poc":poc,
            "buy_pct":100*total_buy/qty if classified else None,"cvd":2*total_buy-qty if classified else None,
            "book_imbalance":imbalance,"profile":profile,"profile_bin_size":step/100,
            "bid_quantity":bidq,"ask_quantity":askq}


def trade_features(symbol, bars):
    """Aggregate only transactions/depth generated for the passed prefix."""
    tape=[]; depth=None
    for index,bar in enumerate(bars):
        prints,depth=synthetic_prints(symbol,index,bar)
        tape.extend(prints)
    return aggregate_tape(bars[0]["open"],sum(b["volume"] for b in bars), tape,depth)


def avg_range(bars):
    return sum(b["high"]-b["low"] for b in bars)/len(bars) if bars else 0


def block_origins(bars):
    """Find only *confirmed* zones from completed candles.

    Opposite candle preceding a 1–3-bar impulse and seven-bar structure break
    of at least 1.8 prior average ranges. First qualifying close freezes both
    the break index and impulse strength; later candles cannot repaint them.
    """
    results=[]
    for origin in range(6,len(bars)-1):
        o=bars[origin]
        if o["close"]==o["open"]: continue
        side="BULL" if o["close"] < o["open"] else "BEAR"
        history=bars[max(0,origin-6):origin+1]
        baseline=avg_range(bars[max(0,origin-14):origin])
        if baseline<=0: continue
        level=max(b["high"] for b in history) if side=="BULL" else min(b["low"] for b in history)
        for k in range(origin+1,min(len(bars),origin+4)):
            price=bars[k]["close"]
            impulse=price-o["low"] if side=="BULL" else o["high"]-price
            breaks=price>level if side=="BULL" else price<level
            if breaks and impulse>=1.8*baseline:
                results.append({"side":side,"bottom":o["low"],"top":o["high"],
                                "origin_index":origin,"break_index":k,
                                "strength":round(impulse/baseline,3),
                                "origin_time":o["time"],"break_time":bars[k]["time"]})
                break
    return results


def classify_zone(zone,bars,vwap=None):
    """Classify after confirmation. An invalidated block never revives."""
    bottom=zone["bottom"]; top=zone["top"]; side=zone["side"]
    is_bull=side=="BULL"; current=bars[-1]["close"]
    after=bars[zone["break_index"]+1:]
    invalidated=any(b["close"]<bottom if is_bull else b["close"]>top for b in after)
    touched=any(b["low"]<=top and b["high"]>=bottom for b in after)
    status=("MITIGATED" if invalidated else "IN_ZONE" if bottom<=current<=top
            else "RETESTED_HELD" if touched else "UNTESTED")
    distance=100*max(0,bottom-current,current-top)/current
    atr=avg_range(bars[-14:]); width=(top-bottom)/atr if atr>0 else None
    age=len(bars)-1-zone["break_index"]
    notes=[]
    if width is not None and not .5<=width<1.5: notes.append(("outside preferred width",10))
    if age>=60: notes.append(("stale zone",25))
    elif age>=30: notes.append(("aging zone",10))
    if zone["strength"]>=8: notes.append(("extreme impulse",35))
    elif zone["strength"]>=5: notes.append(("strong impulse",20))
    if finite(vwap) and ((is_bull and current<vwap) or (not is_bull and current>vwap)):
        notes.append(("opposes VWAP",15))
    local=datetime.fromisoformat(bars[-1]["time"]).astimezone(timezone(timedelta(hours=5,minutes=30)))
    if local.hour*60+local.minute>=14*60+30: notes.append(("late session",15))
    return {**zone,"status":status,"distance_pct":round(distance,3),
            "age_bars":age,"width_atr":rounded(width),"quality":max(0,100-sum(p for _,p in notes)),
            "quality_notes":[n for n,_ in notes],"touched":touched,"invalidated":invalidated}


def order_block(bars, side, vwap):
    """Choose aligned zone; invalidated or wide zones are context only."""
    zones=[classify_zone(z,bars,vwap) for z in block_origins(bars)]
    aligned=[z for z in zones if side=="FLAT" or z["side"]==side]
    active=[z for z in aligned if z["status"]!="MITIGATED" and
            z["distance_pct"]<=1.5 and z["width_atr"] is not None and z["width_atr"]<2.5]
    rank={"IN_ZONE":0,"UNTESTED":1,"RETESTED_HELD":2,"MITIGATED":3}
    choice=min(active,key=lambda z:(rank[z["status"]],-z["quality"],z["distance_pct"],-z["break_index"]),default=None)
    if choice is not None: return {**choice,"eligible":side!="FLAT"}
    context=min(aligned,key=lambda z:(z["distance_pct"],-z["break_index"]),default=None)
    return {**context,"eligible":False} if context is not None else None


def p90(values, floor):
    values=sorted(abs(v) for v in values if finite(v))
    return max(floor,values[min(len(values)-1,int(len(values)*.9))]) if values else floor


def feature_strength(rows):
    """Relative 0–100 heuristic, not model probability or a trade signal."""
    measures=[(r["buy_pct"]-50, r["cvd"]*r["price"]/1e7, r["book_imbalance"],
               (r["price"]-r["vwap"])/max(r["atr"],.00001)) for r in rows]
    scales=[p90([v[i] for v in measures],f) for i,f in enumerate((5,1e-9,10,.5))]
    for r,vals in zip(rows,measures):
        direction=1 if r["side"]=="BULL" else -1 if r["side"]=="BEAR" else 0
        # 40 points out of all five expected checks, not an inflated result
        # when inputs are missing. Four directional components sum to 60.
        confluence=r["agree"]*8
        r["strength"]=round(confluence+sum(w*min(1,max(0,v*direction/s))
                                           for v,s,w in zip(vals,scales,(20,15,10,15))),1)


def finding(candidate,time,source=SOURCE,limitation=LIMITATION):
    """Schema-compatible typed evidence and read-only specialist abstention."""
    evidence=[{"id":f"orderflow_{s['key']}", "feature":s["label"],"value":s["value"],
               "observed_at":time,"source":source,"limitation":limitation}
              for s in candidate["signals"]]
    missing=[s["key"] for s in candidate["signals"] if s["state"]=="MISSING"]
    return {"specialist":"Order-flow research specialist","stance":"ABSTAIN",
            "evidence_ids":[e["id"] for e in evidence],"evidence":evidence,
            "observed_at":time,"source":source,"missing_fields":missing,
            "explanation":f"{candidate['agree']}/{candidate['n']} observed checks agree; read-only research only.",
            "caveat":"No authorized exchange tape or validated contract/cost evidence. No orders.",
            "broker_orders":False}


def scan_at(universe,index):
    time=validate_prefix(universe,index)
    # Exact five-minute cadence required: horizon index must equal elapsed time.
    for instrument in universe:
        times=[datetime.fromisoformat(b["time"]) for b in instrument["bars"][:index+1]]
        if any((b-a).total_seconds()!=300 for a,b in zip(times,times[1:])):
            raise ValueError("Order-flow replay requires contiguous completed five-minute bars")
    candidates=[]
    for instrument in universe:
        bars=instrument["bars"][:index+1]
        b=bars[-1]; price=b["close"]; first=bars[0]["open"]
        features=trade_features(instrument["symbol"],bars)
        conf=evaluate_confluence(price,**{k:features[k] for k in (*FEATURE_KEYS,"volume")})
        zone=order_block(bars,conf["side"],features["vwap"])
        row={"symbol":instrument["symbol"],"sector":instrument["sector"],"price":price,
             "move":round(100*(price-first)/first,3), **conf, **features,
             "atr":avg_range(bars[-14:]), "order_block":zone,"alerts_count":0}
        row["specialist"]=finding(row,time)
        # Rounded output only; calculations above use original precision.
        row.update(vwap=rounded(row["vwap"],4),buy_pct=rounded(row["buy_pct"],4),
                   book_imbalance=rounded(row["book_imbalance"],4))
        candidates.append(row)
    feature_strength(candidates)
    for row in candidates: row["atr"]=rounded(row["atr"],4)
    candidates.sort(key=lambda r:(-abs(r["score"]),-r["strength"],-abs(r["move"]),r["symbol"]))
    breadth={s:sum(r["side"]==s.upper() for r in candidates) for s in ("bull","bear","flat")}
    breadth["total"]=len(candidates)
    sectors=[]
    for name in sorted({r["sector"] for r in candidates}):
        group=[r for r in candidates if r["sector"]==name]
        sectors.append({"name":name,"move":round(sum(r["move"] for r in group)/len(group),3),
                        **{s:sum(r["side"]==s.upper() for r in group) for s in ("bull","bear","flat")},
                        "count":len(group)})
    return {"index":index,"time":time,"breadth":breadth,"candidates":candidates,"sectors":sectors}


def alert_outcome(alert,bars):
    """Signed return after an alert, using post-alert completed candles only."""
    i=alert["index"]; end=len(bars)-1
    if end<i: raise ValueError("Alert cannot exist at future observation")
    entry=alert["price"]; sign=1 if alert["side"]=="BULL" else -1
    def directional(price): return round(sign*(price/entry-1)*100,3)
    result={**alert,**{f"ret_{h}m":directional(bars[i+h//5]["close"]) if i+h//5<=end else None
                      for h in HORIZONS}}
    future=bars[i+1:]
    result["mfe_pct"]=max(0,max(directional(b["high"] if sign==1 else b["low"]) for b in future)) if future else None
    result["mae_pct"]=max(0,max(-directional(b["low"] if sign==1 else b["high"]) for b in future)) if future else None
    result["status"]="MATURED" if result["ret_60m"] is not None else "SESSION_ENDED" if end==BARS-1 else "TRACKING"
    return result


def replay_frames(universe,last=BARS-1):
    # Build alert ledger incrementally; no future frame can add an alert to an
    # earlier snapshot. Cooldown prevents repetitive strong-flow alert spam.
    alerts=[]; prev={}; last_alert={}; seen_zones=set(); counts=defaultdict(int)
    symbols={s["symbol"]:s for s in universe}
    frames=[]
    for index in range(last+1):
        frame=scan_at(universe,index)
        for row in frame["candidates"]:
            sym=row["symbol"]; side=row["side"]; ob=row["order_block"]
            strong=index>=5 and row["n"]==5 and row["agree"]>=4 and side!="FLAT"
            previous=prev.get(sym)
            fresh_flow=strong and previous!=side
            fresh_zone=(strong and ob is not None and ob["eligible"] and ob["status"] in ("IN_ZONE","RETESTED_HELD")
                        and (sym,ob["origin_index"],side) not in seen_zones)
            if (fresh_zone or fresh_flow) and index-last_alert.get(sym,-100)>=3:
                kind="ZONE_RETEST" if fresh_zone else "NEW_STRONG_FLOW"
                alert={"id":f"{sym}:{index}:{kind}", "symbol":sym,"side":side,
                       "index":index,"time":frame["time"],"price":row["price"],
                       "type":kind,"agree":row["agree"],"score":row["score"],
                       "source":SOURCE}
                alerts.append(alert); last_alert[sym]=index; counts[sym]+=1
                if fresh_zone: seen_zones.add((sym,ob["origin_index"],side))
            prev[sym]=side if strong else None
            row["alerts_count"]=counts[sym]
        completed=[alert_outcome(a,symbols[a["symbol"]]["bars"][:index+1]) for a in alerts]
        summary={"total":len(completed)}
        for h in HORIZONS:
            values=[a[f"ret_{h}m"] for a in completed if a[f"ret_{h}m"] is not None]
            summary[f"matured_{h}m"]=len(values)
            summary[f"mean_{h}m"]=round(sum(values)/len(values),3) if values else None
            summary[f"positive_{h}m"]=sum(v>0 for v in values)
        frame["edge"]=list(reversed(completed[-24:]))
        frame["edge_summary"]=summary
        frames.append(frame)
    return frames


# Private, user-imported single-symbol data. Validation is intentionally strict
# and no data is persisted or sent out. Feed authorization remains a separate step.
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class RecordedPrint(BaseModel):
    model_config=ConfigDict(extra="forbid")
    observed_at:str=Field(min_length=10,max_length=40)
    price:float=Field(ge=.01,allow_inf_nan=False)
    quantity:int=Field(gt=0,strict=True,le=1_000_000_000)
    side:Literal["BUY","SELL","UNKNOWN"]


class RecordedDepth(BaseModel):
    model_config=ConfigDict(extra="forbid")
    observed_at:str=Field(min_length=10,max_length=40)
    bid_quantity:int=Field(ge=0,strict=True,le=1_000_000_000_000)
    ask_quantity:int=Field(ge=0,strict=True,le=1_000_000_000_000)


class RecordedBar(BaseModel):
    model_config=ConfigDict(extra="forbid")
    time:str=Field(min_length=10,max_length=40) # bar close time
    open:float=Field(ge=.01,allow_inf_nan=False)
    high:float=Field(ge=.01,allow_inf_nan=False)
    low:float=Field(ge=.01,allow_inf_nan=False)
    close:float=Field(ge=.01,allow_inf_nan=False)
    volume:int=Field(ge=0,strict=True,le=100_000_000_000)
    prints:list[RecordedPrint]=Field(default_factory=list,max_length=500)
    depth:RecordedDepth|None=None


class RecordedFlowRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    symbol:str=Field(min_length=1,max_length=80,pattern=r"^[A-Za-z0-9._|-]+$")
    bars:list[RecordedBar]=Field(min_length=1,max_length=75)


def _aware(stamp):
    try:
        dt=datetime.fromisoformat(stamp)
    except (ValueError,TypeError) as exc:
        raise ValueError("Invalid observation time") from exc
    if dt.utcoffset() is None:
        raise ValueError("Observation time requires timezone")
    return dt


def recorded_research(req, *, now=None):
    """Compute a private research snapshot from validated supplied records.

    Timestamped historical input isn't described as live. Staleness is measured
    relative to the selected bar close, not wall-clock history; future records,
    crossed OHLC, gaps, duplicate clock ordering, and impossible tape volume
    are rejected. No authorized tape claim is made about client-provided data.
    """
    req=RecordedFlowRequest.model_validate(req)
    now=now or datetime.now(timezone.utc)
    bars=[b.model_dump() for b in req.bars]
    opening=bars[0]["open"]; tape=[]; prior=None; depth=None; stale_depth=False
    india=timezone(timedelta(hours=5,minutes=30)); session_date=None
    for bar in bars:
        end=_aware(bar["time"])
        start=end-timedelta(minutes=5)
        ist=end.astimezone(india)
        if session_date is None: session_date=ist.date()
        minute=ist.hour*60+ist.minute
        if prior is None and minute!=9*60+20:
            raise ValueError("Recorded session prefix must begin with 09:20 IST close")
        if ist.date()!=session_date or not 9*60+20<=minute<=15*60+30 or ist.minute%5 or ist.second or ist.microsecond:
            raise ValueError("Use one standard NSE session of completed five-minute bars in IST")
        if end>now: raise ValueError("Bar closes in the future")
        if prior is not None and (end-prior).total_seconds()!=300:
            raise ValueError("Recorded bars must be contiguous and ordered")
        if not bar["low"]<=min(bar["open"],bar["close"])<=max(bar["open"],bar["close"])<=bar["high"]:
            raise ValueError("Impossible recorded OHLC")
        seen_qty=0; last_print=None
        for trade in bar["prints"]:
            observed=_aware(trade["observed_at"])
            if not start<observed<=end or (last_print is not None and observed<last_print):
                raise ValueError("Print outside its closed observation or out of order")
            last_print=observed
            if not bar["low"]<=trade["price"]<=bar["high"]:
                raise ValueError("Print price outside supplied bar")
            seen_qty+=trade["quantity"]
            tape.append(trade)
        if seen_qty>bar["volume"]: raise ValueError("Print quantity exceeds bar volume")
        depth=bar["depth"]; stale_depth=False
        if depth is not None:
            observed=_aware(depth["observed_at"])
            if observed>end: raise ValueError("Depth occurs after bar close")
            stale_depth=(end-observed).total_seconds()>30
            if stale_depth: depth=None
        prior=end
    features=aggregate_tape(opening,sum(b["volume"] for b in bars),tape,depth)
    price=bars[-1]["close"]; time=bars[-1]["time"]
    conf=evaluate_confluence(price,**{k:features[k] for k in (*FEATURE_KEYS,"volume")})
    source="User-supplied recorded tape and depth; provenance unverified"
    caveat="Not verified exchange evidence, executable liquidity, confidence or realized results."
    row={"symbol":req.symbol,"price":price,"move":rounded(100*(price-opening)/opening),
         **features,**conf,"order_block":order_block(bars,conf["side"],features["vwap"])}
    row["specialist"]=finding(row,time,source,caveat)
    return {"mode":"RECORDED_ORDERFLOW_RESEARCH","time":time,"source":source,
            "live_feed":False,"broker_orders":False,"llm_active":False,"trade_authority":"NONE",
            "depth_status":"STALE" if stale_depth else "MISSING" if depth is None else "EMPTY" if features["book_imbalance"] is None else "OBSERVED",
            "candidate":row}


@lru_cache(maxsize=1)
def orderflow_demo():
    universe=synthetic_universe()
    return {"schema":1,"mode":MODE,"source":SOURCE,"live_feed":False,
            "broker_orders":False,"llm_active":False,"trade_authority":"NONE",
            "universe":universe,"frames":replay_frames(universe),
            "methodology":{"horizons_minutes":list(HORIZONS),"bar_minutes":5,
                           "profile":"Synthetic discrete trade prices grouped into fixed price bins; no real exchange depth",
                           "outcomes":"Directional price move without execution, costs or actual ROI",
                           "risk":"ABSTAIN — no authenticated exchange tape, options chain/contract, lot size, fees or risk authorization."}}


def export():
    target=Path(__file__).resolve().parents[1]/"ui/public/orderflow.json.gz"
    raw=json.dumps(orderflow_demo(),separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    target.write_bytes(gzip.compress(raw,mtime=0))
    print(target.name,target.stat().st_size,"bytes")


if __name__=="__main__":
    export()
