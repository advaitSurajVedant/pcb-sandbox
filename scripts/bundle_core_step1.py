"""pcb-bcvs core step 1: run the core alone on boards, DRC the result, print a markdown row per board.
usage (system python3): scripts/bundle_core_step1.py <board_id> [...]   -> runs/builder/bundle-core/step1/<id>/
Errors on core copper = DRC violations of type clearance/shorting/track-width/edge... that involve a track
(informational; pre-existing input errors are subtracted by running the same DRC on the input)."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/bundle-core/step1"
TRACK_TYPES = {"clearance", "shorting_items", "track_width", "copper_edge_clearance", "hole_clearance",
               "via_dangling", "track_dangling", "tracks_crossing", "items_not_allowed", "text_height"}


def drc(pcb, rpt):
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error",
                    "--output", str(rpt), str(pcb)], capture_output=True, text=True)
    try:
        return json.loads(Path(rpt).read_text()).get("violations", [])
    except Exception:
        return None


def main(ids):
    for bid in ids:
        src = ROOT / "runs/suites/dev-v2" / bid / "input.kicad_pcb"
        wd = OUT / bid
        wd.mkdir(parents=True, exist_ok=True)
        dst = wd / "core.kicad_pcb"
        r = subprocess.run([sys.executable, "-m", "router.bundle_core", str(src), str(dst), "300", "0", "--core-only"],
                           capture_output=True, text=True, cwd=ROOT)
        try:
            st = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            print(f"| {bid} | FAIL | {r.stderr[-200:]!r} |")
            continue
        base = drc(src, wd / "drc_in.json")
        out = drc(dst, wd / "drc_core.json")
        key = lambda v: (v["type"], json.dumps(v["items"][0].get("pos"), sort_keys=True) if v.get("items") else "")
        base_k = {key(v) for v in (base or [])}
        new = [v for v in (out or []) if key(v) not in base_k]
        by = {}
        for v in new:
            by[v["type"]] = by.get(v["type"], 0) + 1
        st.update(board=bid, new_drc=len(new), new_drc_types=by, drc_ok=out is not None)
        (wd / "stats.json").write_text(json.dumps(st))
        print("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            bid.replace("pcbench__", "")[:34], st.get("conns"), st.get("ribbon_conns"), st.get("lane_conns"),
            st.get("direct_conns"), st.get("core_total"),
            {k: v for k, v in (st.get("left_reasons") or {}).items()}, st.get("dropped_stub"), by or 0,
            st.get("runtime_s")))


if __name__ == "__main__":
    main(sys.argv[1:])
