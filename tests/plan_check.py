"""Pre-implementation plan consistency checks, not proof of investment edge."""
import json
from pathlib import Path
p=Path(__file__).resolve().parents[1]
spec=json.loads((p/"docs/plan_contract.json").read_text())
seen=set()
for g in spec["gates"]:
    assert g["id"] not in seen and set(g["needs"])<=seen
    seen.add(g["id"])
assert len(seen)==9 and len(spec["reviews"])==4
assert spec["mode"]=="PAPER_ONLY" and spec["capital"]==5000 and not spec["broker_order_endpoint"]
assert spec["public_demo"]=="synthetic"
plan=(p/"docs/IMPLEMENTATION_PLAN.md").read_text().lower()
for phrase in ["next observation","gitHub".lower(),"vercel","invalid data","no live order","four independent","walk-forward","mobile","partial fills","idempotent"]:
    assert phrase in plan,phrase
print("PASS: DAG ordering, 4 reviews, paper-only constraints, test coverage checklist.")
