"""E356 step 4: arm SL = SR, then every group the 0.25 mm grid could not lay (w_none / no_path) is retried on a 0.125 mm grid
inside a 12 mm window around its pins (lane_ribbon_lay E356_BOX / E356_GROUP / E356_PRE). Rows: runs/builder/e356/sl/rows.jsonl.
python3 router/e356_sl.py --arms SR,SL --boards a,b [--procs 5]"""
import sys, json, os, subprocess, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e346_run as e
from router import e338_lay_search as m

m.OUT = m.ROOT / "runs/builder/e356/sl"
m.ARMS["SL"] = dict(m.ARMS["SR"], E356_SL="1")
WIN = 12.0
_real = subprocess.run


class _Shim:
    DEVNULL = subprocess.DEVNULL
    TimeoutExpired = subprocess.TimeoutExpired
    PIPE = subprocess.PIPE

    @staticmethod
    def run(args, **kw):
        env = kw.get("env", {})
        if "lane_ribbon_lay" not in " ".join(args) or env.get("E356_SL") != "1":
            return _real(args, **kw)
        t0 = time.time(); cap = kw.get("timeout", 1500)
        src, dst = args[-2], args[-1]
        fo = kw["stdout"]
        r = _real(args, **dict(kw, stdout=subprocess.PIPE, text=True))
        lj = json.loads(r.stdout.strip().splitlines()[-1])
        tried = won = 0
        for gi, g in enumerate(lj["groups"]):
            if g.get("laid") or g.get("why") not in ("w_none", "no_path") or "ends" not in g:
                continue
            if time.time() - t0 > cap * 0.8:
                break
            x0, y0, x1, y1 = g["ends"]
            pre = Path(dst).with_suffix(".pre.json"); pre.write_text(json.dumps(lj["lanes"]))
            tmp = dst + ".p2.kicad_pcb"
            e2 = dict(env, E350_G="0.125", E356_BOX="%.3f,%.3f,%.3f,%.3f" % (x0 - WIN, y0 - WIN, x1 + WIN, y1 + WIN),
                      E356_GROUP=str(gi), E356_PRE=str(pre))
            tried += 1
            try:
                r2 = _real(args[:-2] + [src, tmp], **dict(kw, env=e2, stdout=subprocess.PIPE, text=True, timeout=max(30, cap - (time.time() - t0))))
                lj2 = json.loads(r2.stdout.strip().splitlines()[-1])
            except Exception:
                continue
            if lj2["groups"][gi].get("laid"):
                won += 1; lj = lj2; os.replace(tmp, dst)
                lj["groups"][gi]["sl_retry"] = True
        if not os.path.exists(dst):
            os.replace(src.replace("input", "x"), dst) if False else None
        lj["sl"] = dict(tried=tried, won=won, secs=round(time.time() - t0, 1))
        fo.write(json.dumps(lj) + "\n"); fo.flush()
        return r


_Shim.CalledProcessError = subprocess.CalledProcessError
m.subprocess = _Shim
if __name__ == "__main__":
    if "--cap" not in sys.argv:
        sys.argv += ["--cap", "1500"]
    m.main()
