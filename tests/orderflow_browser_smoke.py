"""Chromium checks for order-flow static export, with actual backend-generated synthetic fixture."""
import gzip,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads(gzip.decompress((ROOT/"ui/public/orderflow.json.gz").read_bytes()))
BASE=os.environ.get("BROWSER_BASE_URL","http://127.0.0.1:8193").rstrip("/")
CHROMIUM=os.environ.get("CHROMIUM_PATH") or None
SHOT=Path(os.environ.get("ORDERFLOW_SCREENSHOT_DIR",str(ROOT.parent/"orderflow-shots")))
SHOT.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=CHROMIUM,headless=True)
 for name,w,h in [("desktop",1720,1080),("mobile",390,844)]:
  page=b.new_page(viewport={"width":w,"height":h},device_scale_factor=1)
  errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
  page.goto(BASE+"/intelligence/orderflow/",wait_until="networkidle")
  page.get_by_role("heading",name="Order flow lab.").wait_for()
  page.get_by_role("heading",name="Sector-to-stock network").wait_for()
  assert page.get_by_text("SYNTHETIC REPLAY",exact=True).count()==1
  assert page.locator(".of-trace").count()==24
  assert page.get_by_label("Order-flow replay position").input_value()=="38"
  default=page.locator(".of-tile-active b").inner_text()
  expected=sorted(DATA["frames"][38]["candidates"],key=lambda c:(-abs(c["score"]),-c["strength"],c["symbol"]))[0]
  assert default==expected["symbol"].replace("DEMO-","")
  assert page.locator(".of-signals .of-signal").count()==5
  assert page.locator(".of-profile-row").count()==len(expected["profile"])
  assert not page.evaluate("document.documentElement.scrollWidth > innerWidth+1")
  if name=="mobile":
   for label in ("Scrollable instrument flow chart","Scrollable completed candle chart"):
    chart=page.get_by_role("region",name=label)
    assert chart.evaluate("e => e.scrollWidth > e.clientWidth")
    chart.evaluate("e => {e.scrollLeft=e.scrollWidth}")
    assert chart.evaluate("e => e.scrollLeft > 0")
    chart.evaluate("e => {e.scrollLeft=0}")
  page.screenshot(path=str(SHOT/f"orderflow-{name}.png"),full_page=True)
  # select an actual symbol and compare the associated profile and panel.
  tile=page.locator(".of-tile").nth(1)
  symbol="DEMO-"+tile.locator("b").inner_text()
  tile.click()
  assert page.locator(".of-setup h2").inner_text()==symbol
  # filter sector and direction with deterministic backend.
  sector=DATA["frames"][38]["sectors"][0]["name"]
  page.locator(".of-sector").filter(has_text=sector).click()
  sect=[c for c in DATA["frames"][38]["candidates"] if c["sector"]==sector]
  assert page.locator(".of-trace").count()==len(sect)
  chosen=sect[0]["side"]
  name0={"BULL":"Bull","BEAR":"Bear","FLAT":"Flat"}[chosen]
  page.get_by_role("group",name="Flow direction filter").get_by_role("button",name=name0,exact=True).click()
  assert page.locator(".of-tile").count()==sum(c["side"]==chosen for c in sect)
  page.get_by_role("group",name="Flow direction filter").get_by_role("button",name="All",exact=True).click()
  page.locator(".of-sector").filter(has_text="All sectors").click()
  page.get_by_label("Search order-flow symbol").fill("no-such-symbol")
  assert page.get_by_text("No instruments match the filters.").is_visible()
  assert page.locator(".of-detail-grid").count()==0
  page.get_by_label("Search order-flow symbol").fill("")
  # edge report null outcomes present at current as-of; zero alerts at frame 0.
  page.get_by_role("button",name="Edge report").click()
  assert page.get_by_role("heading",name="Alert edge report").count()==1
  assert page.locator(".of-edge-table tbody tr").count()==len(DATA["frames"][38]["edge"])
  assert page.locator(".of-edge-table td").filter(has_text="—").count()>0
  page.screenshot(path=str(SHOT/f"edge-{name}.png"),full_page=True)
  page.get_by_label("Order-flow replay position").fill("0")
  assert page.get_by_text("No recorded alert in this replay prefix.").is_visible()
  page.get_by_role("button",name="Flow terminal").click()
  assert page.locator(".of-trace").count()==24
  page.get_by_role("button",name="Next order-flow bar").click()
  assert page.get_by_label("Order-flow replay position").input_value()=="1"
  assert not page.evaluate("document.documentElement.scrollWidth > innerWidth+1")
  assert not errors,errors
  page.goto(BASE+"/intelligence/",wait_until="networkidle")
  page.get_by_role("heading",name="Market flow.").wait_for()
  assert page.get_by_role("link",name="Order flow lab ↗").count()==1
  page.goto(BASE+"/",wait_until="networkidle")
  page.get_by_role("heading",name="Dashboard.").wait_for()
  page.close()
  print(name,"PASS")
 b.close()
