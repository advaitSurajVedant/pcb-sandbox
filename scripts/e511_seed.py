"""E511: STAGED seed. Freerouting routes only the KK0-2 nets of the Aleste input (other pads stay as obstacles by being
left in the DSN's placement; their nets are removed from the network section), the SES is imported to a board, and the KK0-2
copper is written as a movable (type normal) plan in the data/trunks format.
usage: e511_seed.py <input.kicad_pcb> <outdir> <budget_s_of_board>  -> <outdir>/plan.json, <outdir>/stats.json
Time: stage-1 job timeout = 6% of the board budget (a share, not seconds)."""
import importlib.util, json, math, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import kicad_py, sexpr
from eval.baselines import freerouting as base
from router.fr_keepout import keepout, staged

KK = ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]
SHARE = 0.06


def main(inp, outdir, budget_s):
    inp, outdir = Path(inp).resolve(), Path(outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    import shutil
    board = outdir / "board.kicad_pcb"
    shutil.copyfile(inp, board)
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), board.with_suffix(ext))
    dsn, ses = outdir / "stage1.dsn", outdir / "stage1.ses"
    kicad_py.run("export-dsn", board, dsn)
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    items = keepout.netless_items(sexpr.parse_file(inp))
    text, _ = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(sexpr.parse_file(inp)))
    text, _ = keepout.power_layers_to_signal(text)
    text = keepout.clamp_dsn(keepout.patch_dsn(text, items), minima)
    dsn.write_text(staged.only_nets(text, set(KK)))
    jt = max(30, int(SHARE * budget_s))
    cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(base.THREADS), f"--router.job_timeout={base._hms(jt)}"]
    t0 = time.time()
    with open(outdir / "freerouting-stage1.log", "w") as log:
        try:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=jt + 60, cwd=outdir)
        except subprocess.TimeoutExpired:
            pass
    fr_s = round(time.time() - t0, 1)
    if not ses.exists() or ses.stat().st_size == 0:
        raise SystemExit("no SES")
    seeded = outdir / "seeded.kicad_pcb"
    kicad_py.run("import-ses", board, ses, seeded)
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    ap = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = ap; sp.loader.exec_module(ap)
    bb = ap.parse_board(seeded)
    nets = bb["nets"]
    ln = lambda i: "F.Cu" if i == 0 else "B.Cu"
    segs = [dict(net=nets[t[6]], layer=ln(t[5]), w=t[4], a=[t[0], t[1]], b=[t[2], t[3]], type="normal") for t in bb["tracks"] if nets[t[6]] in KK]
    vias = [dict(net=nets[v[4]], x=v[0], y=v[1], dia=v[2], drill=v[3], type="normal", hop=None) for v in bb["vias"] if nets[v[4]] in KK]
    (outdir / "plan.json").write_text(json.dumps(dict(stats={}, segments=segs, vias=vias, board_key="1efb10c525127ea8", board="Aleste")))
    st = dict(fr_s=fr_s, job_timeout_s=jt, segs=len(segs), vias=len(vias), fixed=0,
              mm={n[-3:]: round(sum(math.hypot(s["b"][0] - s["a"][0], s["b"][1] - s["a"][1]) for s in segs if s["net"] == n), 1) for n in KK})
    (outdir / "stats.json").write_text(json.dumps(st))
    print(json.dumps(st))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]))
