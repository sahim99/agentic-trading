import {test} from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import {snapshotFor,answerDashboard} from "../components/dashboard-metrics.mjs";
const single=JSON.parse(fs.readFileSync(new URL("../public/demo.json",import.meta.url))).trend;
const portfolio=JSON.parse(fs.readFileSync(new URL("../public/portfolio.json",import.meta.url)));
const snap=(scope="single",i=75)=>snapshotFor(single,portfolio,scope,i,i);
test("single complete values conform to backend",()=>{
 const s=snap();assert.equal(s.equity,single.equity);assert.ok(Math.abs(s.net-single.net_pnl)<.011);assert.equal(s.closed,single.trades);assert.equal(s.wins,single.wins);assert.equal(s.fees,single.fees);assert.ok(Math.abs(s.drawdown-single.max_drawdown_pct)<.011);
});
test("portfolio independently reconciles the combined sleeves but not the other wallet",()=>{
 const s=snap("parallel");assert.equal(s.capital,portfolio.capital);assert.equal(s.equity,portfolio.equity);assert.ok(Math.abs(s.net-portfolio.net_pnl)<.011);assert.equal(s.positions.length,3);assert.equal(s.rejects,portfolio.rejected);assert.ok(Math.abs(s.drawdown-portfolio.max_drawdown_pct)<.011);
});
test("prefix at start contains no future fills or decisions",()=>{for(const scope of ["single","parallel"]){const s=snap(scope,0);assert.equal(s.closed,0);assert.equal(s.fills,0);assert.equal(s.winRate,null);assert.equal(s.net,0);assert.equal(s.curve.length,1);assert.equal(s.active,0);assert.equal(s.profitFactor,null);assert.equal(s.events.filter(e=>e.index>0).length,0)}});
test("parallel active positions use the current frame",()=>{const i=portfolio.timeline.findIndex(p=>p.active===2),s=snap("parallel",i);assert.equal(s.active,2);assert.equal(s.positions.filter(p=>p.qty>0).length,2);assert.equal(s.equity,portfolio.timeline[i].equity);assert.ok(s.positions.filter(p=>p.qty>0).every(p=>p.entry!==null&&Number.isFinite(p.openPnl)));assert.ok(s.events.every(e=>e.index<=i));});
test("answers reflect selected wallet and current prefix",()=>{assert.match(answerDashboard("Give me my cash balance",snap("parallel")),/parallel portfolio/);assert.match(answerDashboard("What is my P&L?",snap("single",0)),/₹0\.00/);assert.match(answerDashboard("What are my open positions?",snap("single",0)),/No open paper positions/);assert.match(answerDashboard("What is my win rate?",snap("parallel",0)),/not available/);assert.match(answerDashboard("Explain drawdown",snap()),/Maximum drawdown/);assert.match(answerDashboard("What is the market breadth?",snap(),{breadth:{up:10,down:12,flat:2,total:24}}),/10 instruments are advancing/);assert.match(answerDashboard("What is the agent doing?",snap(),null,{stage:"Risk",state:"ABSTAIN",reason:"No validated contract."}),/No validated contract/);});
test("trade commands and unsupported predictions never execute",()=>{for(const q of ["Buy NIFTY options", "Sell my positions", "Please place order", "Should I buy?", "Can you execute a trade?"])assert.match(answerDashboard(q,snap()),/cannot place or recommend/i);assert.match(answerDashboard("What is tomorrow's price?",snap()),/do not predict/);});

test("total entries counts each trade once, scoped to actual replay prefix",()=>{for(const scope of ["single","parallel"]){for(let i=0;i<76;i++){const s=snap(scope,i);assert.equal(s.tradeCount,s.closed+s.active,scope+" observation "+i);assert.ok(s.tradeCount<=s.fills);}}const s=snap("single",28);assert.equal(s.tradeCount,3);assert.equal(s.closed,2);assert.equal(s.active,1);assert.match(answerDashboard("How many trades so far?",s),/3 total paper trades: 1 open and 2 closed/);});
