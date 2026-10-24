"""python3 -m router.bundle_core <input.kicad_pcb> <output.kicad_pcb> [budget_s] [seed] [--core-only]

Core step 2: the core draws what it can (ribbon lanes, direct and via routes), then the champion's pipeline
(fr-keepout v40 command) finishes the board with the core copper already in the input. --core-only writes the
core copper alone (what scripts/bundle_core_step1.py measures). Prints one JSON line."""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from router.fr_keepout import plan_input
from . import core, corridor, ribbons, write, yielding
from .ids import board_ids

# hand-off base: fr-keepout version 40 (git show da9944fc:router/candidates/fr-keepout.json)
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
CORE_SHARE = 0.25  # of the budget at most for the core


def find_required(src):
    for n in board_ids(src):
        r = plan_input.required_path(n)
        if r:
            return r
    return None


def _score(path, src):
    r = subprocess.run(["uv", "run", "python", "-m", "router.bundle_core.score_cli", str(path), str(src)],
                       capture_output=True, text=True, timeout=400)
    return json.loads(r.stdout.strip().splitlines()[-1])


def yield_pass(src, dst, lanes, vias, budget, t0, seed, made, st):
    """Option B (step 12): see yielding.py. Returns the number of core lanes that yielded and were kept out."""
    left = budget - (time.monotonic() - t0) - 10.0
    if left < yielding.MIN_LEFT_S:
        st["yield_skip"] = "time %.0f" % left
        return 0
    sc0 = _score(dst, src)
    opens = [(tuple(a), tuple(b)) for a, b in sc0["opens"]]
    if not opens:
        return 0
    nets = yielding.pick(yielding.blocking_nets(opens, lanes, vias), lanes, made)
    st["yield_opens"] = len(opens)
    if not nets:
        return 0
    mid2 = dst.with_name("yield_stage.kicad_pcb")
    out2 = dst.with_name("yield_out.kicad_pcb")
    yielding.strip_nets(dst, mid2, nets)
    for ext in (".kicad_pro", ".kicad_dru"):
        if src.with_suffix(ext).exists():
            shutil.copyfile(src.with_suffix(ext), mid2.with_suffix(ext))
            shutil.copyfile(src.with_suffix(ext), out2.with_suffix(ext))
    left = budget - (time.monotonic() - t0) - 5.0
    subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(mid2), str(out2), str(int(left)), seed] + V40,
                   capture_output=True, text=True)
    if not out2.exists():
        return 0
    s0 = sc0["score"]
    s1 = _score(out2, src)["score"]
    st["yield_scores"] = [list(s0), list(s1), nets[:6]]
    if tuple(s1) < tuple(s0):
        shutil.copyfile(out2, dst)
        return sum(1 for ln in lanes if ln["net"] in nets)
    return 0


def main(argv):
    t0 = time.monotonic()
    a = [x for x in argv[1:] if not x.startswith("--")]
    core_only = "--core-only" in argv
    ribbons.WIDE = "--wide" in argv
    corridor.OPEN_SPACE_COST = "--open-space-cost" in argv
    core.TRAFFIC_PLAN = "--traffic-plan" in argv
    src, dst = Path(a[0]), Path(a[1])
    budget = float(a[2]) if len(a) > 2 else 300.0
    seed = a[3] if len(a) > 3 else "0"
    req = find_required(src)
    lanes, st = core.plan(src, req, CORE_SHARE * budget)
    vias = st.pop("vias", [])
    mid = dst if core_only else dst.with_name("core_stage.kicad_pcb")
    write.write_lanes(src, mid, lanes, vias, st.get("via_dims"))
    for ext in (".kicad_pro", ".kicad_dru"):
        if src.with_suffix(ext).exists():
            shutil.copyfile(src.with_suffix(ext), mid.with_suffix(ext))
            shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
    st["tracks_written"] = sum(len(ln["poly"]) - 1 for ln in lanes)
    if not core_only:
        left = max(budget - (time.monotonic() - t0), 30.0)
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(mid), str(dst), str(int(left)), seed] + V40,
                           capture_output=True, text=True)
        st["handoff_rc"] = r.returncode
        if r.returncode != 0 or not dst.exists():
            shutil.copyfile(mid, dst)  # never lose the core copper
            st["handoff_failed"] = (r.stderr or "")[-200:]
    st["yielded"] = 0
    if not core_only and dst.exists() and "--yield" in argv:  # opt-in: step 12 found no gain
        try:
            st["yielded"] = yield_pass(src, dst, lanes, vias, budget, t0, seed, int(st.get("core_total", 0)), st)
        except Exception as e:  # optional pass: never lose the routed board to it
            st["yield_error"] = f"{type(e).__name__}: {str(e)[:150]}"
    if not core_only and dst.exists():
        try:
            pro = json.loads(src.with_suffix(".kicad_pro").read_text())
            mh = float(pro["board"]["design_settings"]["rules"]["min_through_hole_diameter"])
            st["drills_fixed"] = write.fix_drills(dst, mh) if mh > 0 else 0
        except Exception:
            pass
    found, made =int(st.get("ribbon_conns", 0)), int(st.get("core_total", 0))
    why = dict(st.get("left_reasons") or {})
    rest = found - made - sum(why.values())
    if rest > 0:
        why["not_placed_in_corridor"] = rest
    print("BUNDLE_CORE_SUMMARY " + json.dumps({"found": found, "made": made, "handed_off": why, "yielded": st.get("yielded", 0),
                                                "req": "list" if req else "proxy"}))
    print(json.dumps(st))


if __name__ == "__main__":
    main(sys.argv)
