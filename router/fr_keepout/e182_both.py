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
import signal

ARMS = {"v40": {}, "plan": {"PCB_WITH_RULES": "1", "PCB_E181_PLAN_ONLY": "1"}}
BAD = 10 ** 9
RESERVE_FRAC, RESERVE_MAX = 0.03, 240.0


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
    shutil.rmtree(w, ignore_errors=True)  # a stale arm folder must not leak rule files into the v40 arm
    w.mkdir(parents=True, exist_ok=True)
    for f in inp.parent.iterdir():  # the board, its project/rules files and the designer lists travel with it
        if f.name.startswith(inp.stem + "."):
            shutil.copyfile(f, w / ("input." + f.name.split(".", 1)[1]))
    if sdir is not None and name != "v40":  # E195: the v40 arm runs in the folder plain v40 gets (no extra rule files); the plan arm's come from the suite folder
        for suf in RULE_FILES:
            if not (w / ("input." + suf)).exists() and (sdir / ("input." + suf)).is_file():
                shutil.copyfile(sdir / ("input." + suf), w / ("input." + suf))
    return subprocess.Popen(
        [sys.executable, "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
         str(int(b)), seed] + flags, env=dict(os.environ, **ARMS[name]), stdout=open(w / "log.json", "w"),
        stderr=open(w / "err.log", "w"), start_new_session=True)


def key(w: Path, sdir=None):
    """(shorts, rule errors, opens) of the arm's poured board, scored under the board's own rules; lower is better."""
    from eval import metrics
    src = w / "rules-in" if (w / "rules-in").is_dir() else w
    sc = w / "score"
    sc.mkdir(exist_ok=True)
    for f in src.iterdir():
        if f.name.startswith("input.") and f.is_file():
            shutil.copyfile(f, sc / f.name)
            if not f.name.endswith(".kicad_pcb"):
                shutil.copyfile(f, sc / ("routed." + f.name.split("input.", 1)[1]))
    if sdir is not None:  # scoring always sees the board's own rule files (what the Referee reads), whichever arm
        for suf in RULE_FILES:
            if (sdir / ("input." + suf)).is_file():
                shutil.copyfile(sdir / ("input." + suf), sc / ("input." + suf))
                shutil.copyfile(sdir / ("input." + suf), sc / ("routed." + suf))
    shutil.copyfile(w / "input.kicad_pcb", sc / "input.kicad_pcb")
    shutil.copyfile(w / "routed.kicad_pcb", sc / "routed.kicad_pcb")
    o = metrics.tiers(str(sc / "input.kicad_pcb"), str(sc / "routed.kicad_pcb"), runtime_s=None)
    if o.get("T1_shorts") is None:
        raise RuntimeError("not scored: " + str(o.get("detail", {}).get("error"))[:150])
    return (o["T1_shorts"], -float(o["T2_legal_completion"] or 0.0), o["T3_drc_errors"])


def _kill(p):
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    p.wait()


def _score(w: Path, q, sdir=None):
    try:
        q.put((w.name, key(w, sdir), None))
    except Exception as ex:  # a scoring failure must not lose the board
        q.put((w.name, None, repr(ex)[:200]))


def main(a: list[str]) -> int:
    inp, out, budget, seed = Path(a[0]), Path(a[1]), float(a[2]), a[3]
    flags = a[4:]
    t0 = time.monotonic()
    reserve = min(RESERVE_MAX, max(30.0, RESERVE_FRAC * budget))  # scoring both boards (in parallel)
    b = max(10.0, budget - reserve)
    work = out.parent / "e182_arms"
    sdir = suite_dir(out)
    procs = {n: _start(n, work / n, inp, b, seed, flags, sdir) for n in ARMS}
    killed = []
    for n, p in procs.items():  # hard stop: each arm's process group dies at the arm budget
        try:
            p.wait(timeout=max(1.0, b - (time.monotonic() - t0)))
        except subprocess.TimeoutExpired:
            _kill(p)
            killed.append(n)
    done = [n for n in ARMS if (work / n / "routed.kicad_pcb").exists() and n not in killed]
    keys, best = {}, None
    if len(done) == 1:
        best = done[0]
    elif len(done) > 1:
        import multiprocessing as mp
        q = mp.Queue()
        ps = [mp.Process(target=_score, args=(work / n, q, sdir)) for n in done]
        for pr in ps:
            pr.start()
        left = max(5.0, budget - (time.monotonic() - t0) - 5.0)
        for _ in ps:
            try:
                n, k, err = q.get(timeout=left)
            except Exception:
                break
            if err:
                keys[n + "_err"] = err
            else:
                keys[n] = tuple(k)
            left = max(1.0, budget - (time.monotonic() - t0) - 5.0)
        for pr in ps:
            if pr.is_alive():
                pr.kill()
        for n in done:  # v40 first: wins ties
            if n in keys and (best is None or keys[n] < keys[best]):
                best = n
        if best is None:
            best = done[0]  # nothing scored in time: the v40 arm's board
    if best:  # E196: the pick goes to the output path, with the files the plain router leaves beside it
        wb = work / best
        for f in wb.iterdir():
            if f.is_file() and f.name.startswith("routed"):
                shutil.copyfile(f, out.parent / (out.stem + f.name[len("routed"):]))
        if (wb / "stages").is_dir():
            shutil.copytree(wb / "stages", out.parent / "stages", dirs_exist_ok=True)
    info = {"router": "fr-keepout-e182", "pick": best, "keys": {k: list(v) if not isinstance(v, str) else v for k, v in keys.items()}, "killed": killed, "arm_budget_s": b,
            "elapsed_s": round(time.monotonic() - t0, 1)}
    (out.parent / "e182.json").write_text(json.dumps(info))
    print(json.dumps(info))
    return 0 if best else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
