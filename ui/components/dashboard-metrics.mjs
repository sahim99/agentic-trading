export function snapshotFor(run,portfolio,scope,idx,pi){
 const multi=scope==="parallel";
 const ledger=multi?portfolio:run;
 if(!ledger)return null;
 const i=multi?pi:idx,curve=(multi?ledger.timeline:ledger.curve).slice(0,i+1);
 const current=curve.at(-1);
 if(!current)return null;
 const runs=multi?ledger.runs:[ledger],closed=[],fills=[],events=[];
 for(const r of runs){
   closed.push(...r.closed.filter(x=>x.exit_index<=i).map(x=>({...x,symbol:r.symbol})));
   fills.push(...r.fills.filter(x=>x.index<=i).map(x=>({...x,symbol:r.symbol})));
   events.push(...r.events.filter(x=>x.index<=i).map(x=>({...x,symbol:r.symbol})));
 }
 closed.sort((a,b)=>a.exit_index-b.exit_index);fills.sort((a,b)=>a.index-b.index);events.sort((a,b)=>a.index-b.index);
 let peak=0,drawdown=0;
 for(const row of curve){peak=Math.max(peak,row.equity);if(peak>0)drawdown=Math.max(drawdown,(peak-row.equity)/peak*100);}
 const wins=closed.filter(t=>t.pnl>0).length,losses=closed.filter(t=>t.pnl<0).length,profit=closed.reduce((a,t)=>a+Math.max(t.pnl,0),0),loss=closed.reduce((a,t)=>a+Math.max(-t.pnl,0),0),realized=closed.reduce((a,t)=>a+t.pnl,0);
 const cash=current.cash,equity=current.equity,capital=ledger.capital,net=equity-capital;
 const raw=multi?current.positions.map((p,j)=>({...p,allocation:ledger.allocations[j]})):[{symbol:ledger.symbol,qty:current.open_qty,price:current.price,cash,equity,allocation:capital}];
 const positions=raw.map(p=>{const entry=p.qty>0?fills.filter(f=>f.symbol===p.symbol&&f.side==="BUY").at(-1):null;return {...p,entry:entry?.price??null,openPnl:entry?p.equity-p.cash-entry.price*p.qty-entry.fee:null}});
 return {scope,source:ledger.source,capital,equity,cash,net,roi:100*net/capital,drawdown,closed:closed.length,tradeCount:fills.filter(f=>f.side==="BUY").length,wins,losses,winRate:closed.length?100*wins/closed.length:null,profitFactor:loss?profit/loss:null,profit,loss,realized,fees:fills.reduce((a,v)=>a+v.fee,0),rejects:events.filter(e=>e.agent==="Risk gate"&&e.decision==="REJECT").length,active:positions.filter(p=>p.qty>0).length,positions,events,lastEvent:events.at(-1),lastRisk:events.filter(e=>e.agent==="Risk gate").at(-1),curve,time:current.time,index:i+1,total:(multi?ledger.timeline:ledger.curve).length,halted:multi?runs.some(r=>r.curve[i]?.halted):current.halted,recent:closed.slice(-3).reverse(),fills:fills.length};
}
const money=v=>new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(v);
const percentage=v=>v==null?"not available":v.toFixed(2)+"%";
export function answerDashboard(question,s,market,agent){
 const q=String(question).toLowerCase().trim();
 if(!q)return "Ask about paper equity, profit, positions, risk, market breadth or agents.";
 if(/\b(should i buy|should i sell|what should i trade|make me money|recommend a trade|give me a trade)\b/.test(q)||/^(?:(?:jarvis|please|can you|could you|i want you to)\s+)*(?:buy|sell|execute|place|submit|open|close|cancel)\b/.test(q))return "I cannot place or recommend trades. I can explain the recorded paper research and risk evidence.";
 if(!s)return "The selected paper replay is still loading. Please try again.";
 const scope=s.scope==="parallel"?"parallel portfolio":"single-contract replay";
 const time=new Intl.DateTimeFormat("en-IN",{timeZone:"Asia/Kolkata",hour:"2-digit",minute:"2-digit",hour12:true}).format(new Date(s.time));
 const context=`At observation ${s.index} of ${s.total}, ${time} IST, in the ${scope}: `;
 if(/\b(live|realtime|real.time|broker|api|llm|model)\b/.test(q))return "The public workspace is synthetic paper replay, not a live market feed. The voice assistant answers from the displayed data using deterministic rules; no live LLM or broker order is enabled.";
 if(/\b(agent|orchestrator|scanner|research|liquidity|chart|sector)\b/.test(q)&&!/\b(market breadth|market trend|sector performance)\b/.test(q)){
  return agent?`Market replay specialist ${agent.stage}: ${agent.state}. ${agent.reason} The evidence is synthetic and not a live model call.`:context+(s.lastEvent?`${s.lastEvent.agent} recorded ${s.lastEvent.decision}. ${s.lastEvent.reason}`:"No paper agent decision recorded yet.");
 }
 if(/\b(market|breadth|sector|bullish|bearish|advancing|declining)\b/.test(q))return market?`In the separate synthetic market snapshot, ${market.breadth.up} instruments are advancing, ${market.breadth.down} declining, and ${market.breadth.flat} unchanged out of ${market.breadth.total}. This is price movement, not institutional capital flow.`:"No completed market snapshot is available.";
 if(/\b(position|positions|exposure|holding|holdings)\b/.test(q)){const p=s.positions.filter(v=>v.qty>0);return context+(p.length?p.map(v=>`${v.symbol}, ${v.qty} units, observed quote ${money(v.price)}`).join("; "):"No open paper positions.")+" No real holdings.";}
 if(/\b(risk|drawdown|reject|rejected|halt|safety)\b/.test(q))return context+`Maximum drawdown ${percentage(s.drawdown)}; ${s.rejects} rejected entries. ${s.halted?"A paper sleeve is halted. ":""}${s.lastRisk?s.lastRisk.reason:"No risk-gate event recorded so far."}`;
 if(/\b(win|wins|losses|accuracy|factor|success|closed|trades|trade count)\b/.test(q))return context+`${s.tradeCount} total paper trades: ${s.active} open and ${s.closed} closed, ${s.wins} winners, ${s.losses} losers, win rate ${percentage(s.winRate)}. Profit factor ${s.profitFactor==null?"not defined without losses":s.profitFactor.toFixed(2)}. Win rate is not predictive accuracy.`;
 if(/\b(fee|fees|cost|costs|charges)\b/.test(q))return context+`Simulated fees so far are ${money(s.fees)}. They are assumptions, not actual statutory costs.`;
 if(/\b(profit|pnl|p&l|p\s+and\s+l|return|roi|loss|earned|gain|performance)\b/.test(q))return context+`Marked net P and L is ${money(s.net)}, return ${percentage(s.roi)}, and realized closed-trade P and L is ${money(s.realized)}. These are paper results.`;
 if(/\b(balance|cash|capital|equity|wallet|money|summary|status|dashboard|how are we|report)\b/.test(q))return context+`Paper equity ${money(s.equity)}, available virtual cash ${money(s.cash)}, net P and L ${money(s.net)}, ${s.tradeCount} total paper trades: ${s.active} open and ${s.closed} closed.`;
 return "I can report the current paper wallet, P and L, win rate, open positions, fees, risk and selected agent or market snapshot. Ask one of those questions; I do not predict prices or place orders.";
}
