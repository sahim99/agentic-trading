"""Read-only point-in-time evidence retrieval. No network or broker orders."""
from dataclasses import dataclass
from datetime import datetime
import re,math
from collections import Counter
@dataclass(frozen=True)
class Document:
    id:str
    text:str
    observed_at:str
    source:str
    permitted:bool
def tokens(t):return re.findall(r"[a-z0-9]+",t.lower())
def retrieve(query,documents,as_of,k=3):
    """Small lexical ranking; unknown/unlicensed/future documents cannot become context."""
    cutoff=datetime.fromisoformat(as_of)
    if cutoff.tzinfo is None:raise ValueError("as_of must be timezone-aware")
    q=set(tokens(query));out=[]
    for d in documents:
        try:dtime=datetime.fromisoformat(d.observed_at)
        except ValueError:continue
        if not d.permitted or dtime.tzinfo is None or dtime>cutoff:continue
        words=Counter(tokens(d.text));score=sum(words[x]/(words[x]+1) for x in q if words[x])
        if score>0:out.append((score,d))
    out.sort(key=lambda x:(-x[0],x[1].id))
    return [{"evidence_id":d.id,"source":d.source,"observed_at":d.observed_at,"text":d.text,"relevance_score":round(s,4)} for s,d in out[:max(0,min(k,10))]]
def demo_context(as_of):
    # Original methodology notes (not real market news, not trading recommendations).
    return [
      Document("note-quote","Spread and bid ask quote observations describe liquidity; available depth is absent, so fill quality is unverified.",as_of,"Local research methodology note",True),
      Document("note-warmup","RSI and EMA need enough past observations; an incomplete warmup is missing evidence rather than a prediction.",as_of,"Local research methodology note",True),
      Document("note-model","Candlestick model needs real OHLC bars and validation; quote-only inputs not sufficient for Kronos historical accuracy.",as_of,"Local research methodology note",True)]
def coverage(features):
    # Availability score only. It is neither model confidence nor calibrated probability.
    required={"bid","ask","lot","spread_pct","sma_5","sma_14","sma_20","simple_rsi_14","realized_log_vol_14","candlestick_pattern","atr","volume","greeks","kronos_forecast","finbert_sentiment"}
    known={e.id for e in features if e.id in required and e.value is not None}
    return {"kind":"DATA_AVAILABILITY_NOT_PROBABILITY","available":len(known),"required":len(required),"coverage_pct":round(100*len(known)/len(required),1),"missing":sorted(required-known),"calibrated_win_probability":None}
def similar_windows(ticks,index,lookback=5,horizon=3,k=3):
    """Retrieve prior, non-overlapping completed observation windows, never future labels."""
    if index<lookback-1:return []
    q0=index-lookback+1
    q=float(ticks[index].close/ticks[q0].close-1)
    qs=float((ticks[index].ask-ticks[index].bid)/ticks[index].close)
    choices=[]
    # End of the retrieved outcome must be strictly before start of current feature window.
    for j in range(lookback-1,q0-horizon):
        end=j+horizon
        if end>=q0:continue
        feature=float(ticks[j].close/ticks[j-lookback+1].close-1)
        spread=float((ticks[j].ask-ticks[j].bid)/ticks[j].close)
        realized=float(ticks[end].close/ticks[j].close-1)
        distance=abs(feature-q)+abs(spread-qs)
        choices.append((distance,j,end,feature,realized))
    choices.sort(key=lambda c:(c[0],c[1]))
    selected=[];occupied=set()
    for distance,j,end,previous,realized in choices:
        window=set(range(j-lookback+1,end+1))
        if occupied & window:continue
        occupied|=window
        selected.append({"evidence_id":"past-window-"+str(j),"source":"Earlier observations in the same supplied CSV (not independent market evidence)","observed_at":ticks[end].time.isoformat(),"anchor_index":j,"outcome_index":end,"text":f"Prior trailing quote change {previous*100:.3f}%; subsequent completed {horizon}-observation price change {realized*100:.3f}%. Descriptive observation only; excludes execution costs and cannot establish prediction accuracy.","relevance_distance":round(distance,8)})
        if len(selected)>=k:break
    return selected
