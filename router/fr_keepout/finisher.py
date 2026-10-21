"""pcb-bcw0 step 1: our own finishing step, opt-in (v34 unchanged unless called).

Takes a routed board (a stored route plus its .kicad_pro/.kicad_dru beside it), tries a legal grid path for each open
connection (fallback.fallback: gridroute.py A* at the rule set's width/clearance, all copper as obstacles; batches
are DRC-checked and only added items that error are removed), and writes one log line:
    finisher: opens_in=.. paths=.. added=.. errors_out=.. s=..

    python3 -m router.fr_keepout.finisher IN_DIR OUT_DIR [--budget-s 240]   (IN_DIR holds routed.kicad_pcb)
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path


def finish_line(info: dict, secs: float) -> str:
    """One log line from fallback.fallback's info ('before'/'after' = (shorts, opens, errors))."""
    before, after = info.get("before") or (0, 0, 0), info.get("after") or (0, 0, 0)
    paths = sum(b.get("n", 0) for b in info.get("batches", [])) - info.get("routed_fail", 0)
    mid = ""
    if "bundle_kept" in info or "wire_kept" in info:
        mid = f" bundle_kept={info.get('bundle_kept', 0)} wire_kept={info.get('wire_kept', 0)}"
    return (f"finisher: opens_in={before[1]} paths={max(paths, 0)}{mid} added={info.get('added', 0)} "
            f"errors_out={after[2]} s={secs:.0f}")


def bundle_moves(out: Path, deadline: float, info: dict, open_first: bool = False) -> None:
    """After the path pass, for the opens still left: bundle_ripup (rip a whole blocking bundle, route the open
    first, re-route the bundle in its order), then ripup.ripup (single wires). Each attempt is kept only if shorts
    and errors do not rise and opens fall, else `out` stays byte-identical. Fills info['bundle_kept'|'wire_kept']
    and info['bundle_ripup'|'wire_ripup'] (attempt details); info['after'] is refreshed."""
    from router.fr_keepout import bundle_ripup, bundles, reroute, ripup
    out = Path(out)
    work = out.parent / "fin-work"
    work.mkdir(exist_ok=True)
    score = lambda p: reroute._score(p, out, work)  # noqa: E731
    try:
        bd = bundles.compute_sub(out)
        r = bundle_ripup.bundle_ripup(out, out, work, deadline, bd)
        info["bundle_ripup"] = r
        info["bundle_kept"] = r.get("kept", 0)
        r = ripup.ripup(out, out, work, deadline, score, open_first=open_first)
        info["wire_ripup"] = r
        info["wire_kept"] = r.get("kept", 0)
        sc = score(out)
        info["after"] = tuple(sc)
    except Exception as e:  # noqa: BLE001 - optional pass; the board stays as the last kept state
        info["bundle_error"] = f"{type(e).__name__}: {str(e)[:150]}"


def finish(in_dir: Path, out_dir: Path, budget_s: float = 240.0, moves: bool = False,
           open_first: bool = False) -> dict:
    from router.fr_keepout import fallback
    in_dir, out_dir = Path(in_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in in_dir.iterdir():
        if f.name.startswith("routed.") and f.suffix in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            shutil.copyfile(f, out_dir / f.name)
    out = out_dir / "routed.kicad_pcb"
    fallback.GRID_RULES = fallback.GRID_NET_WIDTH = fallback.GRID_LEGAL = fallback.GRID_FINE = True
    fallback.MAX_TRIES = 200
    t0 = time.monotonic()
    info = fallback.fallback(out, out, t0 + budget_s)
    if moves:
        info["before_moves"] = info.get("after")
        bundle_moves(out, t0 + 2 * budget_s, info, open_first)
    secs = time.monotonic() - t0
    info["line"] = finish_line(info, secs)
    info["s"] = round(secs, 1)
    return info


def finish_inplace(out: Path, budget_s: float) -> dict:
    """Finish the routed board at `out` in place (its .kicad_pro/.kicad_dru beside it)."""
    from router.fr_keepout import fallback
    fallback.GRID_RULES = fallback.GRID_NET_WIDTH = fallback.GRID_LEGAL = fallback.GRID_FINE = True
    fallback.MAX_TRIES = 200
    t0 = time.monotonic()
    info = fallback.fallback(Path(out), Path(out), t0 + budget_s)
    secs = time.monotonic() - t0
    info["line"] = finish_line(info, secs)
    info["s"] = round(secs, 1)
    return info


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("in_dir")
    ap.add_argument("out_dir")
    ap.add_argument("--budget-s", type=float, default=240.0)
    ap.add_argument("--moves", action="store_true", help="after the path pass: bundle moves, then wire rip-up")
    ap.add_argument("--open-first", action="store_true",
                    help="with --moves: wire rip-up re-routes the open first and rips at most 2 nets (pcb-bcw0 step 4)")
    a = ap.parse_args(argv)
    info = finish(Path(a.in_dir), Path(a.out_dir), a.budget_s, a.moves, a.open_first)
    (Path(a.out_dir) / "finisher.json").write_text(json.dumps(info, default=str))
    with open(Path(a.out_dir) / "candidate.log", "a") as f:
        f.write(info["line"] + "\n")
    print(info["line"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
