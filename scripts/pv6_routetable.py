"""placement-v6 item 3 table (informational): v6's routes beside v4's stored rows r1, r2 (e7, fr-keepout v21).
Writes runs/builder/placement-v6/route_table.md; prints the R5 reading."""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
D = R / "runs/builder/placement-v6"
BOARDS = ["clock_cb2", "NavigationThing_NavigationThing"]


def drc(p):
    try:
        v = json.loads(Path(p).read_text())["violations"]
    except Exception:
        return None, None
    return len(v), sum(1 for x in v if x["type"] == "shorting_items")


rows = ["| board | placement | run | T1 | T2 | clean | routed DRC entries | shorting_items | router s |", "|---|---|---|---|---|---|---|---|---|"]
r5 = {}
for b in BOARDS:
    v4t2 = []
    for k in (1, 2):
        base = R / f"runs/eval/placement-v4-place-v2-e7-r{k}/place-v2"
        row = next(json.loads(l) for l in (base / "rows.jsonl").read_text().splitlines() if json.loads(l)["board"] == b)
        n, sh = drc(base / b / "routed_drc.json")
        t = row.get("tiers") or {}
        t = {"T1": t.get("T1_shorts"), "T2": t.get("T2_legal_completion"), "clean": t.get("clean_pass")}
        rows.append(f"| {b} | v4 | r{k} | {t.get('T1')} | {t.get('T2')} | {t.get('clean')} | {n} | {sh} | "
                    f"{(row.get('router') or {}).get('wall_s')} |")
        v4t2.append(t.get("T2"))
    ok = True
    for k in (1, 2):
        d = D / f"route/{b}-r{k}"
        row = json.loads((d / "row.json").read_text())
        n, sh = drc(d / "wd/routed_drc.json")
        rows.append(f"| {b} | v6 | r{k} | {row.get('T1')} | {row.get('T2')} | {row.get('clean')} | {n} | {sh} | {row.get('T5_runtime_s')} |")
        ok &= row.get("T1") == 0 and sh == 0 and row.get("T2") is not None and row["T2"] >= min(v4t2) - 0.03
    r5[b] = {"ok": bool(ok), "v4_min_T2": min(v4t2)}
(D / "route_table.md").write_text("\n".join(rows) + "\n")
print(json.dumps(r5))
print("\n".join(rows))
