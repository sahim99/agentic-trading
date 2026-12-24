"use client";
import {useEffect,useMemo,useState} from "react";
import Link from "next/link";
import WorkspaceNav from "./workspace-nav";
import {loadOrderflow} from "./orderflow-fixture";
import "./orderflow-terminal.css";

const C={BULL:"#41d7ad",BEAR:"#ee8294",FLAT:"#94a8bd",NEUTRAL:"#94a8bd",MISSING:"#64748b"};
const color=s=>C[s]||C.FLAT;
const num=(v,d=2)=>v==null||!Number.isFinite(v)?"—":Number(v).toLocaleString("en-IN",{minimumFractionDigits:d,maximumFractionDigits:d});
const signed=(v,d=2)=>v==null||!Number.isFinite(v)?"—":(v>0?"+":"")+num(v,d);
const pc=v=>v==null||!Number.isFinite(v)?"—":signed(v)+"%";
const compact=v=>v==null||!Number.isFinite(v)?"—":new Intl.NumberFormat("en-IN",{notation:"compact",maximumFractionDigits:1}).format(v);
const clock=t=>new Intl.DateTimeFormat("en-IN",{timeZone:"Asia/Kolkata",hour:"2-digit",minute:"2-digit",hour12:false}).format(new Date(t));
const date=t=>new Intl.DateTimeFormat("en-IN",{timeZone:"Asia/Kolkata",day:"2-digit",month:"short",year:"numeric"}).format(new Date(t));
const short=s=>s.replace("DEMO-","");
const signclass=v=>v>0?"of-positive":v<0?"of-negative":"";
const sideName=s=>s==="BULL"?"Bullish":s==="BEAR"?"Bearish":"Neutral";
function Side({side}){return <span className="of-side" style={{"--side":color(side)}}><i/>{sideName(side)}</span>}
function Panel({title,eyebrow,extra,children,cls=""}){return <section className={"of-panel "+cls}><header className="of-panel-head"><div><small>{eyebrow}</small><h2>{title}</h2></div>{extra}</header>{children}</section>}
function Spark({values,side}){
 const min=Math.min(...values),max=Math.max(...values),delta=Math.max(max-min,.00001);
 return <svg viewBox="0 0 76 28" className="of-spark" aria-hidden="true"><polyline fill="none" stroke={color(side)} strokeWidth="1.6" vectorEffect="non-scaling-stroke" points={values.map((v,i)=>`${2+72*i/Math.max(1,values.length-1)},${25-(v-min)/delta*22}`).join(" ")}/></svg>
}
function FlowGraph({frames,index,candidates,selected,pick,sectors}){
 const W=780,H=420,L=55,T=27,B=H-38,P=570,R=675,prefix=frames.slice(0,index+1);
 const hist=Object.fromEntries(candidates.map(c=>[c.symbol,prefix.map(f=>f.candidates.find(x=>x.symbol===c.symbol)?.move??0)]));
 const values=Object.values(hist).flat();
 const bound=Math.max(.5,Math.ceil(Math.max(...values.map(Math.abs))/.5)*.5);
 const x=i=>L+(P-L)*i/Math.max(1,index),y=v=>T+(bound-v)/(2*bound)*(B-T);
 const ordered=[...candidates].sort((a,b)=>b.score-a.score||b.strength-a.strength||a.symbol.localeCompare(b.symbol));
 const row=i=>T+(B-T)*(i+.5)/Math.max(1,ordered.length);
 const ticks=[...new Set([0,Math.floor(index/2),index])];
 return <div className="of-flow-graph">
 <div className="of-chart-caption"><span><i style={{background:C.BULL}}/>Bullish</span><span><i style={{background:C.BEAR}}/>Bearish</span><span><i style={{background:C.FLAT}}/>Neutral</span><span>Rank: signed confluence</span></div>
 <p className="of-chart-hint" id="of-flow-hint">Swipe horizontally to inspect the full trajectory and rank ladder. The candidate list below gives the same ranked symbols.</p>
 <div className="of-chart-scroll" tabIndex={0} role="region" aria-label="Scrollable instrument flow chart" aria-describedby="of-flow-hint"><svg viewBox={`0 0 ${W} ${H}`} className="of-network" role="group" aria-label="Synthetic symbol trajectories ranked by current order-flow confluence">
 <defs><linearGradient id="of-bg" x1="0" x2="0" y1="0" y2="1"><stop stopColor="#12382c" stopOpacity=".34"/><stop offset=".5" stopColor="#081522" stopOpacity=".15"/><stop offset="1" stopColor="#431d2d" stopOpacity=".3"/></linearGradient></defs>
 <rect x={L} y={T} width={P-L} height={B-T} fill="url(#of-bg)"/>
 {[-bound,-bound/2,0,bound/2,bound].map(v=><g key={v}><line x1={L} x2={P} y1={y(v)} y2={y(v)} stroke={v===0?"#52677c":"#243449"} strokeDasharray={v===0?"":"3 5"}/><text x={L-9} y={y(v)+4} fill="#91a9bd" textAnchor="end" fontSize="11">{signed(v,1)}%</text></g>)}
 {ticks.map(i=><g key={i}><line x1={x(i)} x2={x(i)} y1={T} y2={B} stroke="#25374b" strokeDasharray="3 6"/><text x={x(i)} y={H-15} fill="#9fb4c5" textAnchor={i===0?"start":i===index?"end":"middle"} fontSize="10">{clock(prefix[i].time)}</text></g>)}
 <text x={R+8} y="18" fill="#9fb4c5" fontSize="10" fontWeight="700">SCORE</text>
 <text x={L} y="14" fill="#9fb4c5" fontSize="10" fontWeight="700">SESSION PRICE CHANGE</text>
 <path d={`M${P},${T}V${B}`} stroke="#70a6bb" strokeOpacity=".58"/>
 {ordered.map((c,i)=>{const h=hist[c.symbol],col=color(c.side),yes=c.symbol===selected?.symbol,ry=row(i);
 const d=h.map((v,j)=>(j?"L":"M")+x(j)+","+y(v)).join(" ");
 return <g key={c.symbol} className={"of-trace "+(yes?"of-trace-on":"")} opacity={yes?1:.62} tabIndex={0} role="button" aria-pressed={yes} aria-label={c.symbol+" "+sideName(c.side)+" score "+c.score} onClick={()=>pick(c.symbol)} onKeyDown={e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();pick(c.symbol)}}}>
 <path d={d} stroke={col} strokeWidth={yes?6:2.6} opacity=".15" fill="none"/>
 <path d={d} stroke={col} strokeWidth={yes?2.5:1.2} fill="none"/>
 <path d={`M${P},${y(h.at(-1))} C${P+31},${y(h.at(-1))} ${R-30},${ry} ${R},${ry}`} stroke={col} strokeWidth={yes?2.3:1.05} fill="none"/>
 <circle cx={P} cy={y(h.at(-1))} r={yes?4:1.9} fill={col}/>
 <rect x={R-3} y={ry-2} width={6} height={4} rx="2" fill={col}/>
 <rect x={R-6} y={ry-6} width="106" height="12" fill="transparent"/>
 <text x={R+8} y={ry+3.3} fontSize="9.5" fontWeight={yes?750:500} fill={yes?"#f4faff":col}>{short(c.symbol)}</text><text textAnchor="end" x={W-5} y={ry+3.3} fontSize="10" fill={col}>{signed(c.score,0)}</text><title>{c.symbol} · {pc(c.move)} · {signed(c.score,0)} confluence</title>
 </g>})}
 </svg></div>
 <div className="of-chart-caption of-chart-foot"><span>Lines = completed-bar price trajectory; terminal color = current flow direction.</span><span>Current replay only · {clock(prefix.at(-1).time)} IST</span></div>
 </div>
}
function CandidateTile({candidate:c,bars,index,selected,onClick}){
 const moves=bars.slice(Math.max(0,index-16),index+1).map(b=>b.close);
 return <button className={"of-tile "+(selected?"of-tile-active":"")} onClick={onClick} aria-pressed={selected} style={{"--side":color(c.side)}}><div><b>{short(c.symbol)}</b><small>{c.sector}</small></div><Spark values={moves} side={c.side}/><div className="of-tile-price"><strong>{pc(c.move)}</strong><small>{signed(c.score,0)}/5</small></div><div className="of-tile-bottom"><span className="of-mini-level">{c.signals.map(s=><i key={s.key} style={{background:color(s.state)}}/>)}</span><span>{c.order_block?c.order_block.status.replaceAll("_"," "):"NO BLOCK"}</span></div></button>
}
function SignalGrid({candidate:c}){
 const fmt=s=>s.value==null?"Unavailable":s.key.includes("pct")||s.key.includes("imbalance")?num(s.value,1)+"%":s.key.includes("cvd")?signed(s.value,0):num(s.value);
 return <div className="of-signals">{c.signals.map(s=><div key={s.key} className="of-signal" style={{"--signal":color(s.state)}}><small>{s.label}</small><strong>{fmt(s)}</strong><span>{s.state==="BULL"?"▲ Bull":s.state==="BEAR"?"▼ Bear":s.state==="MISSING"?"— Missing":"• Neutral"}</span></div>)}</div>
}
function SetupChart({bars,index,candidate:c}){
 const visible=bars.slice(Math.max(0,index-46),index+1),W=720,H=275,L=58,R=W-15,T=18,B=H-52,V=H-29;
 const block=c.order_block,blockActive=block&&block.status!=="MITIGATED";
 const prices=visible.flatMap(b=>[b.low,b.high]);if(blockActive)prices.push(block.bottom,block.top);if(c.vwap!=null)prices.push(c.vwap);if(c.poc!=null)prices.push(c.poc);
 const min=Math.min(...prices),max=Math.max(...prices),pad=Math.max(.01,(max-min)*.11),lo=min-pad,hi=max+pad;
 const y=p=>B-(p-lo)/(hi-lo)*(B-T),dx=(R-L)/Math.max(1,visible.length),x=i=>L+(i+.5)*dx,maxVol=Math.max(...visible.map(b=>b.volume));
 const blockX=blockActive?Math.max(0,block.break_index-(index-visible.length+1)):0;
 return <div className="of-candle-wrap">
 <p className="of-chart-hint" id="of-candle-hint">Swipe horizontally for full candle, price and volume detail.</p><div className="of-chart-scroll" tabIndex={0} role="region" aria-label="Scrollable completed candle chart" aria-describedby="of-candle-hint"><svg className="of-candle" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={c.symbol+" synthetic completed candlesticks, volume, order block, VWAP and point of control"}>
 {[0,.25,.5,.75,1].map(t=>{const p=lo+(hi-lo)*t;return <g key={t}><line x1={L} x2={R} y1={y(p)} y2={y(p)} stroke="#233447" strokeDasharray="3 5"/><text x={L-7} y={y(p)+4} fill="#9db0c1" fontSize="10" textAnchor="end">{num(p)}</text></g>})}
 {blockActive&&<g><rect x={L+blockX*dx} y={y(block.top)} width={Math.max(dx,R-L-blockX*dx)} height={Math.max(1,y(block.bottom)-y(block.top))} fill={color(block.side)} fillOpacity=".12" stroke={color(block.side)} strokeDasharray="4 4"/><text x={L+blockX*dx+4} y={Math.max(11,y(block.top)-4)} fill={color(block.side)} fontSize="9">ORDER BLOCK</text></g>}
 {visible.map((b,i)=>{const cc=b.close>=b.open?C.BULL:C.BEAR,w=Math.max(2,Math.min(11,dx*.72));return <g key={b.time}><line x1={x(i)} x2={x(i)} y1={y(b.high)} y2={y(b.low)} stroke={cc}/><rect x={x(i)-w/2} width={w} y={Math.min(y(b.open),y(b.close))} height={Math.max(1.3,Math.abs(y(b.open)-y(b.close)))} fill={cc}/><rect x={x(i)-w/2} width={w} y={V-b.volume/maxVol*18} height={b.volume/maxVol*18} fill={cc} opacity=".72"/></g>})}
 {[[c.vwap,"#e8bc6c","VWAP"],[c.poc,"#7da9f4","POC"]].map(([p,col,label])=>p!=null&&<g key={label}><line x1={L} x2={R} y1={y(p)} y2={y(p)} stroke={col} strokeWidth="1.2" strokeDasharray="6 4"/><text x={R-2} y={y(p)-4} textAnchor="end" fill={col} fontSize="9">{label} {num(p)}</text></g>)}
 {[...new Set([0,Math.floor(visible.length/2),visible.length-1])].map(i=><text x={x(i)} y={H-8} fill="#a1b4c7" textAnchor={i===0?"start":i===visible.length-1?"end":"middle"} fontSize="10" key={i}>{clock(visible[i].time)}</text>)}
 </svg></div><div className="of-chart-caption"><span><i style={{background:"#e8bc6c"}}/>VWAP</span><span><i style={{background:"#7da9f4"}}/>POC</span><span><i style={{background:"#60c9c5"}}/>Active block zone</span><span>Completed 5m bars only</span></div></div>
}
function Profile({candidate:c}){
 const profile=[...c.profile].sort((a,b)=>b.price-a.price),max=Math.max(1,...profile.map(r=>Math.max(r.buy,r.sell)));
 return <div className="of-profile"><div className="of-profile-header"><span>BUY</span><span>PRICE</span><span>SELL</span></div><div className="of-profile-rows">{profile.map(r=><div key={r.price} className={"of-profile-row "+(r.price===c.poc?"of-poc-row":"")} title={`Price ${num(r.price)} · buy ${num(r.buy,0)} · sell ${num(r.sell,0)}`}><div><i style={{width:100*r.buy/max+"%"}}/><small>{compact(r.buy)}</small></div><b>{num(r.price)}</b><div><i style={{width:100*r.sell/max+"%"}}/><small>{compact(r.sell)}</small></div></div>)}</div><p className="of-muted">Completed synthetic tape, grouped into price buckets. Not actual exchange prints.</p></div>
}
function EdgeReport({frame,candidate,scope,setScope}){
 const rows=frame.edge.filter(r=>scope==="all"||r.symbol===candidate.symbol);
 const labels=[["ret_5m","5M"],["ret_15m","15M"],["ret_30m","30M"],["ret_60m","60M"],["mfe_pct","MFE"],["mae_pct","MAE"]];
 return <Panel eyebrow="OUTCOME RESEARCH / AS-OF" title="Alert edge report" extra={<label className="of-select"><span>Scope</span><select aria-label="Edge report scope" value={scope} onChange={e=>setScope(e.target.value)}><option value="all">All symbols</option><option value="selected">Selected symbol</option></select></label>}>
 <div className="of-edge-summary"><div><span>Observed alerts</span><b>{frame.edge_summary.total}</b></div>{[5,15,30,60].map(h=><div key={h}><span>{h}m matured</span><b>{frame.edge_summary["matured_"+h+"m"]}</b></div>)}</div>
 <div className="of-table-scroll"><table className="of-edge-table"><thead><tr><th>Instrument</th><th>Alert / IST</th><th>Side</th>{labels.map(([k,l])=><th key={k}>{l}</th>)}</tr></thead><tbody>{rows.length===0?<tr><td colSpan={9} className="of-muted">No recorded alert in this replay prefix.</td></tr>:rows.map(r=><tr key={r.id}><td><b>{short(r.symbol)}</b><small>{r.status?.replaceAll("_"," ")}</small></td><td>{clock(r.time)}<small>₹{num(r.price)}</small></td><td><Side side={r.side}/></td>{labels.map(([k])=><td key={k} className={k==="mae_pct"&&r[k]>0?"of-negative":signclass(r[k])} title={r[k]==null?"Outcome not mature at this frame":k==="mae_pct"?"Maximum adverse excursion magnitude, before costs":k==="mfe_pct"?"Maximum favorable excursion magnitude, before costs":"Directional research return, before costs"}>{r[k]==null?"—":pc(r[k])}</td>)}</tr>)}</tbody></table></div>
 <p className="of-muted">Latest {frame.edge.length} alerts as of {clock(frame.time)} IST; maturity counts cover all observed alerts. Only outcomes completed by the selected frame appear. Directional research returns exclude costs and are not filled trades, P&amp;L or proven predictive performance.</p>
 </Panel>
}
export default function OrderflowTerminal(){
 const [data,setData]=useState(null),[err,setErr]=useState(""),[index,setIndex]=useState(38),[playing,setPlaying]=useState(false),[speed,setSpeed]=useState(1),[sector,setSector]=useState("all"),[symbol,setSymbol]=useState(""),[side,setSide]=useState("all"),[view,setView]=useState("terminal"),[scope,setScope]=useState("all"),[query,setQuery]=useState("");
 useEffect(()=>{let mounted=true;loadOrderflow().then(x=>{if(mounted){setData(x);setIndex(Math.min(38,x.frames.length-1))}}).catch(e=>{if(mounted)setErr(e.message)});return()=>{mounted=false}},[]);
 useEffect(()=>{if(!playing||!data)return;const id=setInterval(()=>setIndex(i=>{if(i>=data.frames.length-1){setPlaying(false);return i}return i+1}),750/speed);return()=>clearInterval(id)},[playing,data,speed]);
 const frame=data?.frames[index];
 const filtered=useMemo(()=>frame?.candidates.filter(c=>(sector==="all"||sector===c.sector)&&(side==="all"||side===c.side)&&(!query||c.symbol.toLowerCase().includes(query.toLowerCase())))||[],[frame,sector,side,query]);
 const candidates=useMemo(()=>[...filtered].sort((a,b)=>Math.abs(b.score)-Math.abs(a.score)||b.strength-a.strength||a.symbol.localeCompare(b.symbol)),[filtered]);
 const selected=candidates.find(c=>c.symbol===symbol)||candidates[0]||frame?.candidates[0];
 const selectedBars=data?.universe.find(x=>x.symbol===selected?.symbol)?.bars;
 const seek=v=>{setPlaying(false);setIndex(Math.max(0,Math.min(data.frames.length-1,v)))};
 const selectSector=v=>{setSector(v);setSymbol("")};
 const status=selected?.order_block;
 return <div className="of-shell"><WorkspaceNav/><main className="of-main">
 <header className="of-title"><div><div className="of-eyebrow"><span className="of-status-dot"/> RESEARCH TERMINAL / ORDER FLOW</div><h1>Order flow <em>lab.</em></h1><p>Five signals, price-level evidence and independently tracked outcomes.</p></div><div className="of-header-tags"><span className="of-source">SYNTHETIC REPLAY</span><span className="of-disabled">● LIVE FEED OFF</span></div></header>
 {!data?<section className="of-panel"><p role={err?"alert":"status"}>{err||"Loading order-flow evidence…"}</p><Link href="/intelligence">Return to market flow</Link></section>:<>
 <div className="of-replay"><div className="of-session"><small>SESSION / {date(frame.time)}</small><strong>{clock(frame.time)} <span>IST</span></strong></div><button className="of-play" aria-label={playing?"Pause order-flow replay":"Play order-flow replay"} onClick={()=>{if(index===data.frames.length-1)setIndex(0);setPlaying(!playing)}}>{playing?"Ⅱ Pause":"▶ Replay"}</button><button aria-label="Previous order-flow bar" disabled={!index} onClick={()=>seek(index-1)}>‹</button><button aria-label="Next order-flow bar" disabled={index===data.frames.length-1} onClick={()=>seek(index+1)}>›</button><input aria-label="Order-flow replay position" type="range" min="0" max={data.frames.length-1} value={index} onChange={e=>seek(Number(e.target.value))}/><span className="of-replay-count">{index+1}/{data.frames.length}</span><label className="of-select"><span>Speed</span><select value={speed} aria-label="Order-flow replay speed" onChange={e=>setSpeed(Number(e.target.value))}>{[1,2,4].map(v=><option key={v} value={v}>{v}×</option>)}</select></label></div>
 <div className="of-stats"><div><small>DEMO UNIVERSE</small><strong>{frame.breadth.total}</strong><span>synthetic instruments</span></div><div><small>BULLISH FLOW</small><strong className="of-positive">{frame.breadth.bull} <small>▲</small></strong><span>confluence direction</span></div><div><small>BEARISH FLOW</small><strong className="of-negative">{frame.breadth.bear} <small>▼</small></strong><span>confluence direction</span></div><div><small>NEUTRAL FLOW</small><strong>{frame.breadth.flat}</strong><span>no directional bias</span></div><div><small>OBSERVED ALERTS</small><strong>{frame.edge_summary.total}</strong><span>research, not orders</span></div></div>
 <div className="of-view-nav" role="group" aria-label="Order-flow view"><button aria-pressed={view==="terminal"} onClick={()=>setView("terminal")}>≋ Flow terminal</button><button aria-pressed={view==="edge"} onClick={()=>setView("edge")}>▧ Edge report</button><span>Read only · no broker · no live model</span></div>
 {view==="terminal"?<>
 <div className="of-market-grid">
 <Panel eyebrow="01 / SECTOR PULSE" title="Sector filter" cls="of-sectors"><button className={"of-sector "+(sector==="all"?"of-sector-on":"")} onClick={()=>selectSector("all")} aria-pressed={sector==="all"}><span><b>All sectors</b><small>{frame.breadth.total} instruments</small></span><strong>↗</strong></button>{frame.sectors.map(s=><button key={s.name} aria-pressed={sector===s.name} onClick={()=>selectSector(s.name)} className={"of-sector "+(sector===s.name?"of-sector-on":"")}><span><b>{s.name}</b><small>{s.bull} bull · {s.bear} bear</small></span><strong className={signclass(s.move)}>{pc(s.move)}</strong><div className="of-sector-bar"><i style={{width:s.bull/s.count*100+"%",background:C.BULL}}/><i style={{width:s.bear/s.count*100+"%",background:C.BEAR}}/><i style={{width:s.flat/s.count*100+"%",background:C.FLAT}}/></div></button>)}<p className="of-muted">Price movement and count by sector; not institutional capital flow.</p></Panel>
 <Panel eyebrow="02 / FLOW MAP" title="Sector-to-stock network" extra={<span className="of-badge">{candidates.length} symbols</span>} cls="of-flow-panel">{candidates.length?<FlowGraph frames={data.frames} index={index} candidates={candidates} selected={selected} pick={setSymbol}/>:<p className="of-empty">No instruments match the filters.</p>}</Panel>
 <Panel eyebrow="03 / SETUP RANK" title="Candidate watch" extra={<span className="of-badge">|score|</span>} cls="of-watch"><input type="search" placeholder="Search symbol…" aria-label="Search order-flow symbol" value={query} onChange={e=>{setQuery(e.target.value);setSymbol("")}}/><div className="of-watch-filter" role="group" aria-label="Flow direction filter">{[["all","All"],["BULL","Bull"],["BEAR","Bear"],["FLAT","Flat"]].map(([v,l])=><button key={v} aria-pressed={side===v} onClick={()=>{setSide(v);setSymbol("")}}>{l}</button>)}</div><div className="of-watch-list">{candidates.map(c=><CandidateTile key={c.symbol} candidate={c} bars={data.universe.find(x=>x.symbol===c.symbol).bars} index={index} selected={c.symbol===selected.symbol} onClick={()=>setSymbol(c.symbol)}/>)}</div><p className="of-muted">Rank is correlated signal agreement and strength, not an independent probability.</p></Panel>
 </div>
 {candidates.length>0&&selected&&<div className="of-detail-grid">
 <Panel eyebrow="04 / SELECTED SETUP" title={selected.symbol} extra={<div className="of-selected-price"><Side side={selected.side}/><strong>₹{num(selected.price)}</strong><span className={signclass(selected.move)}>{pc(selected.move)}</span></div>} cls="of-setup"><div className="of-setup-summary"><div><span>CONFLUENCE</span><strong style={{color:color(selected.side)}}>{signed(selected.score,0)}<small> / 5</small></strong></div><div><span>AGREEMENT</span><strong>{selected.agree}<small> / {selected.n}</small></strong></div><div><span>FLOW STRENGTH</span><strong>{num(selected.strength,0)}<small> / 100</small></strong></div></div><SignalGrid candidate={selected}/><SetupChart bars={selectedBars} index={index} candidate={selected}/></Panel>
 <Panel eyebrow="05 / PRICE LEVELS" title="Volume profile" extra={<span className="of-badge">SYNTHETIC TAPE</span>} cls="of-depth"><Profile candidate={selected}/></Panel>
 <Panel eyebrow="06 / ORDER BLOCK" title="Zone & lifecycle" cls="of-block"><div className="of-block-zone">{status?<><Side side={status.side}/><strong>₹{num(status.bottom)} – ₹{num(status.top)}</strong><span className="of-badge">{status.status.replaceAll("_"," ")}</span><dl><div><dt>Origin bar</dt><dd>{status.origin_index+1}</dd></div><div><dt>Break bar</dt><dd>{status.break_index+1}</dd></div><div><dt>Distance</dt><dd>{pc(status.distance_pct)}</dd></div><div><dt>Quality score</dt><dd>{num(status.quality,1)}</dd></div></dl></>:<><strong>No qualified order block</strong><p>Insufficient evidence for this formation at the current completed bar.</p></>}</div><div className="of-agent-note"><small>ORDER-FLOW SPECIALIST</small><b>ABSTAIN · RESEARCH ONLY</b><p>Five-signal evidence can inform review. The synthetic tape has no executable derivative contract, costs or verified live liquidity; no order authorization.</p></div></Panel>
 </div>}
 </>:selected&&<EdgeReport frame={frame} candidate={selected} scope={scope} setScope={setScope}/>}
 <footer className="of-footer"><span>{data.source}</span><Link href="/intelligence">Market flow ↗</Link><Link href="/paper/positions">Paper portfolio ↗</Link></footer>
 </>}
 </main></div>
}
