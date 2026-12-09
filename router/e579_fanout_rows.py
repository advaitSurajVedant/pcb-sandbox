"""E579 fanout read: v74 (control) v v75 (PCB_E579_FANOUT=1 inside the module), serial, one job. Own numbers, informational.
Dev rows: the dev-v2-rs2 suite input, the stored v74 wrapper budget. EXTRA rows: e581 r1 placed layouts of bobc / 120-ch,
budget from the e581 row, x2 per arm. Both arms: same input file, same flags/env (stored v74 cpu.json); only the module differs.
  --dry   import, print planned rows + argv diff of both arms, write runs/e579/dev_argv_diff.json; routes nothing
  (none)  run every row not in runs/e579/dev/dev_rows.jsonl (resumable)"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout.two_arm import score_arm  # noqa: E402

OUT = ROOT / "runs/e579/dev"
SUITE = ROOT / "runs/suites/dev-v2-rs2"
E581 = ROOT / "runs/e581/out/r1"
PS, CH, KA, P8 = ("pcbench__kitspace_PSLab", "pcbench__kitspace_120-channel-test-board",
                  "pcbench__karabas-nano_karabas-nano-revB", "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator")
BUDGET = {PS: 2034, CH: 1494, KA: 3714, P8: 2178, "bobc": 1110, "ch_own": 1494}   # stored v74 wrapper cmd / e581 rows
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
ENV = {"PCB_STAGES": "1", "PCB_FIN_STATIC": "1", "PCB_E190": "1", "PCB_E329": "1", "E329_PLAN_DIR": str(ROOT / "data/trunks")}
MOD = {"v74": "router.fr_keepout.v74", "v75": "router.fr_keepout.v75"}


def rows():
    r = []
    for k in (1, 2, 3):
        r += [(PS, k, a, "dev") for a in ("v74", "v75")]
    for b in (CH, KA, P8):
        r += [(b, 1, a, "dev") for a in ("v74", "v75")]
    for b in ("bobc", "ch_own"):
        for k in (1, 2):
            r += [(b, k, a, "extra") for a in ("v74", "v75")]
    return r


def inp_of(b):
    if b == "bobc":
        return E581 / "bobc_matrix_clock/placed.kicad_pcb"
    if b == "ch_own":
        return E581 / "kitspace_120-channel-test-board/placed.kicad_pcb"
    return SUITE / b / "input.kicad_pcb"


def spec(row):
    b, k, arm, kind = row
    out = OUT / f"{b.replace('pcbench__', '')}_r{k}_{arm}" / "routed.kicad_pcb"
    argv = [sys.executable, "-m", MOD[arm], str(inp_of(b)), str(out), str(BUDGET[b]), "0", *FLAGS]
    return argv, dict(ENV), out


def sha(p):
    return hashlib.sha1(Path(p).read_bytes()).hexdigest()[:10]


def main():
    dry = "--dry" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    rf = OUT / "dev_rows.jsonl"
    done = {(r["board"], r["run"], r["arm"]) for r in map(json.loads, rf.read_text().splitlines())} if rf.is_file() else set()
    if dry:
        miss = [str(inp_of(r[0])) for r in rows() if not inp_of(r[0]).is_file()]
        a74, e74, _ = spec((PS, 1, "v74", "dev"))
        a75, e75, _ = spec((PS, 1, "v75", "dev"))
        diff = [(x, y) for x, y in zip(a74, a75) if x != y and "routed" not in x]
        d = {"n_rows": len(rows()), "missing_inputs": miss, "argv_diff_v74_v75": diff, "env_equal": e74 == e75,
             "env": e74, "flags": FLAGS, "budgets": BUDGET,
             "switch_in_v75": "PCB_E579_FANOUT" in (ROOT / "router/fr_keepout/v75.py").read_text(),
             "switch_in_v74": "PCB_E579_FANOUT" in (ROOT / "router/fr_keepout/v74.py").read_text(),
             "sha_extra": {b: sha(inp_of(b)) for b in ("bobc", "ch_own") if inp_of(b).is_file()},
             "eta_h": round(sum(BUDGET[r[0]] + 60 for r in rows()) / 3600, 1)}
        (ROOT / "runs/e579/dev_argv_diff.json").write_text(json.dumps(d, indent=1))
        print(json.dumps(d)[:900])
        return
    for i, row in enumerate(rows(), 1):
        b, k, arm, kind = row
        if (b, k, arm) in done:
            continue
        argv, env, out = spec(row)
        out.parent.mkdir(parents=True, exist_ok=True)
        e = dict(os.environ)
        e.pop("PCB_E579_FANOUT", None)
        e.pop("PCB_E143_VIA", None)
        e.update(env)
        t0 = time.time()
        with open(out.parent / "stdout.txt", "w") as fo, open(out.parent / "stderr.txt", "w") as fe:
            p = subprocess.Popen(argv, cwd=ROOT, env=e, stdout=fo, stderr=fe)
            try:
                p.wait(timeout=BUDGET[b] * 1.1 + 120)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
        secs = round(time.time() - t0, 1)
        inp = inp_of(b)
        sc = score_arm(str(inp), str(out)) if p.returncode == 0 else None
        vias = len(re.findall(r"^\s*\(via\b", out.read_text(), re.M)) if out.is_file() else None
        log = (out.parent / "stderr.txt").read_text() + (out.parent / "stdout.txt").read_text()
        rec = {"row": i, "board": b, "run": k, "arm": arm, "kind": kind, "rc": p.returncode, "input_sha": sha(inp),
               "opens": (sc or {}).get("opens"), "shorts": (sc or {}).get("shorts"), "drc_errors": (sc or {}).get("errors"),
               "vias": vias, "seconds": secs, "routed": str(out), "input": str(inp),
               "fanout_in_log": sorted(set(re.findall(r"E579[^\n]{0,60}", log)))[:3]}
        with open(rf, "a") as f:
            f.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main()
