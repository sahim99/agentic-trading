"use client";
import {useEffect,useMemo,useRef,useState} from "react";
import "../app/intelligence/intelligence.css";
import Link from "next/link";
import {usePathname} from "next/navigation";
import WorkspaceNav from "./workspace-nav";
import {loadFixture} from "./market-fixture";

const API=process.env.NEXT_PUBLIC_LOCAL_API||"";
const STAGES=["Scanner","Sector","Liquidity","Chart","Research","Risk"];
const colors=["#63dbf5","#8aa5fb","#4be6cf","#ac94ff","#65c9ea","#ecc88e"];
const sectorColors=["#61d4bc","#5fa9f5","#f4b45f","#ac8ef3","#e87791","#96c9df"];
const currency=v=>new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(v);
const pct=v=>`${v>0?"+":""}${v.toFixed(2)}%`;
const tf=v=>new Intl.DateTimeFormat("en-IN",{timeZone:"Asia/Kolkata",hour:"2-digit",minute:"2-digit",hour12:false}).format(new Date(v));
const tone=v=>v>0?"gain":v<0?"loss":"flat";
function Card({label,title,extra,children,className=""}){
 return <section className={"mi-panel "+className}><div className="mi-panel-head"><div>{label&&<div className="mi-kicker">{label}</div>}<h2>{title}</h2></div>{extra}</div>{children}</section>;
}
export function Orbit({candidate,active,setActive,playing,index,variant}){
 const immersive=variant==="dashboard";
 const icons=["M-5 -1a6 6 0 1 1 9 4l4 4","M-8 -3 0 -8 8 -3 0 2z M-8 1 0 6 8 1 M-8 5 0 10 8 5","M0 -9 Q8 1 5 6 Q0 12 -5 6 Q-8 1 0 -9Z","M-6 -8v17 M-9 -4h6v9h-6z M2 -10v17 M-1 -6h6v10h-6z","M-7 -9h14v18h-14z M-4 -4h8 M-4 0h8 M-4 4h5","M0 -9 8 -6v6q0 6-8 10q-8-4-8-10v-6z M-3 0 0 3 4 -3"];
 const radius=126,X=220,Y=174;
 const events=candidate.events;
 return <div className="mi-orbit-wrap">
 <svg className={"mi-orbit-svg "+(playing?"mi-orbit-running":"")} viewBox="0 0 440 350" aria-label="Recorded agent orchestration, select a specialist" role="group">
 <defs>
 <radialGradient id="miSphere" cx="30%" cy="23%"><stop stopColor={immersive?"#7778dc":"#527caa"}/><stop offset=".48" stopColor={immersive?"#223e80":"#183e5c"}/><stop offset=".8" stopColor="#10223a"/><stop offset="1" stopColor="#080f1c"/></radialGradient>
 <radialGradient id="miHalo"><stop stopColor="#287eac" stopOpacity=".15"/><stop offset="1" stopColor="#20314d" stopOpacity="0"/></radialGradient>
 <radialGradient id="miNode" cx="30%" cy="25%"><stop stopColor="#2d4b69"/><stop offset=".86" stopColor="#0b1725"/></radialGradient>
 <linearGradient id="miRing"><stop stopColor="#5be3f4"/><stop offset=".5" stopColor="#53618d" stopOpacity=".35"/><stop offset="1" stopColor="#aa93fb"/></linearGradient>
 </defs>
 <circle cx={X} cy={Y} r="170" fill="url(#miHalo)" />
 <ellipse cx={X} cy={Y} rx="170" ry="76" transform="rotate(24 220 174)" fill="none" stroke="#243950"/>
 <ellipse cx={X} cy={Y} rx="170" ry="76" transform="rotate(-24 220 174)" fill="none" stroke="#34445e"/>
 <circle className="mi-orbit-ticks" cx={X} cy={Y} r="150" fill="none" stroke="#35546b" strokeDasharray="2 9"/>
 <circle cx={X} cy={Y} r={radius} fill="none" stroke="url(#miRing)" strokeOpacity=".65"/>
 <g className="mi-satellites">
 {STAGES.map((stage,i)=>{
  const a=(-90+i*60)*Math.PI/180,x=X+radius*Math.cos(a),y=Y+radius*Math.sin(a);
  const event=events[i],sel=active===i,isRisk=i===5,col=colors[i];
  return <g key={stage}>
   <path d={`M${X},${Y} Q${(X+x)/2+10},${(Y+y)/2-9} ${x},${y}`} className={event?"mi-event-edge":""} stroke={sel?col:"#344b64"} strokeWidth={sel?2.8:1.2} fill="none" strokeDasharray={event?"5 8":"2 8"}/>
   <g className="mi-node" role="button" tabIndex={0} aria-pressed={sel} aria-label={stage+" "+event.state} onClick={()=>setActive(i)} onKeyDown={e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();setActive(i)}}}>
    <circle className={sel?"mi-node-focus":""} cx={x} cy={y} r="32" stroke={col} strokeWidth={sel?2.4:1.2} fill="url(#miNode)"/>
    <circle cx={x} cy={y} r="24" fill="none" stroke={col} strokeOpacity=".25"/>
    <g className="mi-node-label" style={{transformOrigin:`${x}px ${y}px`}}>
     {immersive&&<path d={icons[i]} transform={`translate(${x} ${y-11}) scale(.85)`} stroke={col} strokeWidth="1.8" fill="none" strokeLinecap="round" strokeLinejoin="round"/>}<text x={x} y={y+(immersive?9:-1)} textAnchor="middle" fill={col} fontSize="11" fontWeight="700">{stage}</text>
     <text x={x} y={y+(immersive?20:11)} textAnchor="middle" fill="#b8c9db" fontSize="7.5">{isRisk?"ABSTAIN":i===4?"RULES":"EVIDENCE"}</text>
    </g>
   </g>
  </g>
 })}
 </g>
 <circle cx={X} cy={Y} r="72" fill="none" stroke="#64cde0" strokeOpacity=".26" strokeDasharray="2 6"/>
 <circle cx={X} cy={Y} r="63" fill="url(#miSphere)" stroke="url(#miRing)" strokeWidth="1.6"/>
 <ellipse cx={X} cy={Y} rx="50" ry="24" fill="none" stroke="#6692c2" strokeOpacity=".42"/>
 <ellipse cx={X} cy={Y} rx="19" ry="50" fill="none" stroke="#6692c2" strokeOpacity=".32" transform="rotate(30 220 174)"/>
 {immersive&&<g stroke="#91e8ff" strokeWidth="1.7" fill="#122747"><path d={`M${X} ${Y-28} l-13 13 m13-13 13 13 m-13 0 v9`} fill="none"/><circle cx={X} cy={Y-28} r="5"/><circle cx={X-13} cy={Y-15} r="4"/><circle cx={X+13} cy={Y-15} r="4"/></g>}<text x={X} y={Y+(immersive?8:-8)} textAnchor="middle" fill="#e2f7ff" fontSize="14" fontWeight="800">ORCHESTRATOR</text>
 <text x={X} y={Y+(immersive?23:10)} textAnchor="middle" fill="#84d9e6" fontSize="9" letterSpacing="1">REPLAY {index+1}</text>
 <text x={X} y={Y+(immersive?35:25)} textAnchor="middle" fill="#aebed4" fontSize="9">{events.length} evidence events</text>
 </svg>
 <div className="mi-orbit-caption"><span className="mi-dot"/> {playing?"Replaying recorded events":"Replay paused"} · no live agent calls</div>
 <div className="mi-stage-buttons">{events.map((e,i)=><button key={e.id} className={active===i?"mi-selected":""} aria-pressed={active===i} onClick={()=>setActive(i)}>{e.stage}</button>)}</div>
 </div>;
}
function useChartWidth(defaultWidth){
 const ref=useRef(null),[width,setWidth]=useState(defaultWidth);
 useEffect(()=>{const el=ref.current;if(!el)return;const resize=()=>setWidth(Math.max(270,Math.round(el.clientWidth)));resize();const observer=new ResizeObserver(resize);observer.observe(el);return()=>observer.disconnect()},[]);
 return [ref,width];
}
function SectorTrend({frames,index}){
 const [chartRef,W]=useChartWidth(490);
 const series=frames.slice(0,index+1),names=series.at(-1).sectors.map(s=>s.name);
 const values=series.flatMap(f=>f.sectors.map(s=>s.move));
 const low=Math.min(0,...values)-.2,high=Math.max(0,...values)+.2;
 const H=W<450?165:160,L=52,R=W-15,T=10,B=H-30;
 const x=i=>L+(R-L)*i/Math.max(1,index),y=v=>B-(v-low)/(high-low)*(B-T);
 return <><svg ref={chartRef} viewBox={`0 0 ${W} ${H}`} className="mi-sector-chart" role="img" aria-label="Sector mean percent change from session open, completed bars only">
 {[low,(low+high)/2,high].map((v,i)=><g key={i}><line x1={L} x2={R} y1={y(v)} y2={y(v)} stroke="#27394c" strokeDasharray="3 5"/><text x={L-7} y={y(v)+4} textAnchor="end" fill="#9cb0c6" fontSize="10">{pct(v)}</text></g>)}
 {names.map((name,j)=><polyline key={name} points={series.map((f,i)=>x(i)+","+y(f.sectors.find(s=>s.name===name).move)).join(" ")} stroke={sectorColors[j]} strokeWidth="2" fill="none" strokeLinejoin="round"/>)}
 <text x={L} y={H-8} fill="#9cb0c6" fontSize="10">{tf(series[0].time)}</text><text x={R} y={H-8} textAnchor="end" fill="#9cb0c6" fontSize="10">{tf(series.at(-1).time)} IST</text>
 </svg><div className="mi-trend-legend">{names.map((n,i)=><span key={n}><i style={{background:sectorColors[i]}}/>{n}</span>)}</div></>;
}
function CandleChart({bars,index,symbol}){
 const visible=bars.slice(0,index+1);
 const [hover,setHover]=useState(null),[chartRef,W]=useChartWidth(800);
 useEffect(()=>setHover(null),[symbol]);
 const H=W<480?250:290,L=W<480?59:62,R=W-19,T=16,B=H-85,V=H-27;
 const lows=visible.map(b=>b.low),highs=visible.map(b=>b.high);
 let cumulative=0,volume=0;
 const vwaps=visible.map(b=>{cumulative+=((b.high+b.low+b.close)/3)*b.volume;volume+=b.volume;return cumulative/volume});
 const lo=Math.min(...lows,...vwaps),hi=Math.max(...highs,...vwaps);
 const pad=Math.max(.02,(hi-lo)*.13),min=lo-pad,max=hi+pad;
 const y=v=>B-(v-min)/(max-min)*(B-T),dx=(R-L)/Math.max(1,visible.length),x=i=>L+(i+.5)*dx;
 const ymax=Math.max(...visible.map(b=>b.volume));
 const focus=Math.min(hover??index,index),b=visible[focus];
 const ticks=[...new Set([0,Math.floor(index/2),index])];
 const recent=visible.slice(Math.max(0,visible.length-6)),zmin=Math.min(...recent.map(b=>b.low)),zmax=Math.max(...recent.map(b=>b.high));
 return <><div className="mi-ohlc"><span>{tf(b.time)} IST</span><b>O {b.open.toFixed(2)} H {b.high.toFixed(2)} L {b.low.toFixed(2)} C {b.close.toFixed(2)}</b><span>Vol {b.volume.toLocaleString("en-IN")}</span></div>
 <svg ref={chartRef} className="mi-candle-chart" role="img" aria-label={symbol+" candlestick and volume; completed bars through "+tf(visible.at(-1).time)+" IST"} viewBox={`0 0 ${W} ${H}`} tabIndex={0} onPointerMove={e=>{const rect=e.currentTarget.getBoundingClientRect();setHover(Math.max(0,Math.min(index,Math.floor(((e.clientX-rect.left)*W/rect.width-L)/dx))))}} onPointerLeave={()=>setHover(null)} onKeyDown={e=>{if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();setHover(Math.max(0,Math.min(index,focus+(e.key==="ArrowLeft"?-1:1))))}}}>
 {[0,.25,.5,.75,1].map(t=>min+(max-min)*t).map((v,i)=><g key={i}><line x1={L} x2={R} y1={y(v)} y2={y(v)} stroke="#243447" strokeDasharray="3 5"/><text x={L-7} y={y(v)+4} textAnchor="end" fontSize="11" fill="#a6b8cb">{currency(v)}</text></g>)}
 <rect x={x(Math.max(0,index-5))-dx/2} width={Math.min(6,visible.length)*dx} y={y(zmax)} height={Math.max(1,y(zmin)-y(zmax))} fill="#7bbce8" fillOpacity=".11" stroke="#6cb3d3" strokeDasharray="5 5"/>
 {visible.map((bar,i)=>{const col=bar.close>=bar.open?"#53d4ae":"#f08291",w=Math.min(12,dx*.68);return <g key={bar.time}><line x1={x(i)} x2={x(i)} y1={y(bar.high)} y2={y(bar.low)} stroke={col} strokeWidth="1.1"/><rect x={x(i)-w/2} y={Math.min(y(bar.open),y(bar.close))} width={w} height={Math.max(1.5,Math.abs(y(bar.open)-y(bar.close)))} rx=".7" fill={col}/><rect x={x(i)-w/2} width={w} y={V-((bar.volume/ymax)*43)} height={bar.volume/ymax*43} fill={col} opacity=".7"/></g>})}
 <polyline points={vwaps.map((v,i)=>x(i)+","+y(v)).join(" ")} stroke="#e5be74" strokeWidth="2" fill="none"/>
 <line x1={L} x2={R} y1={V} y2={V} stroke="#345068"/>
 <line x1={x(focus)} x2={x(focus)} y1={T} y2={V} stroke="#b5c8e1" strokeDasharray="3 4"/>
 {ticks.map(i=><text key={i} x={x(i)} y={H-9} textAnchor={i===0?"start":i===index?"end":"middle"} fontSize="11" fill="#a6b8cb">{tf(visible[i].time)}</text>)}
 </svg>
 <div className="mi-chart-legend"><span><i style={{background:"#e5be74"}}/> Approx. VWAP</span><span><i style={{background:"#6cb3d3"}}/> Last six completed bars</span><span>Volume · 5m candles</span></div></>;
}
function MarketFlow({frames,index,candidates,selected,sector,onPick,playing}){
 const [ref,W]=useChartWidth(760);
 const prefix=frames.slice(0,index+1);
 const symbols=candidates.map(c=>c.symbol);
 const pointsBySymbol=Object.fromEntries(symbols.map(s=>[s,prefix.map(f=>f.candidates.find(c=>c.symbol===s).move)]));
 // Chart displays measured price change, with color by direction at the selected frame.
 const all=Object.values(pointsBySymbol).flat();
 const bound=Math.max(1,Math.ceil(Math.max(...all.map(Math.abs))*1.1));
 const compact=W<520,H=compact?330:440,L=compact?42:55,T=20,B=H-40,R=W-(compact?22:96);
 const plotR=R-12,y=v=>T+(bound-v)/(2*bound)*(B-T),x=i=>L+(plotR-L)*i/Math.max(1,index);
 const sorted=[...candidates].sort((a,b)=>b.move-a.move||a.symbol.localeCompare(b.symbol));
 const ticks=[bound,bound/2,0,-bound/2,-bound];
 const times=[...new Set([0,Math.floor(index/3),Math.floor(index*2/3),index])];
 const color=c=>c.move>0?"#55e5a7":c.move<0?"#f07483":"#8b9db2";
 const ladderY=i=>T+5+(B-T-10)*(i+.5)/Math.max(1,sorted.length);
 return <div className="market-flow">
 <div className="flow-legend"><span><i className="flow-up"/> Advancing</span><span><i className="flow-down"/> Declining</span><span><i className="flow-flat"/> Unchanged</span><span className="flow-selected">◎ {selected.symbol}</span></div>
 <svg ref={ref} viewBox={`0 0 ${W} ${H}`} className={"market-flow-chart "+(playing?"flow-replaying":"")} role="group" aria-label={`Price movement flow for ${symbols.length} instruments, ${sector}, completed bars through ${tf(prefix.at(-1).time)} IST`}>
 <defs><linearGradient id="flow-bg" x1="0" x2="0" y1="0" y2="1"><stop stopColor="#154a35" stopOpacity=".18"/><stop offset=".5" stopColor="#0c1724" stopOpacity=".3"/><stop offset="1" stopColor="#541b31" stopOpacity=".19"/></linearGradient></defs>
 <rect x={L} y={T} width={plotR-L} height={B-T} rx="3" fill="url(#flow-bg)"/>
 {ticks.map(v=><g key={v}><line x1={L} x2={plotR} y1={y(v)} y2={y(v)} stroke={v===0?"#8094a4":"#2b4153"} strokeDasharray={v===0?"":"3 6"}/><text x={L-6} y={y(v)+4} fill="#a7b8c8" textAnchor="end" fontSize="10">{v===0?"0%":`${v>0?"+":""}${Number(v.toFixed(1))}%`}</text></g>)}
 {times.map(i=><g key={i}><line x1={x(i)} x2={x(i)} y1={T} y2={B} stroke="#314555" strokeOpacity=".5" strokeDasharray="3 6"/><text x={x(i)} y={B+21} textAnchor={i===0?"start":i===index?"end":"middle"} fill="#9db0c7" fontSize="10">{tf(prefix[i].time)}</text></g>)}
 {sorted.map(c=>{
 const vals=pointsBySymbol[c.symbol],chosen=c.symbol===selected.symbol,fill=color(c);
 const d=vals.map((v,i)=>(i?"L":"M")+x(i)+","+y(v)).join(" ");
 const lastX=x(index),lastY=y(vals.at(-1)),rankY=ladderY(sorted.indexOf(c)),endX=W-(compact?3:82);
 return <g key={c.symbol} className={"market-flow-trace "+(chosen?"flow-trace-active":"")} opacity={chosen?1:.68} role="button" tabIndex={0} aria-label={c.symbol+" "+pct(c.move)} aria-pressed={chosen} onClick={()=>onPick(c.symbol)} onKeyDown={e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();onPick(c.symbol)}}}>
 <path d={d} fill="none" stroke={fill} strokeWidth={chosen?6:2.2} opacity=".12" strokeLinejoin="round"/>
 <path d={d} fill="none" stroke={fill} strokeWidth={chosen?2.5:1.3} strokeLinejoin="round"/>
 <path d={d} fill="none" stroke="transparent" strokeWidth="8"/>
 <path d={`M${lastX},${lastY} C${lastX+16},${lastY} ${endX-13},${rankY} ${endX},${rankY}`} fill="none" stroke={fill} strokeWidth={chosen?2.4:1.1} opacity={chosen?.95:.8}/>
 <circle cx={lastX} cy={lastY} r={chosen?4:1.7} fill={fill} className={chosen?"flow-pulse":""}/>
 <rect x={endX-3} y={rankY-2} width="6" height="4" rx="2" fill={fill}/>
 {!compact&&<text x={endX+8} y={rankY+3} fill={chosen?"#edf9ff":fill} fontSize="9.1" fontWeight={chosen?"700":"500"}>{c.symbol.replace("DEMO-","")}</text>}
 <title>{c.symbol}: {pct(c.move)} vs session open</title>
 </g>})}
 <text x={L} y={H-4} fontSize="9" fill="#8da4b7">IST · completed 5m observations</text>
 </svg>
 <div className="flow-foot"><span>Price changes from session open · direction color follows selected frame.</span><span>Not actual capital flows or order-book volume.</span></div>
 </div>
}

