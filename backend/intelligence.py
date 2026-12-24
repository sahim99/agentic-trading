"""Original, synthetic point-in-time market research. This is not a trading signal."""
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import json
import gzip
import math
from pathlib import Path
import random

SECTORS = ("Banking", "Technology", "Auto", "Healthcare", "Energy", "Industrials")
STAGES = ("Scanner", "Sector", "Liquidity", "Chart", "Research", "Risk")
BARS = 75
BASE = datetime(2026, 1, 5, 9, 15, tzinfo=timezone(timedelta(hours=5, minutes=30)))

def _r(x, places=2):
    return round(x, places)

def synthetic_universe():
    """Reproducible completed bars; IDs intentionally do not name traded securities."""
    rng = random.Random(106)
    universe = []
    for sid, sector in enumerate(SECTORS):
        for j in range(4):
            name = f"DEMO-{sector[:3].upper()}-{j+1:02d}"
            initial = 120 + sid * 41 + j * 16
            last = float(initial)
            oi = 10000 + 1000 * sid + j * 900
            bars = []
            for i in range(BARS):
                # Changing sector regimes plus idiosyncratic fluctuations, not real markets.
                rotation = math.sin(i / 13 + sid * 0.98) * .0018
                trend = (j - 1.5) * .00032 + rotation
                opening = last
                close = max(1, opening * (1 + trend + rng.uniform(-.0017, .0017)))
                high = max(opening, close) * (1 + rng.uniform(.0001, .0011))
                low = min(opening, close) * (1 - rng.uniform(.0001, .0011))
                volume = int(900 + rng.random() * 14000 + 2600 * abs(math.sin(i/11+sid)))
                spread = max(.02, close * (.0011 if (sid+j+i//13)%4 else .009))
                oi = max(1, oi + rng.randint(-180, 250))
                bars.append({"time": (BASE+timedelta(minutes=(i+1)*5)).isoformat(),
                             "open": _r(opening), "high": _r(high), "low": _r(low),
                             "close": _r(close), "volume": volume, "oi": oi,
                             "bid": _r(close-spread/2), "ask": _r(close+spread/2)})
                last = close
            universe.append({"symbol": name, "sector": sector, "bars": bars})
    return universe

def validate_prefix(universe, index):
    if not universe or index < 0 or not isinstance(index, int):
        raise ValueError("Invalid replay index or empty universe")
    if len({s["symbol"] for s in universe}) != len(universe):
        raise ValueError("Duplicate symbols")
    expected_time = None
    for s in universe:
        if len(s["bars"]) <= index:
            raise ValueError("Missing completed bar")
        prior = None
        for b in s["bars"][:index+1]:
            t = datetime.fromisoformat(b["time"])
            if t.tzinfo is None or (prior is not None and t <= prior):
                raise ValueError("Unordered or timezone-free bar")
            prior = t
            numbers = [b[k] for k in ("open","high","low","close","bid","ask","volume","oi")]
            if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and v > 0 for v in numbers):
                raise ValueError("Invalid numeric data")
            if not (b["low"] <= min(b["open"], b["close"]) <= max(b["open"], b["close"]) <= b["high"] and b["bid"] <= b["ask"]):
                raise ValueError("Invalid OHLC or crossed quote")
        if expected_time is None:
            expected_time = s["bars"][index]["time"]
        if expected_time != s["bars"][index]["time"]:
            raise ValueError("Inconsistent snapshot times")
    return expected_time

def scan_at(universe, index):
    """Every feature uses completed prefix [0,index]; result must ignore future changes."""
    timestamp = validate_prefix(universe, index)
    observations = []
    for s in universe:
        bs = s["bars"][:index+1]
        b = bs[-1]
        move = 100*(b["close"]/bs[0]["open"]-1)
        recent = bs[max(0,len(bs)-6):]
        momentum = 100*(b["close"]/recent[0]["open"]-1)
        avg_range = sum(100*(x["high"]-x["low"])/x["open"] for x in recent)/len(recent)
        # Own heuristic: short-horizon momentum divided by range, moderated by liquidity.
        spread = 100*(b["ask"]-b["bid"])/((b["ask"]+b["bid"])/2)
        avg_vol = sum(x["volume"] for x in recent[:-1])/max(1,len(recent)-1) if len(recent)>1 else b["volume"]
        rel_vol = b["volume"]/avg_vol
        strength = abs(momentum)/max(avg_range,.05)
        score = min(10, strength)*min(1.5, rel_vol)/(1+2*spread)
        vwap = sum(((x["high"]+x["low"]+x["close"])/3)*x["volume"] for x in bs)/sum(x["volume"] for x in bs)
        zone = [min(x["low"] for x in recent), max(x["high"] for x in recent)]
        oi_change = 100*(b["oi"]/bs[0]["oi"]-1)
        observations.append({"symbol":s["symbol"], "sector":s["sector"], "price":b["close"], "move":_r(move),
          "momentum":_r(momentum), "score":_r(score,3), "spread":_r(spread,3),"rel_volume":_r(rel_vol),
          "vwap":_r(vwap), "zone":zone, "oi_change":_r(oi_change), "direction":"Up" if move>.00001 else "Down" if move<-.00001 else "Flat",
          "volume":b["volume"],"bid":b["bid"],"ask":b["ask"]})
    breadth = {"up":sum(v["direction"]=="Up" for v in observations),"down":sum(v["direction"]=="Down" for v in observations),
               "flat":sum(v["direction"]=="Flat" for v in observations),"total":len(observations)}
    sectors = []
    for sec in sorted({s["sector"] for s in observations}):
        group = [v for v in observations if v["sector"]==sec]
        sectors.append({"name":sec,"move":_r(sum(v["move"] for v in group)/len(group)),
                        "up":sum(v["direction"]=="Up" for v in group),"count":len(group)})
    by_sector={s["name"]:s for s in sectors}
    for v in observations:
        sec=by_sector[v["sector"]]
        aligned=(sec["move"]>0 and v["direction"]=="Up") or (sec["move"]<0 and v["direction"]=="Down")
        enough=index>=5
        wide=v["spread"]>.45
        status="Await history" if not enough else "Filtered" if wide else "Observe" if not aligned else "Screened"
        explanation=("Need six completed bars" if not enough else
                     "Spread exceeds illustrative 0.45% screen" if wide else
                     "Sector direction differs from symbol" if not aligned else
                     "Directional context aligns; independent research only")
        events=[
            ("Scanner","MEASURED",f"Six-bar momentum {v['momentum']:+.2f}%; screening rank {v['score']:.3f}."),
            ("Sector","MEASURED",f"{sec['name']} average {sec['move']:+.2f}%; {sec['up']}/{sec['count']} advancing."),
            ("Liquidity","CAUTION" if wide else "MEASURED",f"Bid {v['bid']:.2f}, ask {v['ask']:.2f}; spread {v['spread']:.3f}%; OI Δ {v['oi_change']:+.2f}% (synthetic)."),
            ("Chart","MEASURED",f"Approx. session VWAP {v['vwap']:.2f}; trailing six-bar range {v['zone'][0]:.2f}–{v['zone'][1]:.2f}."),
            ("Research","DETERMINISTIC",explanation+"; no LLM was called."),
            ("Risk","ABSTAIN","No validated derivative contract/lot, fill-depth or costs; this scanner cannot create an order.")
        ]
        v.update(status=status,reason=explanation,events=[{"id":f"{index}:{v['symbol']}:{i}","stage":stage,"state":state,"reason":reason,"time":timestamp,"ordinal":i} for i,(stage,state,reason) in enumerate(events)])
    observations.sort(key=lambda v:(-v["score"],v["symbol"]))
    return {"index":index,"time":timestamp,"breadth":breadth,"sectors":sectors,"candidates":observations}

@lru_cache(maxsize=1)
def intelligence_demo():
    universe=synthetic_universe()
    return {"schema":1, "mode":"SYNTHETIC_MARKET_REPLAY","source":"Deterministic synthetic engineering fixtures, not real market history",
            "live_feed":False,"broker_orders":False,"llm_active":False,"capital_reference":5000,
            "stages":list(STAGES),"universe":universe,
            "frames":[scan_at(universe,i) for i in range(BARS)]}

def export():
    dest=Path(__file__).resolve().parents[1]/"ui/public/intelligence.json.gz"
    payload=json.dumps(intelligence_demo(),separators=(",",":"),ensure_ascii=False).encode("utf-8")
    dest.write_bytes(gzip.compress(payload,mtime=0))
    print(dest.name, dest.stat().st_size, "bytes")
if __name__ == "__main__": export()
