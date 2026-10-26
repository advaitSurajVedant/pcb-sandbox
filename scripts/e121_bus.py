"""E121 part A: bus pass (core-only) on 120-channel with PCB_E119=1 PCB_E121=1 (all sealed pads' in-pad vias first).
usage: /usr/bin/python3 scripts/e121_bus.py [budget_s] -> runs/builder/e121/bus_nohint.json"""
import collections, json, os, re, subprocess, sys, time
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox")
src = ROOT / "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0"
des = ROOT / "runs/builder/e077/e106run106/kitspace_120-channel-test-board/arm8/input.kicad_pcb"
O = ROOT / "runs/builder/e121/bus_nohint"; O.mkdir(parents=True, exist_ok=True)
budget = sys.argv[1] if len(sys.argv) > 1 else "150"


def nets_of(txt):
    names = dict(re.findall(r'\(net (\d+) "([^"]*)"\)', txt))
    laid = set()
    for m in re.finditer(r"\((?:segment|via)\b(?:[^\n]*\n){1,8}?\s*\(net (\d+)\)", txt):
        laid.add(names.get(m.group(1), m.group(1)))
    return laid


for ext in (".kicad_pro", ".kicad_dru"):
    if (src / ("input" + ext)).is_file():
        (O / ("core" + ext)).write_bytes((src / ("input" + ext)).read_bytes())
tr = O / "trace.jsonl"; tr.unlink(missing_ok=True)
lg = O / "vip.jsonl"; lg.unlink(missing_ok=True)
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_CORE_EXP_MULT="16", PCB_CORE_TRACE=str(tr), PCB_E119="1",
           PCB_E121="1", PCB_E119_LOG=str(lg))
env.pop("PCB_E119_DES", None)
t = time.time()
r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", str(src / "input.kicad_pcb"), str(O / "core.kicad_pcb"),
                    budget, "0", "--core-only"], capture_output=True, text=True, cwd=ROOT, env=env, timeout=1800)
sec = time.time() - t
(O / "stdout.txt").write_text(r.stdout[-20000:] + "\n--ERR--\n" + r.stderr[-5000:])
summ = [x[:600] for x in r.stdout.splitlines() if "BUNDLE_CORE_SUMMARY" in x]
subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
                str(O / "drc.json"), str(O / "core.kicad_pcb")], capture_output=True, timeout=500)
viol = json.load(open(O / "drc.json"))["violations"]
types = collections.Counter(v["type"] for v in viol)
cap = json.load(open(ROOT / "runs/builder/e113/cap.json"))["rows"]
s59 = sorted(n for n, v in cap.items() if v["in59"])
txt = (O / "core.kicad_pcb").read_text()
laid = nets_of(txt)
drcn = collections.Counter()
for v in viol:
    for it in v.get("items", []):
        s = it.get("description", "")
        if "[" in s and "]" in s:
            drcn[s[s.index("[") + 1:s.rindex("]")]] += 1
reasons = collections.Counter()
trr = {}
if tr.exists():
    for ln in tr.read_text().splitlines():
        j = json.loads(ln); trr.setdefault(j["net"], []).append(j["reason"])
for n in s59:
    if n not in laid:
        reasons[(trr.get(n) or ["none"])[-1]] += 1
vip = [json.loads(l) for l in lg.read_text().splitlines()] if lg.exists() else []
pre = [v for v in vip if v.get("e121")]
out = {"seconds": round(sec), "summary": summ, "laid59": sum(n in laid for n in s59),
       "laid59_clean": sum(n in laid and not drcn[n] for n in s59), "drc_total": len(viol), "drc_types": dict(types),
       "notlaid_reasons": dict(reasons), "vias_total": txt.count("(via"),
       "e121_sealed": len(pre), "e121_placed": sum(1 for v in pre if v.get("placed")),
       "e121_refusals": dict(collections.Counter(k for v in pre if not v.get("placed") for k in v.get("refused", {})))}
json.dump(out, open(ROOT / "runs/builder/e121/bus_nohint.json", "w"), indent=1)
print(json.dumps(out)[:900])
