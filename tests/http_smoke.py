"""Check the built UI artifact and its static routes/asset references over HTTP."""
import threading, urllib.request, json, functools
from pathlib import Path
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from backend.demo import make_case
from backend.engine import replay
ROOT=Path(__file__).resolve().parents[1]
class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.assets=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="script" and a.get("src","").startswith("/"):self.assets.append(a["src"])
        if tag=="link" and a.get("href","").startswith("/"):self.assets.append(a["href"])
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(ROOT/"ui/out"))
with ThreadingHTTPServer(("127.0.0.1",0),handler) as server:
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}));base="http://127.0.0.1:"+str(server.server_port)
    with op.open(base+"/") as r: html=r.read().decode();assert r.status==200
    assert "Dashboard" in html and "PAPER ONLY" in html
    for route in ["intelligence","intelligence/scanner","intelligence/orderflow","intelligence/agents","intelligence/workbench","intelligence/evidence","paper/agents","paper/positions","paper/performance","paper/ledger","paper/research","paper/methodology"]:
        with op.open(base+"/"+route+"/") as r: assert r.status==200 and r.read()
    parser=Parser();parser.feed(html)
    for path in set(parser.assets):
        with op.open(base+path) as r:assert r.status==200 and r.read()
    with op.open(base+"/demo.json") as r: data=json.load(r)
    for key,value in data.items():assert value==replay(make_case(key),source=f"Synthetic engineering fixture: {key} (not historical market data)")
    from backend.portfolio import portfolio_replay
    with op.open(base+"/portfolio.json") as r:port=json.load(r)
    assert port==portfolio_replay([make_case(k) for k in ("trend","choppy","unaffordable")],source="Synthetic parallel engineering fixture — not market history")
    assert port["max_simultaneous_positions"]==2 and sum(port["allocations"])==5000
    assert data["unaffordable"]["rejected"]==70 and data["unaffordable"]["trades"]==0
    import gzip
    from backend.orderflow import orderflow_demo
    with op.open(base+"/orderflow.json.gz") as r: flow=json.loads(gzip.decompress(r.read()))
    assert flow==orderflow_demo() and flow["mode"]=="SYNTHETIC_ORDERFLOW_REPLAY"
    assert flow["live_feed"] is False and flow["broker_orders"] is False
    assert len(flow["frames"])==75 and all(len(f["candidates"])==24 for f in flow["frames"])
    print("PASS: order-flow terminal static fixture matches backend exactly; no live feed or broker orders.")
    print(f"PASS: root, {len(set(parser.assets))} referenced assets, 3 matching backend-generated synthetic replay datasets plus parallel portfolio.")
    server.shutdown();thread.join()