export default function MarketIntelligence(){
 const path=usePathname().replace(/\/$/,"");
 const view=path==="/intelligence"?"atlas":path.split("/").at(-1);
 const titles={atlas:"Market flow",scanner:"Stock scanner",agents:"Jarvis orchestration",workbench:"Chart workbench",evidence:"Evidence & risk"};
 const [data,setData]=useState(null),[error,setError]=useState(""),[index,setIndex]=useState(20),[playing,setPlaying]=useState(false),[speed,setSpeed]=useState(1),[sector,setSector]=useState("All sectors"),[symbol,setSymbol]=useState(""),[active,setActive]=useState(4);
 useEffect(()=>{let mounted=true;loadFixture().then(x=>{if(mounted){setData(x);setIndex(Math.min(20,x.frames.length-1))}}).catch(e=>{if(mounted)setError(e.message)});return()=>{mounted=false}},[]);
 useEffect(()=>{if(!data||!playing)return;const id=setInterval(()=>setIndex(i=>{if(i>=data.frames.length-1){setPlaying(false);return i}return i+1}),650/speed);return()=>clearInterval(id)},[data,playing,speed]);
 const frame=data?.frames[index],breadth=frame?.breadth;
 const candidates=useMemo(()=>frame?.candidates.filter(x=>sector==="All sectors"||x.sector===sector)||[],[frame,sector]);
 const candidate=candidates.find(x=>x.symbol===symbol)||candidates[0];
 const bars=data?.universe.find(x=>x.symbol===candidate?.symbol)?.bars;
 const event=candidate?.events[active];
 const pick=(v)=>{setSymbol(v);setActive(4)};
 const seek=v=>{setPlaying(false);setIndex(Math.max(0,Math.min(data.frames.length-1,v)))};
 if(!data)return <div className="mi-loading"><h1>Market Intelligence</h1><p role={error?"alert":"status"}>{error||"Loading synthetic market replay…"}</p><a href="/">Return to paper replay</a></div>;
 return <div className="mi-shell">
 <WorkspaceNav/>
 <div className="mi-main">
 <div className="mi-top"><div><div className="mi-kicker">MULTI-AGENT WORKSPACE</div><h1>{titles[view]||"Market flow"}<span>.</span></h1><p>{view==="atlas"?"Explore sector divergence and instrument trajectories.":"Inspect one focused research view at a time."}</p></div><div className="mi-top-badges"><span className="mi-tag">SYNTHETIC REPLAY</span><span className="mi-warning">● LIVE FEED OFF</span><Link className="mi-orderflow-link" href="/intelligence/orderflow">Order flow lab ↗</Link></div></div>
 <div className="mi-toolbar"><div><small>SESSION · 05 JAN 2026 (DEMO)</small><strong>{tf(frame.time)} IST</strong></div><button className="mi-play" onClick={()=>{if(index===data.frames.length-1)setIndex(0);setPlaying(!playing)}} aria-label={playing?"Pause market replay":"Play market replay"}>{playing?"Ⅱ Pause":"▶ Replay"}</button><button onClick={()=>seek(index-1)} disabled={index===0} aria-label="Previous market bar">‹</button><button onClick={()=>seek(index+1)} disabled={index===data.frames.length-1} aria-label="Next market bar">›</button><input type="range" aria-label="Market replay position" min="0" max={data.frames.length-1} value={index} onChange={e=>seek(Number(e.target.value))}/><span className="mi-count">{index+1}/{data.frames.length}</span><label className="mi-speed"><span>Speed</span><select aria-label="Market replay speed" value={speed} onChange={e=>setSpeed(Number(e.target.value))}><option value="1">1×</option><option value="2">2×</option><option value="4">4×</option></select></label><span className="mi-capital">₹5,000 <small>reference wallet · no fills here</small></span></div>
 <div className={"mi-layout mi-view-"+view}>
 {view==="atlas"&&<>
 <Card label="01 / MARKET CONTEXT" title="Sector pulse" extra={<span className="mi-badge">{breadth.total} DEMO SYMBOLS</span>} className="mi-atlas">
 <div className="mi-breadth-title"><span>Market breadth</span><strong><b className="gain">{breadth.up} ↑</b> <b className="loss">{breadth.down} ↓</b> <b>{breadth.flat} flat</b></strong></div>
 <div className="mi-breadth" role="img" aria-label={`${breadth.up} advancing, ${breadth.down} declining, ${breadth.flat} unchanged`}><i style={{width:100*breadth.up/breadth.total+"%",background:"#3cbf9f"}}/><i style={{width:100*breadth.down/breadth.total+"%",background:"#c56278"}}/><i style={{width:100*breadth.flat/breadth.total+"%",background:"#77869a"}}/></div>
 <div className="mi-heatmap">{frame.sectors.map(s=><button key={s.name} className={"mi-heat "+tone(s.move)+(s.name===sector?" mi-heat-on":"")} onClick={()=>{setSector(sector===s.name?"All sectors":s.name);setSymbol("")}} style={{"--heat":Math.min(.32,(Math.abs(s.move)/4)*.22+.06)}} aria-pressed={sector===s.name}><span>{s.name}</span><b>{pct(s.move)}</b><small>{s.up}/{s.count} up</small></button>)}</div>
 <h3>Sector movement · vs session open</h3><SectorTrend frames={data.frames} index={index}/>
 <small className="mi-muted">A price-movement proxy, not verified institutional capital flow.</small>
 </Card>
 <Card label="MARKET MOVEMENT / 5M" title="Sector-to-stock flow" extra={<span className="mi-badge">{candidates.length} INSTRUMENTS</span>} className="mi-flow-hero"><div className="mi-map-filter"><label>View sector <select aria-label="Flow sector" value={sector} onChange={e=>{setSector(e.target.value);setSymbol("")}}><option>All sectors</option>{frame.sectors.map(s=><option key={s.name}>{s.name}</option>)}</select></label><span>Selected frame: {tf(frame.time)} IST</span></div><MarketFlow frames={data.frames} index={index} candidates={candidates} selected={candidate} sector={sector} onPick={pick} playing={playing}/><div className="mi-flow-action"><div><small>SELECTED INSTRUMENT</small><b>{candidate.symbol} <span className={tone(candidate.move)}>{pct(candidate.move)}</span></b></div><Link href="/intelligence/workbench">Open chart ↗</Link><Link href="/intelligence/agents">Inspect agents ↗</Link></div></Card>
 </>}
 {view==="agents"&&<Card label="02 / AGENT CONTROL" title="Orbital command" extra={<span className="mi-badge">RULE-BASED</span>} className="mi-orbital"><Orbit candidate={candidate} active={active} setActive={setActive} playing={playing} index={index}/><div className="mi-orbit-current"><div><span className="mi-kicker">{event.stage.toUpperCase()} · {event.state}</span><p>{event.reason}</p></div><span className="mi-badge">{tf(event.time)}</span></div></Card>}
 {["atlas","scanner","workbench","agents","evidence"].includes(view)&&<Card label="03 / SCANNER" title="Candidate shortlist" extra={<span className="mi-badge">{candidates.length}</span>} className="mi-candidates"><label className="mi-filter"><span>Sector filter</span><select value={sector} onChange={e=>{setSector(e.target.value);setSymbol("")}}><option>All sectors</option>{frame.sectors.map(s=><option key={s.name}>{s.name}</option>)}</select></label><div className="mi-candidate-list"><div className="mi-list-head"><span>SYMBOL / SCREEN</span><span>MOVE</span><span>RANK</span>{view==="scanner"&&<><span>PRICE</span><span>SPREAD</span><span>REL VOL</span></>}</div>{candidates.map(c=><button key={c.symbol} aria-pressed={candidate.symbol===c.symbol} className={"mi-candidate "+(candidate.symbol===c.symbol?"mi-candidate-on":"")} onClick={()=>pick(c.symbol)}><span><b>{c.symbol}</b><small>{c.status}</small></span><strong className={tone(c.move)}>{pct(c.move)}</strong><span className="mi-score">{c.score.toFixed(2)}</span>{view==="scanner"&&<><span className="mi-score">{currency(c.price)}</span><span className="mi-score">{c.spread.toFixed(3)}%</span><span className="mi-score">{c.rel_volume.toFixed(2)}×</span></>}</button>)}</div><small className="mi-muted">Rank is a momentum/liquidity heuristic, not win probability.</small><div className="mi-candidate-actions"><Link href="/intelligence/workbench">Chart ↗</Link><Link href="/intelligence/evidence">Evidence ↗</Link></div></Card>}
 {view==="workbench"&&<Card label="04 / DECISION WORKBENCH" title={candidate.symbol+" · synthetic chart"} extra={<div className="mi-price"><b>{currency(candidate.price)}</b> <span className={tone(candidate.move)}>{pct(candidate.move)}</span></div>} className="mi-workbench"><CandleChart bars={bars} index={index} symbol={candidate.symbol}/><div className="mi-detail-metrics"><div><small>Spread</small><b>{candidate.spread.toFixed(3)}%</b></div><div><small>Relative volume</small><b>{candidate.rel_volume.toFixed(2)}×</b></div><div><small>Illustrative OI Δ</small><b>{pct(candidate.oi_change)}</b></div><div><small>Tracking state</small><b>{candidate.status}</b></div></div></Card>}
 {["agents","evidence"].includes(view)&&<Card label="05 / AUDIT TRAIL" title="Evidence & risk" extra={<span className="mi-abstain">ABSTAIN</span>} className="mi-evidence"><div className="mi-selected-evidence"><small>{event.stage} · {event.state}</small><strong>{candidate.symbol}</strong><p>{event.reason}</p></div><div className="mi-event-list">{candidate.events.map((e,i)=><button key={e.id} className={active===i?"mi-event-on":""} onClick={()=>setActive(i)} aria-pressed={active===i}><i style={{background:colors[i]}}/><span><b>{e.stage}</b><small>{e.state}</small></span><span>{tf(e.time)}</span></button>)}</div><div className="mi-risk"><b>No simulated order generated</b><p>Scanner has no validated derivative lots, fill depth or costs. Research does not authorize execution.</p></div><Link className="mi-paper-link" href="/paper/positions">Open paper portfolio →</Link></Card>}
 </div><div className="mi-foot">Synthetic engineering replay only · 75 completed 5-minute bars · no live market connection or LLM · no actual profit claim.</div>
 </div></div>;
}
