"""E202 (default off, nothing imports it but its launcher): E200's ribbons as MOVABLE wires. Lays the ribbons with
router/escape/e200_ribbons.py unchanged (it writes ordinary unlocked tracks, no fix/protect), then measures the merged board with
E201's measure (groups side by side, DSN wire types, DRC vs input).
usage: python router/escape/e202_movable.py <scorer input.kicad_pcb> <work_dir>   -> <work_dir>/bundles.kicad_pcb, step1.json"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def build(inp, work):
    inp, work = Path(inp).resolve(), Path(work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    out = work / "bundles.kicad_pcb"
    r = subprocess.run(["/usr/bin/python3", "router/escape/e200_ribbons.py", str(inp), str(out), str(work / "groups.json")],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("ribbons: " + r.stderr[-300:])
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), out.with_suffix(ext))
    return out, r.stdout.strip().splitlines()[-1]


if __name__ == "__main__":
    import e201_bundles_first as E
    o, line = build(sys.argv[1], sys.argv[2])
    print(line)
    E.measure(sys.argv[1], sys.argv[2])
