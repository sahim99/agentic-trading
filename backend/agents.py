"""Typed, deterministic specialists; evidence is computed from observations, not invented by an LLM."""
from dataclasses import dataclass
from decimal import Decimal as D
@dataclass(frozen=True)
class Opinion:
    decision:str
    evidence:str
    value:D
def technical_agent(history):
    """Only past and current observations; no future row passed to this specialist."""
    trend=(history[-1].close-history[0].close)/history[0].close
    label="UP" if trend>D(".015") else "DOWN" if trend<D("-.015") else "FLAT"
    return Opinion(label,f"Trailing 4-observation move: {float(trend)*100:.2f}%.",trend)
def liquidity_agent(tick,limit):
    spread=(tick.ask-tick.bid)/tick.close
    return Opinion("PASS" if spread<=limit else "REJECT",f"Observed bid/ask spread: {float(spread)*100:.2f}%.",spread)
def entry_gate(*,cash,minimum,cap,spread,spread_limit,halted):
    if halted:return "Drawdown gate halted new entries."
    if spread>spread_limit:return "Spread exceeds limit."
    if minimum>min(cash,cap):return "One full lot exceeds available cash or exposure limit."
    return None
def exit_reviewer(*,index,terminal_index,halted,trend,entry_index):
    return index>=terminal_index-1 or halted or trend<D("-.012") or index-entry_index>=6
