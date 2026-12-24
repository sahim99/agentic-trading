"use client";
import Link from "next/link";
import {usePathname,useRouter} from "next/navigation";
import {useEffect,useRef} from "react";
export const marketPages=[
 ["/intelligence","◈","Market flow"],["/intelligence/orderflow","≋","Order flow lab"],["/intelligence/scanner","▤","Stock scanner"],["/intelligence/agents","⌘","Jarvis agents"],["/intelligence/workbench","▥","Chart workbench"],["/intelligence/evidence","◎","Evidence & risk"]
];
export const paperPages=[
 ["/","◷","Dashboard"],["/paper/agents","⌘","Paper agents"],["/paper/positions","⇄","Parallel positions"],["/paper/performance","▧","Performance"],["/paper/ledger","≡","Paper ledger"],["/paper/research","✧","Research lab"],["/paper/methodology","◉","Methodology"]
];
export default function WorkspaceNav(){
 const router=useRouter();
 const navRef=useRef(null);
 const path=usePathname().replace(/\/$/,"")||"/";
 useEffect(()=>{const scroller=navRef.current;if(!scroller||scroller.scrollWidth<=scroller.clientWidth)return;const active=scroller.querySelector("[aria-current=page]");if(active)scroller.scrollLeft=Math.max(0,active.offsetLeft-scroller.offsetLeft-12);},[path]);
 const links=(items)=>items.map(([href,icon,label])=><Link key={href} href={href} aria-current={path===href?"page":undefined} className={"workspace-link "+(path===href?"workspace-active":"")}><span aria-hidden="true">{icon}</span>{label}</Link>);
 return <nav className="workspace-nav" aria-label="Workspace pages">
 <Link href="/" className="workspace-brand"><span className="workspace-logo">A↗</span><span>agentic<span className="workspace-accent">.</span><small>RESEARCH TERMINAL</small></span></Link>
 <label className="workspace-mobile-select"><span>Open workspace page</span><select value={path} onChange={e=>router.push(e.target.value)} aria-label="Open workspace page"><optgroup label="Market intelligence">{marketPages.map(([href,,label])=><option key={href} value={href}>{label}</option>)}</optgroup><optgroup label="Paper research">{paperPages.map(([href,,label])=><option key={href} value={href}>{label}</option>)}</optgroup></select></label>
 <div className="workspace-links" ref={navRef}>{links(paperPages.slice(0,1))}<div className="workspace-section">MARKET INTELLIGENCE</div>{links(marketPages)}<div className="workspace-section">PAPER RESEARCH</div>{links(paperPages.slice(1))}</div>
 <div className="workspace-foot"><span>● PAPER ONLY</span><small>No broker orders<br/>Synthetic public demo</small></div>
 </nav>
}
