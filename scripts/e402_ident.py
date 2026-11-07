"""E402 s1: whole-board identity put-back. usage: e402_ident.py <short> <k>  -> runs/builder/e402/<short>/r<k>/
Board = v63 run c2 routed board (nothing lifted); DSN via window_clip.clip_dsn with all nets kept and the pad snap;
Freerouting run as the router does (1 thread); prints json with kicad_unrouted, fr_start, fr_final, secs."""
import json, re, shutil, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_clip as W  # noqa: E402
import section_route3 as R3  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
import pcbnew  # noqa: E402

short, k = sys.argv[1], sys.argv[2]
name = R3.BOARDS[short]
src = R3.ROOT / "runs/eval/fr-keepout@v63-e14-c2/dev-v2-rs2" / name / "s0" / "routed.kicad_pcb"
w = R3.ROOT / "runs/builder/e402" / short / f"r{k}"
w.mkdir(parents=True, exist_ok=True)
cb = w / "board.kicad_pcb"
shutil.copyfile(src, cb)
F._sidecars(src, cb)
ku = len(F.opens(F.drc(cb)))
b = pcbnew.LoadBoard(str(cb))
nets = {str(n) for n in b.GetNetsByName().keys() if str(n)}
dsn, _ = W.clip_dsn(cb, w, nets)
t = time.time()
ses, cnt = W.fr(dsn, w, 30)
m = re.search(r"started with (\d+) unrouted", (w / "fr.log").read_text())
print(json.dumps({"board": short, "run": k, "kicad_unrouted": ku, "fr_start": int(m.group(1)) if m else None,
                  "fr_final": cnt, "secs": round(time.time() - t)}))
