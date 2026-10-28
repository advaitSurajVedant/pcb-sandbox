"""E182: run Router v40 and the via-free plan side by side, each with the board's whole budget (minus a small scoring
reserve), Freerouting threads 1 each; keep the poured board that is legal first: fewer shorts, then rule errors
(solder-mask bridges excluded: the input's own), then open connections; ties keep v40.
CLI = fr_keepout's: python -m router.fr_keepout.e182_both <input> <output> <budget_s> <seed> [fr_keepout flags...]
Arms: v40 = PCB_WITH_RULES=1 (board rules copied, no plan path); plan = PCB_WITH_RULES=1 + PCB_E181_PLAN_ONLY=1.
Writes <output dir>/e182.json (keys of both arms, pick, times). Runs 2 Freerouting processes per board."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import os

ARMS = {"v40": {"PCB_WITH_RULES": "1"}, "plan": {"PCB_WITH_RULES": "1", "PCB_E181_PLAN_ONLY": "1"}}
BAD = 10 ** 9


RULE_FILES = ("designer.json", "rules.json", "required.json", "layout.json")


def suite_dir(out: Path):
    """E189: the board's suite folder runs/suites/<suite>/<board>/ (holds the designer list and rule files the run
    folder lacks). From env PCB_SUITE_BOARD_DIR, else from the output path .../runs/eval/<run>/<suite>/<board>/s<k>/
    (the repo root = the dir above that 'runs'), else None."""
    e = os.environ.get("PCB_SUITE_BOARD_DIR")
    if e:
        return Path(e)
    ps = list(out.resolve().parents)
    for i, d in enumerate(ps):
        if d.name == "eval" and d.parent.name == "runs" and i >= 4:
            board, suite = ps[i - 3], ps[i - 2]
            return d.parent / "suites" / suite.name / board.name
    return None


def _start(name, w, inp, b, seed, flags, sdir=None):
    w.mkdir(parents=True, exist_ok=True)
    for f in inp.parent.iterdir():  # the board, its project/rules files and the designer lists travel with it
        if f.name.startswith(inp.stem + "."):
            shutil.copyfile(f, w / ("input." + f.name.split(".", 1)[1]))
    if sdir is not None:  # rule files the run folder lacks come from the board's own suite folder
        for suf in RULE_FILES:
            if not (w / ("input." + suf)).exists() and (sdir / ("input." + suf)).is_file():
                shutil.copyfile(sdir / ("input." + suf), w / ("input." + suf))
    return subprocess.Popen(
        [sys.executable, "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
         str(int(b)), seed] + flags, env=dict(os.environ, **ARMS[name]), stdout=open(w / "log.json", "w"),
        stderr=open(w / "err.log", "w"))


def key(w: Path):
    """(shorts, rule errors, opens) of the arm's poured board, scored under the board's own rules; lower is better."""
    from eval import metrics
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    import autopsy as A
    src = w / "rules-in" if (w / "rules-in").is_dir() else w
    sc = w / "score"
    sc.mkdir(exist_ok=True)
    for f in src.iterdir():
        if f.name.startswith("input.") and f.is_file():
            shutil.copyfile(f, sc / f.name)
            if not f.name.endswith(".kicad_pcb"):
                shutil.copyfile(f, sc / ("routed." + f.name.split("input.", 1)[1]))
    shutil.copyfile(w / "input.kicad_pcb", sc / "input.kicad_pcb")
    shutil.copyfile(w / "routed.kicad_pcb", sc / "routed.kicad_pcb")
    o = metrics.tiers(str(sc / "input.kicad_pcb"), str(sc / "routed.kicad_pcb"), runtime_s=None)
    if o.get("T1_shorts") is None:
        raise RuntimeError("not scored: " + str(o.get("detail", {}).get("error"))[:150])
    errs = o.get("detail", {}).get("error_types") or {}
    rule_n = sum(n for k, n in errs.items() if k != "solder_mask_bridge") if isinstance(errs, dict) else o["T3_drc_errors"]
    a = A.autopsy(str(sc / "routed.kicad_pcb"), str(sc / "input.kicad_pcb"), crossings_budget=0.1)
    return (o["T1_shorts"], rule_n, a["opens"])


def main(a: list[str]) -> int:
    inp, out, budget, seed = Path(a[0]), Path(a[1]), float(a[2]), a[3]
    flags = a[4:]
    t0 = time.monotonic()
    reserve = min(120.0, max(30.0, 0.03 * budget))  # scoring both boards
    b = max(10.0, budget - reserve)
    work = out.parent / "e182_arms"
    sdir = suite_dir(out)
    procs = {n: _start(n, work / n, inp, b, seed, flags, sdir) for n in ARMS}
    for p in procs.values():
        p.wait()
    keys, best = {}, None
    for n in ARMS:  # v40 first: wins ties
        if not (work / n / "routed.kicad_pcb").exists():
            continue
        try:
            keys[n] = key(work / n)
        except Exception as ex:  # a scoring failure must not lose the board
            keys[n + "_err"] = repr(ex)[:200]
            continue
        if best is None or keys[n] < keys[best]:
            best = n
    if best is None:
        best = next((n for n in ARMS if (work / n / "routed.kicad_pcb").exists()), None)
    if best is not None:
        shutil.copyfile(work / best / "routed.kicad_pcb", out)
        st = work / best / "stages"
        if st.exists():
            shutil.rmtree(out.parent / "stages", ignore_errors=True)
            shutil.copytree(st, out.parent / "stages")
    info = {"router": "fr-keepout-e182", "pick": best, "keys": keys, "arm_budget_s": b,
            "elapsed_s": round(time.monotonic() - t0, 1)}
    (out.parent / "e182.json").write_text(json.dumps(info))
    print(json.dumps(info))
    return 0 if best else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
