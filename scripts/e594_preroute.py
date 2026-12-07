"""Pre-route DRC gate on placed boards (no routing). Counts shorts, zero-gap contacts and their kind.
usage: uv run python scripts/e594_preroute.py avr            -> runs/e594/avr_preroute.json
       uv run python scripts/e594_preroute.py designer       -> runs/e595/designer_preroute.json (reference boards)
       uv run python scripts/e594_preroute.py record <run_dir> -> runs/e595/record_preroute.json"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
V10 = ROOT / "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2"
CONTACT = {"shorting_items", "clearance", "hole_clearance", "copper_edge_clearance", "solder_mask_bridge"}
ZERO = re.compile(r"actual (\d+(?:\.\d+)?) mm")


def drc(pcb, work):
    out = Path(work) / "pre_drc.json"
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all",
                    "--output", str(out), str(pcb)], capture_output=True, text=True)
    return json.load(open(out))


def kind(v):
    d = v["description"] + " " + " ".join(i["description"] for i in v["items"])
    t = v["type"]
    if t == "copper_edge_clearance" or "Edge" in d:
        return "b_edge"
    if "text" in d.lower() or "Graphic" in d or "line" in d.lower() and "Pad" not in d:
        return "c_text_graphics"
    pads = [i for i in v["items"] if "pad" in i["description"].lower()]
    if len(pads) >= 2:
        return "a_pad_v_pad"
    if len(pads) == 1:
        return "c_text_graphics"
    return "d_other"


def count(rep):
    r = {"shorts": 0, "zero_gap": 0, "clearance": 0, "kinds": {}, "detail": []}
    for v in rep["violations"]:
        if v["type"] not in CONTACT:
            continue
        m = ZERO.search(v["description"])
        zero = v["type"] == "shorting_items" or (m is not None and float(m.group(1)) == 0.0)
        if v["type"] == "shorting_items":
            r["shorts"] += 1
        elif v["type"] == "clearance":
            r["clearance"] += 1
        if zero:
            r["zero_gap"] += 1
            k = kind(v)
            r["kinds"][k] = r["kinds"].get(k, 0) + 1
            if len(r["detail"]) < 5:
                r["detail"].append("%s: %s" % (v["type"], "; ".join(i["description"][:50] for i in v["items"])))
    return r


def main():
    mode = sys.argv[1]
    if mode == "avr":
        rows = []
        for d in sorted((ROOT / "runs/e594/arms/avr_frs_shield_avr_frs").glob("C0*-state0"),
                        key=lambda p: p.name):
            i = int(d.name[1:4])
            if not 6 <= i <= 15:
                continue
            rep = drc(d / "placed.kicad_pcb", d)
            rows.append({"id": i, **count(rep), "r16_text": any("R16" in x for x in count(rep)["detail"])})
        json.dump(rows, open(ROOT / "runs/e594/avr_preroute.json", "w"), indent=1)
        print(json.dumps([(r["id"], r["shorts"], r["clearance"], r["zero_gap"]) for r in rows]))
    elif mode == "record":
        base = "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r%d/place-v2-rs2"
        per = {}
        for k in (1, 2, 3):
            for line in open(ROOT / (base % k) / "rows.jsonl"):
                r = json.loads(line)
                t = r["tiers"]
                per.setdefault(r["board"], []).append((bool(t["clean_pass"]), t["T1_shorts"], round(t["T2_legal_completion"], 4), t["T3_drc_errors"]))
        rows = []
        for b, v in sorted(per.items()):
            if all(x[0] for x in v):
                continue
            d = ROOT / (base % 1) / b
            c = count(drc(d / "placed.kicad_pcb", d))
            rows.append({"board": b, "runs": v, **c})
        json.dump(rows, open(ROOT / "runs/e595/record_preroute.json", "w"), indent=1)
        L = ["# Record run (v10 place-v2-rs2 pin74 r1-r3): unclean boards, contacts before routing",
             "Source: stored placed.kicad_pcb of r1, KiCad DRC, scripts/e594_preroute.py record. Kinds: a pad v pad (free v fixed netless), b copper v edge, c pad v text/graphics, d other.",
             "runs = (clean, T1 shorts, T2, T3 DRC) per run r1..r3. FLAG = some run had T2=1.0 and T1=0 (0 opens, 0 shorts) yet unclean.", "",
             "| board | runs | shorts | zero-gap | kinds | flag |", "|---|---|---|---|---|---|"]
        for r in rows:
            fl = "FLAG" if any(x[2] >= 1.0 and x[1] == 0 for x in r["runs"]) else ""
            L.append("| %s | %s | %d | %d | %s | %s |" % (r["board"][:28], " ".join("%d/%d/%s/%d" % (a, b_, c_, d_) for a, b_, c_, d_ in r["runs"]), r["shorts"], r["zero_gap"], r["kinds"], fl))
        (ROOT / "runs/e595/record_preroute.md").write_text("\n".join(L) + "\n")
        print(len(rows), "unclean;", sum(1 for r in rows if r["zero_gap"]), "with zero-gap contact;", sum(1 for r in rows if r["shorts"]), "with shorts")
    elif mode == "one":
        d = Path(sys.argv[2])
        print(json.dumps(count(drc(d / "placed.kicad_pcb", d))))
    elif mode == "designer":
        rows = []
        for b in ("clock_cb2", "VariableGainAmplifier_AnalogFrontEnd"):
            p = ROOT / "data/boards/placement" / b / "reference.kicad_pcb"
            w = ROOT / "runs/e595/designer" / b
            w.mkdir(parents=True, exist_ok=True)
            rows.append({"board": b, **count(drc(p, w))})
        json.dump(rows, open(ROOT / "runs/e595/designer_preroute.json", "w"), indent=1)
        print(json.dumps(rows)[:1500])


main()
