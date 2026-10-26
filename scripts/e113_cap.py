"""E113: bus router alone on kitspace_120-channel-test-board at PCB_CORE_EXP_MULT 1,4,16; per net laid y/n, reason, nodes,
seconds; our DRC on each output. usage: /usr/bin/python3 scripts/e113_cap.py <mult> [budget_s]  (one multiplier per call)
then: python3 scripts/e113_cap.py table  -> runs/builder/e113/cap.json"""
import collections, json, os, re, subprocess, sys, time
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox")
B = "kitspace_120-channel-test-board"
src = ROOT / f"runs/builder/e077/e092run/{B}/arm0"
O = ROOT / "runs/builder/e113"
O.mkdir(parents=True, exist_ok=True)


def nets_of(txt):
    names = dict(re.findall(r'\(net (\d+) "([^"]*)"\)', txt))
    laid = set()
    for m in re.finditer(r"\((?:segment|via)\b(?:[^\n]*\n){1,8}?\s*\(net (\d+)\)", txt):
        laid.add(names.get(m.group(1), m.group(1)))
    return laid


def drc_nets(path):
    v = json.load(open(path))["violations"]
    c = collections.Counter()
    for x in v:
        for it in x.get("items", []):
            s = it.get("description", "")
            if "[" in s and "]" in s:
                c[s[s.index("[") + 1:s.rindex("]")]] += 1
    return len(v), c


if sys.argv[1] != "table":
    m = sys.argv[1]
    budget = sys.argv[2] if len(sys.argv) > 2 else "150"
    d = O / ("x" + m)
    d.mkdir(exist_ok=True)
    for ext in (".kicad_pro", ".kicad_dru"):
        if (src / ("input" + ext)).is_file():
            (d / ("core" + ext)).write_bytes((src / ("input" + ext)).read_bytes())
    tr = d / "trace.jsonl"
    tr.unlink(missing_ok=True)
    env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_CORE_EXP_MULT=m, PCB_CORE_TRACE=str(tr))
    t = time.time()
    r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", str(src / "input.kicad_pcb"), str(d / "core.kicad_pcb"),
                        budget, "0", "--core-only"], capture_output=True, text=True, cwd=ROOT, env=env, timeout=560)
    sec = time.time() - t
    (d / "core.log").write_text("\n".join(x for x in (r.stdout + r.stderr).splitlines() if "Debug:" not in x)[-3000:])
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
                    str(d / "drc.json"), str(d / "core.kicad_pcb")], capture_output=True, timeout=500)
    n, c = drc_nets(d / "drc.json")
    json.dump({"seconds": round(sec, 1), "drc": n,
               "summary": [x[:300] for x in r.stdout.splitlines() if "BUNDLE_CORE_SUMMARY" in x]}, open(d / "info.json", "w"))
    print(m, round(sec), "drc", n)
else:
    trunks = json.load(open(ROOT / "runs/builder/e112/trunks.json"))["rows"]
    s59 = {n for n, r in trunks.items() if r["open_arm0"] and not r["open_tr"]}
    rows = {n: {"in59": True} for n in sorted(s59)}
    info = {}
    for m in ("1", "4", "16"):
        d = O / ("x" + m)
        if not (d / "info.json").exists():
            continue
        info[m] = json.load(open(d / "info.json"))
        laid = nets_of((d / "core.kicad_pcb").read_text())
        nd, dn = drc_nets(d / "drc.json")
        tr = {}
        if (d / "trace.jsonl").exists():
            for ln in (d / "trace.jsonl").read_text().splitlines():
                j = json.loads(ln)
                tr.setdefault(j["net"], []).append(j)
        for n in s59 | set(tr):
            r = rows.setdefault(n, {"in59": n in s59})
            r["laid_x" + m] = n in laid
            r["drc_x" + m] = dn.get(n, 0)
            r["reason_x" + m] = [j["reason"] for j in tr.get(n, [])]
            r["nodes_x" + m] = max([j["nodes"] for j in tr.get(n, [])] or [0])
        info[m]["laid59"] = sum(1 for n in s59 if n in laid)
        info[m]["laid59_clean"] = sum(1 for n in s59 if n in laid and dn.get(n, 0) == 0)
        info[m]["notlaid59_reasons"] = dict(collections.Counter(
            (rows[n]["reason_x" + m] or ["none"])[0] for n in s59 if n not in laid))
    json.dump({"info": info, "rows": rows}, open(O / "cap.json", "w"), indent=1)
    for m, i in info.items():
        print(m, i["seconds"], "s drc", i["drc"], "laid59", i["laid59"], "clean", i["laid59_clean"], i["notlaid59_reasons"])
