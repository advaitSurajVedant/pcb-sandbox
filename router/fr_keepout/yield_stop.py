"""E535: stop Freerouting between passes when a pass closes few connections, past half the board budget.
Off unless PCB_FR_YIELD_STOP=K (K = fewest connections a pass must close). Total budget unchanged: the time
Freerouting does not use stays with the stages after it (they plan from time.monotonic())."""
import os
import re
import signal
import subprocess
import time

PASS = re.compile(r"Auto-routing pass #(\d+) .*\((\d+) unrouted")


def k_from_env() -> int:
    try:
        return int(os.environ.get("PCB_FR_YIELD_STOP", "0") or 0)
    except ValueError:
        return 0


def should_stop(unrouted: list, elapsed_s: float, budget_s: float, k: int, half_frac: float = 0.5) -> bool:
    """unrouted: counts after each finished pass. Stop when past half_frac of the budget and the last pass
    closed fewer than k (needs two finished passes)."""
    if k <= 0 or len(unrouted) < 2 or elapsed_s < half_frac * budget_s:
        return False
    return unrouted[-2] - unrouted[-1] < k


def run(cmd, log_path, hard_timeout_s: float, budget_s: float, t0: float, k: int, cwd=None, half_frac: float = 0.5,
        grace_s: float = 90.0) -> dict:
    """Like subprocess.run(cmd, timeout=hard_timeout_s) with the stop rule. t0 = start of the board's budget
    (time.monotonic()). Returns {"exit": ok|killed|yield_stop, "passes": [...]}. On a stop it sends SIGTERM and
    waits up to grace_s for Freerouting to write its session."""
    info = {"exit": "ok", "passes": []}
    start = time.monotonic()
    with open(log_path, "w") as log:
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=cwd)
    seen = 0
    while p.poll() is None:
        time.sleep(1.0)
        now = time.monotonic()
        if now - start > hard_timeout_s:
            p.kill()
            p.wait()
            info["exit"] = "killed"
            return info
        try:
            found = PASS.findall(open(log_path, errors="replace").read())
        except OSError:
            continue
        if len(found) > seen:
            seen = len(found)
            info["passes"] = [int(u) for _, u in found]
            if should_stop(info["passes"], now - t0, budget_s, k, half_frac):
                info["stop_at_pass"], info["stop_elapsed_s"] = seen, round(now - t0, 1)
                p.send_signal(signal.SIGTERM)
                try:
                    p.wait(timeout=grace_s)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
                info["exit"] = "yield_stop"
                return info
    return info
