"""Dashboard and voice lifecycle tests. Mock Web Speech events, no real mic or audio."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
URL=os.environ.get("DASHBOARD_UI_URL","http://localhost:3035").rstrip("/")+"/"
SCREEN=Path(os.environ.get("DASHBOARD_SCREENSHOTS","/tmp/dashboard-screens"))
SCREEN.mkdir(exist_ok=True,parents=True)
MOCK="""
(() => {
  window.__spoken=[]; window.__speechStarts=0; window.__voiceError=false;
  class Recognition {
    start(){window.__speechStarts++; window.__rec=this; this.onstart?.();}
    stop(){this.onend?.();}
    abort(){this.onend?.();}
  }
  Object.defineProperty(window,'SpeechRecognition',{value:Recognition,configurable:true});
  Object.defineProperty(window,'webkitSpeechRecognition',{value:Recognition,configurable:true});
  Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{lang:"en-IN",localService:true}],speak(u){window.__spoken.push(u.text);u.onstart?.();u.onend?.();},cancel(){}},configurable:true});
  Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(text){this.text=text}},configurable:true});
})()
"""
with sync_playwright() as p:
 options={"executable_path":os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
 browser=p.chromium.launch(**options)
 for width,height in [(1440,1000),(390,844)]:
  page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
  page.add_init_script(MOCK)
  errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(URL,wait_until="networkidle")
  page.get_by_role("heading",name="Dashboard.",exact=True).wait_for()
  page.get_by_role("heading",name="DEMO-TREND").wait_for()
  page.locator(".dash-metric").first.wait_for()
  page.locator(".dash-orbit .mi-orbit-svg").wait_for()
  assert page.locator(".dash-metric").count()==6
  trade_card=page.locator(".dash-metric").filter(has_text="Total trades")
  assert trade_card.locator("strong").inner_text()=="8"
  assert "0 open · 8 closed" in trade_card.inner_text()
  page.get_by_label("Replay position").fill("28")
  assert trade_card.locator("strong").inner_text()=="3"
  assert "1 open · 2 closed" in trade_card.inner_text()
  page.get_by_label("Replay position").fill("75")
  assert page.locator(".dash-metric").first.inner_text().find("₹4,859.00")>=0
  assert page.evaluate("window.__speechStarts===0 && window.__spoken.length===0")
  assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
  page.screenshot(path=str(SCREEN/f"dashboard-{width}.png"),full_page=True)
  page.get_by_label("Ask Jarvis").fill("What is my P&L?")
  page.get_by_role("button",name="Ask ↗",exact=True).click()
  assert "₹-141.00" in page.locator(".voice-answer p").inner_text() or "-₹141.00" in page.locator(".voice-answer p").inner_text()
  page.get_by_role("button",name="Start microphone").click()
  assert page.evaluate("window.__speechStarts===1")
  assert page.get_by_text("LISTENING",exact=True).is_visible()
  page.get_by_label("Replay position").fill("0")
  page.evaluate("window.__rec.onresult({resultIndex:0,results:[{0:{transcript:'Give me my status'},isFinal:true}]})")
  assert "observation 1 of 76" in page.locator(".voice-answer p").inner_text().lower()
  assert "₹5,000.00" in page.locator(".voice-answer p").inner_text()
  assert page.evaluate("window.__spoken.length===2")
  page.get_by_role("button",name="Start microphone").click()
  page.evaluate("window.__rec.onerror({error:'not-allowed'})")
  assert page.get_by_text("Microphone permission denied. Type a question.").is_visible()
  page.get_by_label("Ask Jarvis").fill("Buy NIFTY options")
  page.get_by_role("button",name="Ask ↗",exact=True).click()
  assert "cannot place or recommend" in page.locator(".voice-answer p").inner_text()
  page.get_by_role("button",name="Parallel portfolio",exact=True).click()
  assert "₹4,716.95" in page.locator(".dash-metric").first.inner_text()
  page.get_by_label("Dashboard portfolio replay position").fill("10")
  assert page.locator(".dash-positions tbody tr").count()==3
  assert page.get_by_role("button",name="Single contract",exact=True).is_visible()
  page.get_by_role("button",name="Single contract",exact=True).click()
  assert "₹5,000.00" in page.locator(".dash-metric").first.inner_text()
  page.get_by_label("Replay position").fill("20")
  page.locator(".dash-orbit .mi-stage-buttons").get_by_role("button",name="Risk",exact=True).click()
  assert "ABSTAIN" in page.locator(".dash-agent-reason").inner_text()
  page.get_by_role("button",name="Start microphone").click()
  page.get_by_role("button",name="Stop microphone").click()
  assert page.get_by_role("button",name="Start microphone").is_visible()
  assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
  page.get_by_role("navigation",name="Workspace pages").get_by_role("link",name="Chart workbench",exact=True).click()
  page.get_by_role("heading",name="Chart workbench.",exact=True).wait_for()
  assert not page.locator(".command-dashboard").count()
  assert not errors,errors
  print("PASS",width,height,"wallet scope, metrics, orbit, voice lifecycle, read-only refusal, responsive navigation")
  page.close()
 unsupported=browser.new_page()
 unsupported.add_init_script("Object.defineProperty(window,'SpeechRecognition',{value:undefined,configurable:true});Object.defineProperty(window,'webkitSpeechRecognition',{value:undefined,configurable:true});")
 unsupported.goto(URL,wait_until="networkidle")
 unsupported.get_by_text("Microphone input isn't supported here. Type a question below.").wait_for()
 assert unsupported.get_by_role("button",name="Start microphone").is_disabled()
 unsupported.get_by_label("Ask Jarvis").fill("Give me my status")
 unsupported.get_by_role("button",name="Ask ↗",exact=True).click()
 assert "Paper equity" in unsupported.locator(".voice-answer p").inner_text()
 browser.close()
 print("PASS unsupported browser fallback")
