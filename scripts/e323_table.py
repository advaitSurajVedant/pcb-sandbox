"""E323 s1: CPU per board/run and open-set overlap across Router v40 runs (offline)."""
import glob, itertools, json, os, re
R = "/home/advait/pcb-sandbox/runs"
KEYS = ["PSLab", "120-channel", "Aleste", "P8000", "OpenHardwareExG_Shield", "karabas-nano"]
runs = {}  # (board key, run) -> record


def load_open(a):
    s = set()
    for o in a.get("list", []):
        s.add((o["net"], tuple(sorted([tuple(round(x, 1) for x in o["a"]), tuple(round(x, 1) for x in o["b"])]))))
    return s


def passes(logdir):
    n = 0
    for f in glob.glob(logdir + "/candidate.log") + glob.glob(logdir + "/err.log"):
        try:
            n = max(n, len(re.findall(r"(?i)\bpass\s+#?\d+", open(f, errors="ignore").read())))
        except OSError:
            pass
    return n or None


for f in glob.glob(R + "/autopsy/fr-keepout@v40-*/*/*.json"):
    run = f.split("/")[-3].split("@")[1]
    suite = f.split("/")[-2]
    bn = os.path.basename(f)[:-5]
    k = next((k for k in KEYS if k in bn), None)
    if not k:
        continue
    a = json.load(open(f))
    cpu = {}
    s0 = f"{R}/eval/{f.split('/')[-3]}/{suite}/{bn}/s0"
    try:
        cpu = json.load(open(s0 + "/cpu.json"))
    except Exception:
        pass
    runs[(k, run)] = dict(board=k, run=run, opens=a["opens"], classes=a["classes"], wall=cpu.get("wall_s"),
                          cpu=cpu.get("cpu_s"), load=(cpu.get("load_start") or [None])[0], passes=passes(s0),
                          aff=cpu.get("affinity"), set=load_open(a))
for arm in "COM":
    for k in ("PSLab", "120ch"):
        d = f"{R}/builder/e319/{arm}/{k}"
        try:
            a = json.JSONDecoder().raw_decode(open(d + "/autopsy.json").read())[0]; rj = json.load(open(d + "/run.json"))
        except Exception:
            continue
        kk = "120-channel" if k == "120ch" else k
        runs[(kk, "e319" + arm)] = dict(board=kk, run="e319" + arm, opens=a["opens"], classes=a["classes"],
                                        wall=rj.get("route_s"), cpu=None, load=None, passes=passes(d),
                                        aff=None, set=load_open(a))
out = []
L = ["| board | run | opens | free/via/wires/walled | wall s | CPU s | load1 | passes |", "|-|-|-|-|-|-|-|-|"]
for (k, run), r in sorted(runs.items()):
    c = r["classes"]
    L.append(f"| {k} | {run} | {r['opens']} | {c.get('free')}/{c.get('via')}/{c.get('wires')}/{c.get('walled')} | "
             f"{r['wall']} | {r['cpu']} | {r['load']} | {r['passes']} |")
pairs = []
for k in KEYS:
    rs = sorted([r for (kk, _), r in runs.items() if kk == k], key=lambda r: r["run"])
    for x, y in itertools.combinations(rs, 2):
        u = len(x["set"] | y["set"]); sh = len(x["set"] & y["set"])
        fewer, more = (x, y) if x["opens"] < y["opens"] else (y, x)
        ratio = (fewer["cpu"] / more["cpu"]) if fewer["cpu"] and more["cpu"] else None
        pairs.append(dict(board=k, a=x["run"], b=y["run"], opens=[x["opens"], y["opens"]], shared=sh, union=u,
                          overlap=round(sh / u, 2) if u else None, cpu_fewer_over_more=ratio and round(ratio, 2),
                          fewer_run=fewer["run"]))

def grp(run): return run.split("-")[1] if run.startswith("v40") else run[:4]
pairs = [p for p in pairs if grp(p["a"]) == grp(p["b"])]
L = ["Per board and run group (same budget): opens / CPU s per run; pair overlap = shared/union of open sets;",
     "ratio = CPU of the fewer-open run over the other (>=1.5 means starved-load signature)", "",
     "| board | group | opens per run | CPU s per run | pair overlaps | max CPU ratio (fewer-open/other) |", "|-|-|-|-|-|-|"]
loadhits = {}; lowov = {}
for k in KEYS:
    for g in sorted({grp(r["run"]) for (kk, _), r in runs.items() if kk == k}):
        rs = sorted([r for (kk, _), r in runs.items() if kk == k and grp(r["run"]) == g], key=lambda r: r["run"])
        ps = [p for p in pairs if p["board"] == k and grp(p["a"]) == g]
        ovs = [p["overlap"] for p in ps if p["overlap"] is not None]
        rat = [p["cpu_fewer_over_more"] for p in ps if p["cpu_fewer_over_more"] and p["opens"][0] != p["opens"][1]]
        if g in ("e14",) and rat and max(rat) >= 1.5: loadhits[k] = max(rat)
        if ovs and g == "e14": lowov[k] = ovs[0]
        L.append(f"| {k} | {g} | {'/'.join(str(r['opens']) for r in rs)} | {'/'.join(str(int(r['cpu'])) if r['cpu'] else '-' for r in rs)} | "
                 f"{'/'.join(str(o) for o in ovs)} | {max(rat) if rat else '-'} |")
L.append("")
L.append(f"e14 pairs with ratio>=1.5: {loadhits}; e14 overlaps: {lowov}")
os.makedirs(R + "/builder/e323", exist_ok=True)
json.dump(dict(runs=[{k: v for k, v in r.items() if k != "set"} for r in runs.values()], pairs=pairs),
          open(R + "/builder/e323/table.json", "w"), indent=1)
open(R + "/builder/e323/table.md", "w").write("\n".join(L) + "\n")
print(len(runs), "runs", len(pairs), "pairs")
