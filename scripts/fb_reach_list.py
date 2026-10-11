"""pcb-sw8s: list boards of the two stored runs whose record has fallback.tried >= 1.
Writes runs/builder/fallback-reach/list.json; prints one JSON line {suite: [listed, total]}."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = {"place-v1": (ROOT / "runs/eval/joint-search-v2-place-v1-p1/place-v1", "router.log"),
        "dev-v2": (ROOT / "runs/eval/fr-keepout@v21-e6-aa1/dev-v2", "s0/candidate.log")}


def record(path: Path):
    for ln in reversed(path.read_text(errors="replace").splitlines()):
        if ln.startswith("{"):
            try:
                return json.loads(ln)
            except ValueError:
                return None
    return None


def main():
    out, cnt = [], {}
    for suite, (root, rel) in RUNS.items():
        n = tot = 0
        for d in sorted(root.iterdir()):
            f = d / rel
            if not f.exists():
                continue
            tot += 1
            r = record(f)
            fb = (r or {}).get("fallback") or {}
            if isinstance(fb, dict) and fb.get("tried", 0) >= 1:
                n += 1
                src = d if suite == "place-v1" else d / "s0"
                out.append({"suite": suite, "board": d.name, "dir": str(src.relative_to(ROOT)), "tried": fb["tried"],
                            "added": fb.get("added"), "routed_fail": fb.get("routed_fail"), "before": fb.get("before"),
                            "end_left_s": fb.get("end_left_s"), "has_reroute_accept": any(
                                r_.get("accepted") for r_ in ((r.get("reroute") or {}).get("rounds") or []))})
        cnt[suite] = [n, tot]
    p = ROOT / "runs/builder/fallback-reach"
    p.mkdir(parents=True, exist_ok=True)
    (p / "list.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(cnt))


main()
