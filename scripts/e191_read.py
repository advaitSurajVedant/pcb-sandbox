"""E191 read: per board the 3 default opens (E185 row + r1 + r2), explicit 50, the 3 at 100, shorts and DRC errors; then
NOISE / ARTIFACT / GO. Runs on the E185 rows alone (missing new rows are skipped). One JSON line; full in runs/builder/e191/read.json."""
import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
from e191_noise import BOARDS, OUT  # noqa: E402

E185 = root / "runs/builder/e185/rows"


def row(p):
    try:
        r = json.loads(Path(p).read_text())
        return None if "error" in r else r
    except Exception:
        return None


def get(board, arm):
    """list of rows for an arm: the E185 row, then repeats r1, r2"""
    ps = [E185 / f"{board}__{arm}.json"] + [OUT / f"r{k}/rows/{board}__{arm}.json" for k in (1, 2)]
    return [r for r in map(row, ps) if r]


def main():
    per, sd, sg, sbad = {}, 0, 0, 0
    nart, nart_ok, go_n, go_ok = 0, 0, 0, 0
    sum_spread = sum_gap = sum_100 = sum_def = 0
    for b in BOARDS:
        d, e, h = get(b, "default"), get(b, "50")[-1:] if (OUT / f"r1/rows/{b}__50.json").exists() else [], get(b, "100")
        do, ho = [r["opens"] for r in d], [r["opens"] for r in h]
        eo = [r["opens"] for r in e]
        per[b] = {"default": do, "explicit50": eo, "v100": ho,
                  "shorts": [r.get("shorts") for r in d + e + h], "drc": [r.get("drc") for r in d + e + h]}
        if len(do) >= 3 and len(ho) >= 3:
            spread = max(do) - min(do)
            gap = abs(sum(do) / 3 - sum(ho) / 3)
            sum_spread += spread; sum_gap += gap
            sum_def += sum(do) / 3; sum_100 += sum(ho) / 3
            per[b].update(spread=spread, gap=round(gap, 1))
            go_n += 1
            if max(ho[1:]) < sum(do) / 3:   # both repeats at 100 beat the default mean
                go_ok += 1
            if eo:
                nart += 1
                if eo[0] < min(do) - spread:
                    nart_ok += 1
        if do and ho:
            per[b]["new_shorts_or_drc_at_100"] = (max(r.get("shorts") or 0 for r in h) > max(r.get("shorts") or 0 for r in d)
                                                  or max(r.get("drc") or 0 for r in h) > max(r.get("drc") or 0 for r in d))
    if go_n < len(BOARDS) // 2 + 1 and not any(len(v["default"]) >= 3 for v in per.values()):
        verdict = "pending: new rows missing"
    elif sum_spread >= sum_gap:
        verdict = "NOISE"
    elif nart_ok >= 4:
        verdict = "ARTIFACT"
    elif go_ok >= 4 and (sum_def - sum_100) > 2 * sum_spread and not any(v.get("new_shorts_or_drc_at_100") for v in per.values()):
        verdict = "GO"
    else:
        verdict = "none (signal above noise, but no GO/ARTIFACT)"
    res = {"verdict": verdict, "summed_spread_default": sum_spread, "summed_gap_default_vs_100": round(sum_gap, 1),
           "boards_with_3_and_3": go_n, "artifact_boards": f"{nart_ok}/{nart}", "go_boards": f"{go_ok}/{go_n}", "per_board": per}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "read.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "per_board"} | {"opens": {b[:12]: [v["default"], v["explicit50"], v["v100"]] for b, v in per.items()}}))


if __name__ == "__main__":
    main()
