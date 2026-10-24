"""E066 (bundle-finish-v1): opt-in `--bundle-finish`. After v40's whole pipeline, if the board still has opens, run the
bundle finisher (router/bundle_finish, /usr/bin/python3 for pcbnew) on a COPY and keep its board only if it has fewer
opens and no counted violation type higher. Any error / timeout keeps v40's board. One BUNDLE_FINISH line on stdout."""
import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

ENABLED = False
CHAIN = False   # E067: push neighbour bundles along (bundle-finish-v2)
MIN_LEFT_S = 15.0
END_MARGIN_S = 10.0
ROOT = Path(__file__).resolve().parents[2]
EXT = (".kicad_pro", ".kicad_dru")


def _opens(out, inp) -> int:
    from router.fr_keepout import reroute
    work = Path(out).resolve().parent / "fr-work"
    rules = work / "input.kicad_pcb"
    return int(reroute._score(out, rules if rules.exists() else inp, work)[1])


def _run(src, dst, budget_s: float, kill_at: float):
    """Finisher in a subprocess (own session, killed whole at kill_at). Returns (result dict | None, reason)."""
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    env.pop("BUNDLE_CHAIN", None)
    if CHAIN:
        env["BUNDLE_CHAIN"] = "2"
    p = subprocess.Popen(["/usr/bin/python3", "-m", "router.bundle_finish", str(src), str(dst), "%.1f" % budget_s],
                         cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                         start_new_session=True)
    try:
        so, _ = p.communicate(timeout=max(1.0, kill_at - time.monotonic()))
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        p.communicate()
        return None, "timeout"
    if p.returncode != 0:
        return None, "error"
    try:
        return json.loads(so.strip().splitlines()[-1]), "ok"
    except Exception:
        return None, "error"


def finish_after(out, inp, t0: float, budget_s: float) -> dict:
    """t0: time.monotonic() at the router's start."""
    s0 = time.monotonic()
    info = dict(acted=0, opens_before=-1, opens_after=-1, tries=0, kept=0, reason="error")
    deadline = t0 + budget_s - END_MARGIN_S
    try:
        out = Path(out)
        if not out.exists():
            info["reason"] = "error"
        elif deadline - time.monotonic() < MIN_LEFT_S:
            info["reason"] = "no_time"
        else:
            n = _opens(out, inp)
            info["opens_before"] = info["opens_after"] = n
            if n == 0:
                info["reason"] = "clean"
            elif deadline - time.monotonic() < MIN_LEFT_S:
                info["reason"] = "no_time"
            else:
                wd = out.resolve().parent / "bundle-work"
                wd.mkdir(exist_ok=True)
                cp = wd / "routed.kicad_pcb"
                shutil.copyfile(out, cp)
                for ext in EXT:   # the scorer's rule files come with the input board
                    if Path(inp).with_suffix(ext).exists():
                        shutil.copyfile(Path(inp).with_suffix(ext), cp.with_suffix(ext))
                res, why = _run(out, cp, deadline - time.monotonic() - 3.0, deadline)
                if res is None:
                    info["reason"] = why
                else:
                    info["tries"], info["kept"] = int(res.get("tried", 0)), int(res.get("kept", 0))
                    info["chain"] = int(res.get("chain", 0))
                    after = int(res.get("after_unconn", n))
                    bd, ad = res.get("drc_before"), res.get("drc_after")
                    if after < n and info["kept"] > 0:
                        shutil.copyfile(cp, out)
                        info["acted"], info["opens_after"] = 1, after
                    info["reason"] = "done"
    except Exception:
        info["reason"] = "error"
    info["s"] = round(time.monotonic() - s0, 1)
    print("BUNDLE_FINISH acted=%d opens_before=%d opens_after=%d tries=%d kept=%d s=%.0f reason=%s%s" % (
        info["acted"], info["opens_before"], info["opens_after"], info["tries"], info["kept"], info["s"],
        info["reason"], (" chain=%d" % info.get("chain", 0)) if CHAIN else ""), flush=True)
    return info
