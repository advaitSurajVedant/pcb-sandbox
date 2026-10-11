"""pcb-sw8s: one board. Rebuild the fallback input from stored files with the router's own functions (no
Freerouting), check the witness (DRC counts == record fallback.before), then 5 stock + 5 island replays of
fallback(). Pinned to CPUs 8-15, 24-31. Writes runs/builder/fallback-reach/rows/<suite>__<board>.json.
usage: fb_reach_board.py <suite> <board> [reps=5] [--rebuild-only]"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/fallback-reach"
CPUS = set(range(8, 16)) | set(range(24, 32))
DEADLINE_CAP_S = float(os.environ.get("FB_DEADLINE_S", "30"))
ROWS = os.environ.get("FB_ROWS", "rows")


def rebuild(src: Path, rec: dict, scratch: Path) -> dict:
    """Return {out, input, how, notes}. Mirrors router/fr_keepout/__main__.py:89-118 after the first import."""
    from eval import kicad_py
    from router.fr_keepout import keepout, legalize, stitch, stub
    fw = src / "fr-work"
    w = scratch / "fr-work"
    if w.exists():
        shutil.rmtree(w)
    shutil.copytree(fw, w)
    inp = w / "input.kicad_pcb"
    out = scratch / "out.kicad_pcb"
    board, ses = w / "board.kicad_pcb", w / "board.ses"
    rounds = (rec.get("reroute") or {}).get("rounds") or []
    acc = [i for i, r in enumerate(rounds) if r.get("accepted")]
    notes = {}
    if acc:
        n = acc[-1]
        shutil.copyfile(w / f"p2-out-{n}.kicad_pcb", out)
        notes["how"] = f"p2-out-{n}"
    else:
        kicad_py.run("import-ses", board, ses, out)
        lg = legalize.legalize(out, inp)
        lg.pop("spots", None)
        st = legalize.clear_starved(out, board, ses, inp)
        st.pop("spots", None)
        notes["how"] = "import"
        notes["legalize_deleted"] = lg["deleted"]
        notes["starved_deleted"] = st["deleted"]
        if st["deleted"]:
            legalize.legalize(out, inp)
    for ext in (".kicad_pro",):
        for cand in (w / f"p2-out-{acc[-1]}.kicad_pro" if acc else None, board.with_suffix(ext)):
            if cand is not None and cand.exists():
                shutil.copyfile(cand, out.with_suffix(ext))
                break
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    sb = rec.get("stub") or {}
    if isinstance(sb, dict) and (sb.get("tried") or sb.get("added")):
        notes["stub"] = stub.stub_starved(out, inp, minima["min_track_width"], time.monotonic() + 120)
        notes["stub"] = {k: notes["stub"].get(k) for k in ("before", "added", "tried")}
    sc = rec.get("stitch") or {}
    if isinstance(sc, dict) and (sc.get("tried") or sc.get("added")):
        try:
            r = stitch.stitch(out, inp, time.monotonic() + 120, w)
            notes["stitch"] = {k: r.get(k) for k in ("tried", "added", "before", "after")}
        except Exception as e:  # noqa: BLE001
            notes["stitch"] = {"error": type(e).__name__}
    return {"out": out, "input": inp, **notes}


def witness(out: Path, inp: Path) -> list:
    from eval import drc, metrics
    from router.fr_keepout import reroute
    r = drc.run(out, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    return list(reroute.gate_score(r, r["unconnected"]))


def replay(built: dict, mode: str, k: int, scratch: Path, deadline_s: float) -> dict:
    from router.fr_keepout import fallback
    d = scratch / f"rep-{mode}{k}"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    out = d / "out.kicad_pcb"
    shutil.copyfile(built["out"], out)
    pro = built["out"].with_suffix(".kicad_pro")
    if pro.exists():
        shutil.copyfile(pro, out.with_suffix(".kicad_pro"))
    fallback.GRIDROUTE = ROOT / ("scripts/gridroute_island.py" if mode == "island" else "router/fr_keepout/gridroute.py")
    t = time.monotonic()
    try:
        info = fallback.fallback(out, built["input"], time.monotonic() + deadline_s)
    except Exception as e:  # noqa: BLE001
        shutil.rmtree(d, ignore_errors=True)
        return {"mode": mode, "k": k, "error": f"{type(e).__name__}: {str(e)[:100]}"}
    s = round(time.monotonic() - t, 1)
    a = info.get("after") or [None, None, None]
    shutil.rmtree(d, ignore_errors=True)
    return {"mode": mode, "k": k, "added": info.get("added"), "tried": info.get("tried"),
            "routed_fail": info.get("routed_fail"), "before": info.get("before"),
            "after": [a[0], a[2], a[1]],  # [shorts, errors, unconnected]
            "s": s, "deadline_hit": bool(info.get("stopped"))}


def main():
    suite, board = sys.argv[1], sys.argv[2]
    reps = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 5
    os.sched_setaffinity(0, CPUS)
    os.environ.pop("FR_KEEPOUT_KEEP", None)
    ent = next(e for e in json.loads((OUT / "list.json").read_text()) if e["suite"] == suite and e["board"] == board)
    src = ROOT / ent["dir"]
    log = src / ("router.log" if suite == "place-v1" else "candidate.log")
    rec = [json.loads(x) for x in log.read_text(errors="replace").splitlines() if x.startswith("{")][-1]
    scratch = OUT / "work" / f"{suite}__{board}"
    scratch.mkdir(parents=True, exist_ok=True)
    row = {"suite": suite, "board": board, "tried": ent["tried"], "record_before": ent["before"]}
    t = time.monotonic()
    try:
        built = rebuild(src, rec, scratch)
        w = witness(built["out"], built["input"])
    except Exception as e:  # noqa: BLE001
        row.update(witness="error", error=f"{type(e).__name__}: {str(e)[:150]}")
        (OUT / ROWS).mkdir(exist_ok=True)
        (OUT / ROWS / f"{suite}__{board}.json").write_text(json.dumps(row))
        print(json.dumps(row))
        return
    row["rebuilt"] = w
    row["rebuild_s"] = round(time.monotonic() - t, 1)
    row["how"] = {k: v for k, v in built.items() if k not in ("out", "input")}
    row["witness"] = "pass" if w == ent["before"] else "fail"
    if row["witness"] == "pass" and "--rebuild-only" not in sys.argv:
        fb = rec["fallback"]
        left = None
        if fb.get("end_left_s") is not None:
            left = fb["end_left_s"] + fb.get("drc0_s", 0) + sum(b.get("s", 0) for b in fb.get("batches", [])) \
                + (fb.get("cleanup") or {}).get("s", 0)
        row["deadline_s"] = round(min(DEADLINE_CAP_S, left), 1) if left is not None else DEADLINE_CAP_S
        row["deadline_from"] = "record end_left_s" if left is not None else "default 30"
        row["replays"] = []
        for k in range(reps):
            for mode in ("stock", "island"):
                row["replays"].append(replay(built, mode, k, scratch, row["deadline_s"]))
    shutil.rmtree(scratch / "fr-work", ignore_errors=True)
    (OUT / ROWS).mkdir(exist_ok=True)
    (OUT / ROWS / f"{suite}__{board}.json").write_text(json.dumps(row))
    print(json.dumps({k: row[k] for k in ("suite", "board", "witness", "rebuilt", "record_before")}))


if __name__ == "__main__":
    main()
