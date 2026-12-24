"use client";
import {useEffect,useRef,useState} from "react";
import {answerDashboard} from "./dashboard-metrics.mjs";
const examples=["Give me my status","What is my P&L?","What are my open positions?","Explain the risk","What is the market breadth?","What is the agent doing?"];
export default function VoiceConsole({snapshot,market,agent}){
 const [question,setQuestion]=useState(""),[message,setMessage]=useState(""),[answer,setAnswer]=useState(""),[status,setStatus]=useState("idle"),[supported,setSupported]=useState(null),[spoken,setSpoken]=useState(true);
 const latest=useRef({snapshot,market,agent,spoken}),rec=useRef(null),alive=useRef(true),utterance=useRef(null),speaking=useRef(false);
 latest.current={snapshot,market,agent,spoken};
 useEffect(()=>{alive.current=true;setSupported(Boolean(window.SpeechRecognition||window.webkitSpeechRecognition));return()=>{alive.current=false;const x=rec.current;rec.current=null;try{x?.abort()}catch{};if(speaking.current)window.speechSynthesis?.cancel()}},[]);
 function speak(text){
  if(!latest.current.spoken)return;
  const synth=window.speechSynthesis;
  if(!synth||!window.SpeechSynthesisUtterance){setStatus("Speech output unavailable; read the answer.");return;}
  const local=synth.getVoices().filter(v=>v.localService);
  const voice=local.find(v=>v.lang==="en-IN")||local.find(v=>v.lang.startsWith("en"))||local[0];
  if(!voice){setStatus("No on-device voice available; text answer ready.");return;}
  if(speaking.current)synth.cancel();
  const u=new SpeechSynthesisUtterance(text);u.voice=voice;u.lang=voice.lang;u.rate=.98;
  utterance.current=u;u.onstart=()=>{if(alive.current){speaking.current=true;setStatus("speaking")}};
  u.onend=()=>{if(alive.current){speaking.current=false;setStatus("idle")}};
  u.onerror=()=>{if(alive.current){speaking.current=false;setStatus("Speech output unavailable; text answer ready.")}};
  try{synth.speak(u)}catch{setStatus("Speech output unavailable; text answer ready.")}
 }
 function submit(text){
  const clean=String(text).trim().slice(0,400);if(!clean)return;
  const c=latest.current;const reply=answerDashboard(clean,c.snapshot,c.market,c.agent);
  setMessage(clean);setQuestion("");setAnswer(reply);setStatus("idle");speak(reply);
 }
 function stop(){
  const r=rec.current;rec.current=null;try{r?.abort()}catch{};if(speaking.current){window.speechSynthesis?.cancel();speaking.current=false}setStatus("idle");
 }
 function listen(){
  if(rec.current){stop();return}
  const C=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!C){setStatus("Microphone input unsupported in this browser. Type a question.");return}
  if(speaking.current){window.speechSynthesis?.cancel();speaking.current=false}
  const r=new C();rec.current=r;r.lang="en-IN";r.continuous=false;r.interimResults=false;r.maxAlternatives=1;
  r.onstart=()=>{if(alive.current&&rec.current===r)setStatus("listening")};
  r.onresult=e=>{if(!alive.current||rec.current!==r)return;const result=e.results[e.resultIndex??0];const text=result?.[0]?.transcript;if(result?.isFinal!==false&&text){rec.current=null;try{r.stop()}catch{};submit(text)}};
  r.onerror=e=>{if(!alive.current||rec.current!==r)return;rec.current=null;setStatus(e.error==="not-allowed"||e.error==="service-not-allowed"?"Microphone permission denied. Type a question.":"Voice input unavailable. Type a question or retry.")};
  r.onend=()=>{if(alive.current&&rec.current===r){rec.current=null;setStatus("idle")}};
  try{setStatus("connecting");r.start()}catch{rec.current=null;setStatus("Voice input unavailable. Type a question.")}
 }
 const busy=status==="listening"||status==="connecting";
 return <div className="voice-console">
  <div className="voice-top"><div className="voice-orb" aria-hidden="true"><svg viewBox="0 0 32 32"><path d="M13 7a3 3 0 0 1 6 0v9a3 3 0 1 1-6 0zM9 15v1a7 7 0 0 0 14 0v-1M16 23v5m-4 0h8" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round"/></svg></div><div><b>Talk to Jarvis</b><small>Read-only · current replay state</small></div><span className={"voice-indicator "+(busy||status==="speaking"?"voice-hot":"")}>{busy?"LISTENING":status==="speaking"?"SPEAKING":"READY"}</span></div>
  <div className="voice-actions"><button type="button" className={"voice-mic "+(busy?"voice-active":"")} aria-label={busy?"Stop microphone":"Start microphone"} disabled={supported===false} onClick={listen}>{busy?"■ Stop":"◉ Tap to talk"}</button><label><input type="checkbox" checked={spoken} onChange={e=>{setSpoken(e.target.checked);if(!e.target.checked&&speaking.current){window.speechSynthesis?.cancel();speaking.current=false;setStatus("idle")}}}/> Speak answers</label>{status==="speaking"&&<button type="button" onClick={stop}>Stop audio</button>}</div>
  <p className="voice-notice">Microphone only activates when tapped. The browser may use its own recognition service; the app does not record or upload audio. Spoken replies require an on-device voice.</p>
  {supported===false&&<p className="voice-notice" role="status">Microphone input isn't supported here. Type a question below.</p>}
  <form onSubmit={e=>{e.preventDefault();stop();submit(question)}} className="voice-form"><input aria-label="Ask Jarvis" value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Ask about P&L, risk, positions…" maxLength={400}/><button type="submit" disabled={!question.trim()}>Ask ↗</button></form>
  <div className="voice-examples">{examples.slice(0,4).map(v=><button type="button" key={v} onClick={()=>{stop();submit(v)}}>{v}</button>)}</div>
  {message&&<div className="voice-answer"><small>YOU · {message}</small><p aria-live="polite">{answer}</p></div>}
  {status!=="idle"&&status!=="speaking"&&status!=="listening"&&status!=="connecting"&&<p role="status" className="voice-notice">{status}</p>}
 </div>
}
