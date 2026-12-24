"""Browser regression for dedicated market and paper pages, built static export."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
URL=os.environ.get("INTELLIGENCE_UI_URL","http://localhost:3035").rstrip("/")
SCREEN=Path(os.environ.get("INTELLIGENCE_SCREENSHOTS","/tmp/intelligence-screens"))
SCREEN.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    options={}
    if os.environ.get("CHROMIUM_PATH"): options["executable_path"]=os.environ["CHROMIUM_PATH"]
    browser=p.chromium.launch(**options)
    for width,height in [(1440,1000),(390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        def navigate(label,title,route):
            page.get_by_role("navigation",name="Workspace pages").get_by_role("link",name=label,exact=True).click()
            page.wait_for_url("**/"+route+"/" if route else URL+"/")
            page.get_by_role("heading",name=title+".",exact=True).wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
        page.goto(URL+"/intelligence/",wait_until="networkidle")
        page.get_by_role("heading",name="Market flow.",exact=True).wait_for(timeout=20000)
        assert page.get_by_text("SYNTHETIC REPLAY",exact=True).is_visible()
        assert page.get_by_text("LIVE FEED OFF",exact=False).first.is_visible()
        assert page.get_by_text("21/75",exact=True).is_visible()
        assert page.locator(".market-flow-trace").count()==24
        assert not page.locator(".mi-orbital").count()
        assert not page.locator(".mi-workbench").count()
        assert not page.locator(".mi-evidence").count()
        first=page.locator(".market-flow-trace path").first.get_attribute("d")
        page.get_by_role("button",name="Next market bar").click()
        assert page.get_by_text("22/75",exact=True).is_visible()
        assert page.locator(".market-flow-trace path").first.get_attribute("d")!=first
        page.get_by_label("Flow sector").select_option("Banking")
        assert page.locator(".mi-candidate").count()==4
        assert page.locator(".market-flow-trace").count()==4
        path_node=page.locator(".market-flow-trace").first
        path_node.focus();path_node.press("Enter")
        assert path_node.get_attribute("aria-pressed")=="true"
        target=page.locator(".mi-candidate").last
        symbol=target.locator("b").inner_text()
        target.click()
        assert symbol in page.locator(".flow-selected").inner_text()
        navigate("Chart workbench","Chart workbench","intelligence/workbench")
        assert symbol in page.locator(".mi-workbench h2").inner_text()
        assert page.locator(".mi-candle-chart > g").count()==27
        assert not page.locator(".market-flow-chart").count()
        navigate("Jarvis agents","Jarvis orchestration","intelligence/agents")
        assert page.locator(".mi-orbital").count()==1
        assert not page.locator(".mi-workbench").count()
        page.locator(".mi-stage-buttons").get_by_role("button",name="Risk",exact=True).click()
        assert "No validated derivative" in page.locator(".mi-selected-evidence").inner_text()
        page.get_by_role("button",name="Play market replay").click()
        page.wait_for_timeout(850)
        page.get_by_role("button",name="Pause market replay").click()
        assert int(page.locator(".mi-count").inner_text().split("/")[0])>22
        page.get_by_label("Market replay position").fill("0")
        assert page.get_by_text("1/75",exact=True).is_visible()
        navigate("Chart workbench","Chart workbench","intelligence/workbench")
        assert page.locator(".mi-candle-chart > g").count()==6
        navigate("Evidence & risk","Evidence & risk","intelligence/evidence")
        assert page.locator(".mi-evidence").count()==1
        assert not page.locator(".mi-orbital").count()
        navigate("Stock scanner","Stock scanner","intelligence/scanner")
        assert page.locator(".mi-candidate").count()==4
        assert not page.locator(".market-flow-chart").count()
        page.get_by_label("Sector filter").select_option("All sectors")
        page.get_by_label("Market replay position").fill("30")
        navigate("Market flow","Market flow","intelligence")
        assert page.get_by_text("31/75",exact=True).is_visible()
        assert page.locator(".market-flow-trace").count()==24
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
        page.screenshot(path=str(SCREEN/f"market-flow-{width}.png"),full_page=True)
        navigate("Jarvis agents","Jarvis orchestration","intelligence/agents")
        page.screenshot(path=str(SCREEN/f"jarvis-{width}.png"),full_page=True)
        navigate("Dashboard","Dashboard","")
        page.get_by_role("heading",name="DEMO-TREND").wait_for()
        assert page.locator(".dash-positions").count()==1
        assert not page.locator(".parallelboard").count()
        assert not page.locator(".researchlab").count()
        assert not page.locator(".commanddeck").count()
        assert page.locator(".dash-orbit").count()==1
        page.get_by_label("Replay position").fill("15")
        navigate("Performance","Performance","paper/performance")
        assert page.get_by_label("Replay position").input_value()=="15"
        assert page.locator(".insights").count()==1
        assert page.locator(".chartbox").count()==2
        assert not page.locator(".parallelboard").count()
        navigate("Parallel positions","Parallel positions","paper/positions")
        assert page.locator(".parallelboard").count()==1
        assert not page.locator(".researchlab").count()
        navigate("Paper ledger","Paper ledger","paper/ledger")
        page.get_by_role("button",name="fills",exact=True).click()
        assert page.get_by_text("Filled against the next observation, never real orders.").is_visible()
        navigate("Research lab","Research lab","paper/research")
        assert page.locator(".researchlab").count()==1
        assert not page.locator(".parallelboard").count()
        navigate("Paper agents","Paper agents","paper/agents")
        assert page.locator(".commanddeck").count()==1
        navigate("Methodology","Methodology","paper/methodology")
        assert page.locator(".method").count()==1
        navigate("Dashboard","Dashboard","")
        assert page.get_by_label("Replay position").input_value()=="15"
        page.screenshot(path=str(SCREEN/f"paper-overview-{width}.png"),full_page=True)
        assert not errors,errors
        print("PASS",width,height,"market routes, actual traces, replay state, filter, selection, risk, all paper routes, no overflow, no errors")
        page.close()
    animated=browser.new_page(viewport={"width":1440,"height":900},reduced_motion="no-preference")
    animated.goto(URL+"/intelligence/",wait_until="networkidle")
    animated.get_by_role("heading",name="Market flow.",exact=True).wait_for()
    animated.get_by_role("button",name="Play market replay").click()
    assert animated.locator(".flow-pulse").evaluate("(e)=>getComputedStyle(e).animationName")=="flow-pulse"
    animated.get_by_role("navigation",name="Workspace pages").get_by_role("link",name="Jarvis agents",exact=True).click()
    animated.locator(".mi-satellites").wait_for()
    assert animated.locator(".mi-satellites").evaluate("(e)=>getComputedStyle(e).animationName")=="mi-rotate"
    animated.get_by_role("button",name="Pause market replay").click()
    assert animated.locator(".mi-satellites").evaluate("(e)=>getComputedStyle(e).animationName")=="none"
    animated.goto(URL+"/intelligence/workbench/",wait_until="networkidle")
    animated.locator(".mi-workbench").wait_for()
    animated.goto(URL+"/paper/positions/",wait_until="networkidle")
    animated.locator(".parallelboard").wait_for()
    animated.goto(URL+"/#research",wait_until="networkidle")
    animated.wait_for_url("**/paper/research/")
    print("PASS animation tied to replay; deep links and legacy hash redirect")
    browser.close()
