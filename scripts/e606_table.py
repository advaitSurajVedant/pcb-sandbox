"""E606: one cause per open connection on the 10 unclean end-to-end boards (offline, no routing).
Writes runs/e606/table.md and runs/e606/data.json. Own numbers (informational)."""
import importlib.util, json, math, os, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)

E601 = "runs/e601/out/"
E581 = "runs/e581/out/r1/"
E580 = "runs/e580/out/r1/"
SIX = ["VariableGainAmplifier_AnalogFrontEnd", "kitspace_USB-C-Screen-Adapter-LDR6023SS",
       "FlashProgrammer_flash_programmer", "LiPoSensor_lipo_sensor", "LED_port-status_LED_port-status",
       "TMC261-stepstick_TMC261-stepstick-v1.1"]
FOUR = ["newer-motor-controllers_stm32f407riser", "bobc_matrix_clock", "OpenHardwareExG_Shield_OpenHardwareExG_Shield",
        "kitspace_120-channel-test-board"]


def pins(path):
    """[(ref, padnumber, x, y, netname)] by walking footprints."""
    tree = A.sexpr(A.read(path))
    out = []
    for fp in A.children(tree, "footprint") + A.children(tree, "module"):
        at = A.child(fp, "at") or ["at", 0, 0, 0]
        fx, fy = A.f(at[1]), A.f(at[2]); fa = A.f(at[3]) if len(at) > 3 else 0.0
        ref = ""
        for p in A.children(fp, "property"):
            if len(p) >= 3 and p[1] == "Reference": ref = str(p[2])
        for t in A.children(fp, "fp_text"):
            if len(t) >= 3 and t[1] == "reference": ref = str(t[2])
        for pad in A.children(fp, "pad"):
            pat = A.child(pad, "at") or ["at", 0, 0]
            dx, dy = A.rot(A.f(pat[1]), A.f(pat[2]), fa)
            n = A.child(pad, "net")
            out.append((ref, str(pad[1]), fx + dx, fy + dy, str(n[2]) if n and len(n) > 2 else (str(n[1]) if n and len(n) > 1 else "")))
    return out


def endpoint(P, xy):
    best = min(P, key=lambda p: math.hypot(p[2] - xy[0], p[3] - xy[1]))
    return f"{best[0]}.{best[1]}", math.hypot(best[2] - xy[0], best[3] - xy[1])


def run_autopsy(routed, inp):
    r = A.autopsy(routed, inp) if hasattr(A, "autopsy") else None
    return r


def jrow(path, board, kept=True):
    rows = [json.loads(l) for l in open(path)]
    return rows


def main():
    os.makedirs("runs/e606", exist_ok=True)
    rows601 = [json.loads(l) for l in open("runs/e601/rows.jsonl")]
    rows581 = [json.loads(l) for l in open("runs/e581/out/rows.jsonl")]
    plan = []
    for b in SIX:
        k = [r for r in rows601 if r["board"] == b and r.get("kept") and r["run"] == 0][0]
        d = f"{E601}{b}/{k['arm']}-r{k['run']}/"
        plan.append((b, d, k["opens"], k["route_s"], k["budget_s"], k["drc"], "e601 " + k["arm"] + " run0"))
    for b in FOUR:
        k = [r for r in rows581 if r["board"] == b][0]
        d = f"{E581}{b}/"
        plan.append((b, d, k["opens"], k["wall_s"], k["budget_s"], k["drc"], "e581 own layout r1"))
    out, data, notstored = [], {}, []
    for b, d, opens_row, rs, bud, drc, src in plan:
        rp = d + "routed.kicad_pcb"; ip = d + "placed.kicad_pcb"
        if not os.path.exists(rp):
            notstored.append(b); continue
        jf = f"runs/e606/{b}.json"
        subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", rp, "--input", ip, "--json", jf],
                       capture_output=True)
        j = json.load(open(jf))
        P = pins(rp)
        log = {}
        try:
            log = json.loads(open(d + "router.log").read().strip().splitlines()[0])
        except Exception:
            pass
        # designer layout route (E580)
        dj = None
        dr = E580 + b + "/routed.kicad_pcb"
        if os.path.exists(dr):
            djf = f"runs/e606/{b}.designer.json"
            subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", dr, "--input", E580 + b + "/placed.kicad_pcb",
                            "--json", djf], capture_output=True)
            dj = json.load(open(djf))
        dnets = {x["net"] for x in dj["list"]} if dj else set()
        dparts = set()
        if dj:
            PD = pins(dr)
            for x in dj["list"]:
                dparts.add(endpoint(PD, x["a"])[0].split(".")[0]); dparts.add(endpoint(PD, x["b"])[0].split(".")[0])
        cls = j["classes"]
        sp = sorted(f"{k}={v}" for k, v in cls.items() if v)
        out.append(f"\n### {b}\nsource {src}; opens {j['opens']} (row {opens_row}); causes {' '.join(sp) or 'none'} "
                   f"(sum {sum(cls.values())}); route_s {rs}; budget_s {bud}; freerouting_exit {log.get('freerouting_exit')}; "
                   f"fr_final {log.get('fr_final')}; freerouting_cap_s {log.get('freerouting_cap_s')}; DRC {drc}; "
                   f"designer-layout opens {dj['opens'] if dj else 'n/a'}\n")
        out.append("| net | end A | end B | cause | len mm | nearest blockers | designer |\n|---|---|---|---|---|---|---|")
        ctr = {}
        for x in j["list"]:
            ea, _ = endpoint(P, x["a"]); eb, _ = endpoint(P, x["b"])
            pa, pb = ea.split(".")[0], eb.split(".")[0]
            dv = "same net open" if x["net"] in dnets else ("same part open" if (pa in dparts or pb in dparts) else "neither")
            if not dj: dv = "n/a"
            ctr[x["class"]] = ctr.get(x["class"], 0) + 1
            out.append(f"| {x['net']} | {ea} | {eb} | {x['class']} | {x['length']} | {', '.join(x.get('blockers', [])[:3])} | {dv} |")
        data[b] = {"opens": j["opens"], "causes": cls, "listed": sum(ctr.values()), "route_s": rs, "budget_s": bud,
                   "fr_exit": log.get("freerouting_exit"), "designer_opens": dj["opens"] if dj else None,
                   "sum_ok": sum(cls.values()) == j["opens"] == len(j["list"])}
    open("runs/e606/table.md", "w").write("# E606 per-connection causes (informational)\n" + "\n".join(out) +
                                          "\n\nNOT-STORED: " + (", ".join(notstored) or "none") + "\n")
    json.dump(data, open("runs/e606/data.json", "w"), indent=1)
    for b, v in data.items():
        print(b[:24], v["opens"], v["causes"], v["sum_ok"], v["route_s"], v["budget_s"], v["fr_exit"], v["designer_opens"])


main()
