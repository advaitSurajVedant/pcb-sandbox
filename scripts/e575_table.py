"""E575 step 1: runs/e575/budget.md + runs/e575/boards.json from stored runs (offline, no routing)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V5 = ROOT / "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2"
V9 = ROOT / "runs/eval/joint-search-v9-place-v2-rs2-e14-pin40-r1/place-v2-rs2"
OUT = ROOT / "runs/e575"
OUT.mkdir(parents=True, exist_ok=True)


def rows(d):
    return {r["board"]: r for r in map(json.loads, open(d / "rows.jsonl"))}


r5, r9 = rows(V5), rows(V9)
e309 = json.load(open(ROOT / "runs/builder/e309/table.json"))
dev = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
plc = json.load(open(ROOT / "eval/budget_records/place-v2-rs2-e14.json"))["boards"]


def unc(t):
    d = t["detail"]
    return d.get("unconnected_legal")


lines = ["| board | req | budget e14 placed | wall used (v9 e14) | cap>=92% | opens v9 e14 | free-cause v9 | opens v5 e12 | "
         "e12 budget | wall v5 e12 | dev-v2-rs2 budget |", "|" + "---|" * 11]
boards = {}
capped = []
for b in sorted(r9):
    a, c = r9[b], r5[b]
    bud = a["budget_s"]["route_s"]
    w = (a.get("router") or {}).get("wall_s")
    hit = w is not None and w >= 0.92 * bud
    if hit:
        capped.append(b)
    e = e309.get(b, {})
    free = (e.get("v9", {}).get("causes") or {}).get("free", 0)
    o9 = unc(a["tiers"]) if a.get("tiers") else None
    o5 = unc(c["tiers"]) if c.get("tiers") else None
    w5 = (c.get("router") or {}).get("wall_s")
    b5 = c["inner_router"]["budget_s"]
    d = dev.get("pcbench__" + b, dev.get(b, {})).get("route_s")
    lines.append(f"| {b} | {a['budget_s']['required']} | {bud:g} | {w} | {'Y' if hit else 'n'} | {o9} | {free} | {o5} | "
                 f"{b5:g} | {w5} | {d if d else '-'} |")
    clean5 = bool(c["tiers"] and c["tiers"].get("clean_pass"))
    pl = V5 / b / "placed.kicad_pcb"
    boards[b] = {"placed": str(pl.relative_to(ROOT)), "exists": pl.is_file(), "clean_v5_e12": clean5,
                 "opens_v5_e12": o5, "required": a["budget_s"]["required"], "route_s_e14": bud}
head = ["# E575 step 1: inner-router budget per board (offline, from stored runs)", "",
        "Rule (informational): placed set under e14 the inner router gets route_s = clamp(6 s x required connections, 600, 14400) "
        "(eval/budget.py route_s/RATE14; set per board in eval/place_suite.py:149-151 `pin budget_s = bb['route_s']`). "
        "The 300 s of champions.json inner_router is the e12 pin only; e14 overrides it. "
        "Router set (dev-v2-rs2) uses the same function of the same required count: same budget for a board in both.",
        "Layouts: opens/clean of v5 e12 = the kept layouts (E575 inputs); v9 e14 columns = e14 time plan on joint-search-v9's layouts.", "",
        f"Boards at cap (>=92% of budget used, v9 e14): {len(capped)}: {', '.join(capped)}", ""]
(OUT / "budget.md").write_text("\n".join(head + lines) + "\n")
(OUT / "boards.json").write_text(json.dumps(boards, indent=1))
print(json.dumps({"boards": len(boards), "capped": len(capped), "clean_v5": sum(v["clean_v5_e12"] for v in boards.values()),
                  "missing": [b for b, v in boards.items() if not v["exists"]]}))
