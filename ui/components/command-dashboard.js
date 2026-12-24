"use client";
import {useMemo,useEffect,useState} from "react";
import Link from "next/link";
import {snapshotFor} from "./dashboard-metrics.mjs";
import {loadFixture} from "./market-fixture";
import {Orbit} from "./market-intelligence";
import VoiceConsole from "./voice-console";
import "./command-dashboard.css";
const money=v=>new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(v);
const signed=v=>(v>0?"+":"")+money(v);
const pct=v=>v==null?"—":(v>0?"+":"")+v.toFixed(2)+"%";
const rate=v=>v==null?"—":v.toFixed(2)+"%";
const cls=v=>v>0?"dash-gain":v<0?"dash-loss":"";
const time=v=>v?new Intl.DateTimeFormat("en-IN",{timeZone:"Asia/Kolkata",hour:"2-digit",minute:"2-digit",hour12:false}).format(new Date(v))+" IST":"—";
function Header({kicker,title,href,action="View →",children}){return <header className="dash-panel-head"><div><small>{kicker}</small><h2>{title}</h2></div>{href&&<Link href={href}>{action}</Link>}{children}</header>}
function EquityPlot({s}){
 const W=600,H=180,L=72,R=584,T=14,B=140,values=s.curve.map(r=>r.equity);
 const min=Math.min(s.capital,...values),max=Math.max(s.capital,...values),pad=Math.max(5,(max-min)*.14),lo=min-pad,hi=max+pad;
 const x=i=>L+(R-L)*i/Math.max(1,values.length-1),y=v=>B-(B-T)*(v-lo)/(hi-lo);
 const d=values.map((v,i)=>(i?"L":"M")+x(i)+","+y(v)).join(" ");
 const col=s.net<0?"#f07890":"#53d9bd";
 return <svg className="dash-plot" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Marked equity on completed observations"><defs><linearGradient id="dashEq"><stop stopColor={col} stopOpacity=".23"/><stop offset="1" stopColor={col} stopOpacity="0"/></linearGradient></defs>
 {[lo,lo+(hi-lo)/2,hi].map((v,i)=><g key={i}><line x1={L} x2={R} y1={y(v)} y2={y(v)} stroke="#2c3e4e" strokeDasharray="3 6"/><text x={L-7} y={y(v)+4} textAnchor="end" fill="#9caec1" fontSize="11">{money(v)}</text></g>)}
 <line x1={L} x2={R} y1={y(s.capital)} y2={y(s.capital)} stroke="#a4b3ca" strokeOpacity=".6" strokeDasharray="5 6"/>
 <path d={d+` L${x(values.length-1)},${B} L${L},${B} Z`} fill="url(#dashEq)"/>
 <path d={d} fill="none" stroke={col} strokeWidth="2.6" strokeLinejoin="round"/><circle cx={x(values.length-1)} cy={y(values.at(-1))} r="4" fill={col}/>
 {[...new Set([0,Math.floor((values.length-1)/2),values.length-1])].map((i)=><text key={i} x={x(i)} y={B+23} textAnchor={i===0?"start":i===values.length-1?"end":"middle"} fontSize="11" fill="#a0b0c2">{time(s.curve[i].time)}</text>)}</svg>
}
export default function CommandDashboard({run,portfolio,scope,setScope,idx,pi,playing,portfolioPlay,onPortfolioPlay,onPortfolioSeek,selectedResearch}){
 const s=useMemo(()=>snapshotFor(run,portfolio,scope,idx,pi),[run,portfolio,scope,idx,pi]);
 const [data,setData]=useState(null),[marketError,setMarketError]=useState(""),[active,setActive]=useState(4),[symbol,setSymbol]=useState("");
 useEffect(()=>{let ok=true;loadFixture().then(d=>{if(ok)setData(d)}).catch(()=>{if(ok)setMarketError("Market demo unavailable")});return()=>{ok=false}},[]);
 const synchronized=s?.source?.toLowerCase().includes("synthetic")&&s?.time?.slice(0,10)===data?.frames[0]?.time?.slice(0,10);
 const frame=data?(synchronized?data.frames.filter(f=>new Date(f.time)<=new Date(s.time)).at(-1):data.frames.at(-1)):null;
 const chosen=frame?.candidates.find(c=>c.symbol===symbol)||frame?.candidates[0],agent=chosen?.events[active];
 const animated=Boolean(frame&&synchronized&&(scope==="parallel"?portfolioPlay:playing));
 const evidence=scope==="single"&&selectedResearch?.snapshot?.index<=idx?selectedResearch:null;
 return <div className="command-dashboard">
 <div className="dash-scope"><div><span className="dash-kicker">SESSION SCOPE</span><strong>{scope==="parallel"?"Parallel portfolio":"Single-contract replay"}</strong></div><div className="dash-switch" role="group" aria-label="Dashboard wallet"><button aria-pressed={scope==="single"} onClick={()=>setScope("single")}>Single contract</button><button aria-pressed={scope==="parallel"} onClick={()=>setScope("parallel")}>Parallel portfolio</button></div><span className="dash-mode-note">Separate virtual wallets · never combined</span></div>
 {scope==="parallel"&&<div className="dash-parallel-controls"><span>Portfolio replay · {s?.index||0}/{s?.total||0} · {time(s?.time)}</span><button onClick={onPortfolioPlay} disabled={!portfolio}>{portfolioPlay?"Ⅱ Pause":"▶ Replay"}</button><input type="range" min="0" max={Math.max(0,(portfolio?.timeline.length||1)-1)} value={pi} onChange={e=>onPortfolioSeek(Number(e.target.value))} aria-label="Dashboard portfolio replay position"/></div>}
 {!s?<p role="status" className="dash-panel">Loading paper wallet…</p>:<>
 <div className="dash-metrics" aria-label="Key trading metrics">
 {[["Paper equity",money(s.equity),"Virtual start "+money(s.capital),""],["Net P&L",signed(s.net),pct(s.roi)+" return",cls(s.net)],["Available cash",money(s.cash),rate(100*s.cash/Math.max(1,s.equity))+" of equity",""],["Total trades",String(s.tradeCount),s.active+" open · "+s.closed+" closed",""],["Win rate",rate(s.winRate),s.wins+" wins · "+s.losses+" losses",""],["Max drawdown",rate(s.drawdown),s.halted?"Paper sleeve halted":"Peak-to-trough",s.drawdown>0?"dash-loss":""]].map(([label,value,detail,tone],i)=><article key={label} className={"dash-metric "+(i===0?"dash-primary":"")}><small>{label}</small><strong className={tone}>{value}</strong><span>{detail}</span></article>)}
 </div>
 <div className="dash-main-grid">
 <section className="dash-panel dash-equity"><Header kicker="01 · PORTFOLIO CURVE" title="Capital performance" href={scope==="parallel"?"/paper/positions":"/paper/performance"}/><div className="dash-chart-summary"><span>Net marked equity</span><b className={cls(s.net)}>{signed(s.net)}</b><small>{time(s.time)} · {s.index}/{s.total}</small></div><EquityPlot s={s}/><div className="dash-secondary-metrics"><div><small>Realized P&L</small><b className={cls(s.realized)}>{signed(s.realized)}</b></div><div><small>Fees</small><b>{money(s.fees)}</b></div><div><small>Profit factor</small><b>{s.profitFactor==null?"—":s.profitFactor.toFixed(2)}</b></div><div><small>Risk rejects</small><b>{s.rejects}</b></div></div><p className="dash-muted">Dashed line: starting capital. Profit factor requires recorded losses. Paper results only.</p></section>
 <section className="dash-panel dash-orbit"><Header kicker="02 · RESEARCH COMMAND" title="Jarvis orchestration" href="/intelligence/agents" action="Agent detail ↗"/>{chosen?<><div className="dash-orbit-top"><span>Market replay · {time(frame.time)}</span><select aria-label="Jarvis market instrument" value={chosen.symbol} onChange={e=>{setSymbol(e.target.value);setActive(4)}}>{frame.candidates.map(c=><option key={c.symbol}>{c.symbol}</option>)}</select></div><Orbit variant="dashboard" candidate={chosen} active={active} setActive={setActive} playing={animated} index={frame.index}/><div className="dash-agent-reason"><span>{agent.stage} · {agent.state}</span><p>{agent.reason}</p></div></>:<p className="dash-muted">{marketError||"No completed market snapshot at this replay observation."}</p>}</section>
 <section className="dash-panel dash-voice"><Header kicker="03 · VOICE INTERFACE" title="Jarvis assistant"/><VoiceConsole snapshot={s} market={frame} agent={agent}/></section>
 </div>
 <div className="dash-bottom-grid">
 <section className="dash-panel dash-positions" aria-label="Dashboard position monitor"><Header kicker="04 · PAPER POSITIONS" title="Position monitor" href={scope==="parallel"?"/paper/positions":"/paper/ledger"}/><div className="dash-table-wrap"><table><thead><tr><th>Symbol</th><th>Status / qty</th><th>Quote</th><th>Open P&L</th><th>Net P&L</th></tr></thead><tbody>{s.positions.map(p=><tr key={p.symbol}><td>{p.symbol}{p.entry!==null&&<small className="dash-entry">Entry {money(p.entry)}</small>}</td><td><span className={p.qty?"dash-open":"dash-flat"}>{p.qty?"OPEN":"FLAT"}</span> {p.qty}</td><td>{money(p.price)}</td><td className={p.openPnl===null?"":cls(p.openPnl)}>{p.openPnl===null?"—":signed(p.openPnl)}</td><td className={cls(p.equity-p.allocation)}>{signed(p.equity-p.allocation)}</td></tr>)}</tbody></table></div><p className="dash-muted">Open P&L is estimated liquidation value less entry cost and fee; net P&L includes all closed trades.</p><div className="dash-recent"><span>Latest closed paper trades</span>{s.recent.length?s.recent.map((r,i)=><div key={i}><span>{r.symbol} · obs {r.exit_index+1}</span><b className={cls(r.pnl)}>{signed(r.pnl)}</b></div>):<small>None at this observation.</small>}</div></section>
 <section className="dash-panel dash-risk"><Header kicker="05 · SAFETY &amp; DECISIONS" title="Risk monitor" href={scope==="parallel"?"/paper/positions":"/paper/agents"}/><div className="dash-risk-state"><span className="dash-badge">{s.halted?"PAPER HALT":"PAPER ONLY"}</span><b>{s.rejects} rejected entries</b></div><p>{s.lastRisk?s.lastRisk.reason:"No risk-gate event at this observation yet."}</p><div className="dash-last"><small>LAST PAPER AGENT EVENT</small><b>{s.lastEvent?s.lastEvent.agent+" · "+s.lastEvent.decision:"No recorded event"}</b><p>{s.lastEvent?.reason}</p></div><div className="dash-last"><small>LLM / LIVE DATA</small><b>OFF IN PUBLIC DEMO</b><p>Decision logic is deterministic; orders disconnected.</p></div>{evidence?.retrieval&&<div className="dash-last"><small>POINT-IN-TIME RESEARCH · OBS {evidence.snapshot.index+1}</small><b>{evidence.retrieval.coverage.coverage_pct}% evidence coverage</b><p>{evidence.retrieval.mode} · coverage, not profit probability.</p></div>}</section>
 <section className="dash-panel dash-market"><Header kicker="06 · MARKET CONTEXT" title="Market breadth" href="/intelligence"/>{frame?<><small className="dash-muted">{synchronized?"As-of synthetic market replay":"Independent synthetic snapshot"} · {time(frame.time)}</small><div className="dash-breadth" aria-label="Market breadth"><b className="dash-gain">{frame.breadth.up} ↑</b><b className="dash-loss">{frame.breadth.down} ↓</b><span>{frame.breadth.flat} flat</span></div><div className="dash-breadth-bar"><i style={{width:100*frame.breadth.up/frame.breadth.total+"%",background:"#53d9bd"}}/><i style={{width:100*frame.breadth.down/frame.breadth.total+"%",background:"#f07890"}}/><i style={{width:100*frame.breadth.flat/frame.breadth.total+"%",background:"#8fa2b4"}}/></div><div className="dash-sector-list">{frame.sectors.map(v=><div key={v.name}><span>{v.name}</span><b className={cls(v.move)}>{pct(v.move)}</b></div>)}</div><small className="dash-muted">Price movement, not institutional fund flow.</small></>:<p className="dash-muted">{marketError||"No completed snapshot at this observation."}</p>}</section>
 </div>
 <div className="dash-bottom-links"><Link href="/intelligence/orderflow">Order-flow terminal ↗</Link><Link href="/paper/positions">Parallel lanes ↗</Link><Link href="/paper/performance">Single-contract analytics ↗</Link><Link href="/paper/ledger">Full ledger ↗</Link><Link href="/paper/research">Model &amp; RAG evidence ↗</Link><Link href="/intelligence/scanner">Stock scanner ↗</Link></div>
 </>}
 </div>
}
