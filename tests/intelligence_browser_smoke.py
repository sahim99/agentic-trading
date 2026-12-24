"""Browser regression of built static export. Use a local Chromium runtime."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
URL=os.environ.get("INTELLIGENCE_UI_URL","http://localhost:3035/intelligence.html")
SCREEN=Path(os.environ.get("INTELLIGENCE_SCREENSHOTS","/tmp/intelligence-screens"))
SCREEN.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    options={}
    if os.environ.get("CHROMIUM_PATH"): options["executable_path"]=os.environ["CHROMIUM_PATH"]
    browser=p.chromium.launch(**options)
    for width,height in [(1440,1000),(390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(URL,wait_until="networkidle")
        page.get_by_role("heading",name="Market Intelligence.",exact=True).wait_for(timeout=20000)
        assert page.get_by_text("SYNTHETIC REPLAY",exact=True).is_visible()
        assert page.get_by_text("LIVE FEED OFF",exact=False).first.is_visible()
        assert page.get_by_text("21/75",exact=True).is_visible()
        before=page.locator(".mi-candle-chart").get_attribute("aria-label")
        assert page.locator(".mi-candle-chart > g").count()==26 # 5 grid ticks + 21 candle groups
        page.get_by_role("button",name="Next market bar").click()
        assert page.get_by_text("22/75",exact=True).is_visible()
        assert page.locator(".mi-candle-chart").get_attribute("aria-label")!=before
        assert page.locator(".mi-candle-chart > g").count()==27
        page.get_by_label("Sector filter").select_option("Banking")
        assert page.locator(".mi-candidate").count()==4
        target=page.locator(".mi-candidate").last
        symbol=target.locator("b").inner_text()
        target.click()
        assert symbol in page.locator(".mi-workbench h2").inner_text()
        page.locator(".mi-stage-buttons").get_by_role("button",name="Risk",exact=True).click()
        assert "No validated derivative" in page.locator(".mi-selected-evidence").inner_text()
        if width>980: page.get_by_role("button",name="Orchestration",exact=False).first.click()
        else: page.locator(".mi-mobile-tabs").get_by_role("button",name="Agents",exact=True).click()
        assert page.locator(".mi-view-agents").count()==1
        page.get_by_role("button",name="Play market replay").click()
        page.wait_for_timeout(850)
        page.get_by_role("button",name="Pause market replay").click()
        assert int(page.locator(".mi-count").inner_text().split("/")[0])>22
        page.get_by_label("Market replay position").fill("0")
        assert page.get_by_text("1/75",exact=True).is_visible()
        assert page.locator(".mi-candle-chart > g").count()==6
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
        page.get_by_label("Sector filter").select_option("All sectors")
        page.get_by_label("Market replay position").fill("30")
        if width>980: page.get_by_role("button",name="Market Atlas",exact=False).first.click()
        else: page.locator(".mi-mobile-tabs").get_by_role("button",name="Atlas",exact=True).click()
        page.screenshot(path=str(SCREEN/f"market-intelligence-{width}.png"),full_page=True)
        assert not errors, errors
        print("PASS",width,height,"atlas, replay, filter, selection, risk, orbital, width, no page errors")
        page.close()
    animated=browser.new_page(viewport={"width":1440,"height":900},reduced_motion="no-preference")
    animated.goto(URL,wait_until="networkidle")
    animated.get_by_role("heading",name="Market Intelligence.",exact=True).wait_for(timeout=20000)
    animated.get_by_role("button",name="Play market replay").click()
    assert animated.locator(".mi-satellites").evaluate("(e)=>getComputedStyle(e).animationName")=="mi-rotate"
    animated.get_by_role("button",name="Pause market replay").click()
    assert animated.locator(".mi-satellites").evaluate("(e)=>getComputedStyle(e).animationName")=="none"
    animated.close()
    legacy=browser.new_page(viewport={"width":1440,"height":900})
    legacy.goto(URL.split("/intelligence")[0]+"/",wait_until="networkidle")
    legacy.get_by_role("link",name="Explore Market Intelligence").wait_for()
    legacy.get_by_role("heading",name="DEMO-TREND").wait_for()
    assert legacy.get_by_role("link",name="Explore Market Intelligence").get_attribute("href")=="/intelligence"
    legacy.close()
    print("PASS orbital animation active only during replay; legacy root link and fixture preserved")
    browser.close()
