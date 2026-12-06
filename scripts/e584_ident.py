"""E584: which placer VARIANT reproduces the picked ExG layout (byte sha)? Runs all 16 on the picked run's place/ dir.
Writes runs/e584/ident/<name>/placed.kicad_pcb and runs/e584/ident.json. Prints <=20 lines."""
import json, subprocess, sys, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, ".")
from router.e292_launch import VARIANTS

B = "OpenHardwareExG_Shield_OpenHardwareExG_Shield"
S = Path("runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2") / B
P = S / "place"
out = Path("runs/e584/ident"); out.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
target = sha(S / "placed.kicad_pcb")
req = str(P / "input.required.json")


def go(item):
    n, flags = item
    d = out / n; d.mkdir(exist_ok=True)
    cmd = [sys.executable, "-m", "router.place.placer", str(P / "input.kicad_pcb"), str(P / "fixed.json"),
           str(d / "placed.kicad_pcb"), "--budget-s", "120"] + [a.replace("{req}", req) for a in flags]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=200)
    f = d / "placed.kicad_pcb"
    return n, (sha(f) if f.is_file() else None), r.returncode


with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(go, VARIANTS))
match = [n for n, h, rc in res if h == target]
# also: is the picked file == the placed.kicad_pcb inside place/ ?
json.dump({"target": target, "match": match, "all": res, "place_dir_same": sha(P / "placed.kicad_pcb") == target},
          open("runs/e584/ident.json", "w"))
print("match", match, "place_dir_same", sha(P / "placed.kicad_pcb") == target)
for n, h, rc in res:
    print(n, rc, (h or "")[:8])
