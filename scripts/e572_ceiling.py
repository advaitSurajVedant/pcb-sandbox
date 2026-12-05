"""E572: ceiling table. Offline. Reads Referee rows of runs/eval/fr-keepout*-e14-*/dev-v2-rs2/summary.json."""
import glob
import json
import re
import collections
import os

B10 = {"Aleste-520EX_aleste": 13, "karabas-nano_karabas-nano-revB": 12, "kitspace_120-channel-test-board": 11,
       "OpenHardwareExG_Shield_OpenHardwareExG_Shield": 10, "kitspace_PSLab": 8, "pwm-2420-lus_pwm-2420-lus": 4,
       "nunchuk_rf_hw_NunchukRF_V3": 2, "P8000_WDC_Emulator_P8000_WDC_Emulator": 1,
       "kitspace_BalthazarKeyboard3-keycaps": 1, "ponchoeduciaaiot_ponchoeduciaaiot": 1}
BAND = {"P8000_WDC_Emulator_P8000_WDC_Emulator": 2, "kitspace_120-channel-test-board": 11,
        "kitspace_PSLab": 7, "pwm-2420-lus_pwm-2420-lus": 4}

runs = {}
for f in glob.glob("runs/eval/fr-keepout*-e14-*/dev-v2-rs2/summary.json"):
    run = f.split("/")[2]
    m = re.match(r"fr-keepout[@-]v(\d+)-e14-", run)
    if not m:
        continue
    ver = int(m.group(1))
    d = json.load(open(f))
    for r in d["rows"]:
        t = r.get("tiers") or {}
        if t.get("evaluator") != "e14" or r.get("status") != "ok":
            continue
        b = r["board"].replace("pcbench__", "")
        if b in B10:
            runs.setdefault((ver, run), {})[b] = (t["detail"]["unconnected_legal"], t["T3_drc_errors"], t["T1_shorts"])

vers = sorted({v for v, _ in runs})
tbl = collections.defaultdict(lambda: collections.defaultdict(list))
for (v, run), bd in runs.items():
    for b, (o, drc, sh) in bd.items():
        if sh == 0:
            tbl[b][v].append((o, drc, run))

rep = {}
clean = {}
for b in B10:
    for v, L in tbl[b].items():
        opens = sorted(x[0] for x in L)
        if sum(1 for x in L if x[0] == 0 and x[1] == 0) >= 2:
            clean[(b, v)] = 1
        c = collections.Counter(opens)
        cand = [o for o, n in c.items() if n >= 2]
        if b in BAND and opens[0] <= BAND[b]:
            cand.append(opens[0])
        if cand:
            rep[(b, v)] = min(cand)

out = ["# E572 ceiling table (Referee rows, e14, dev-v2-rs2, fr-keepout runs, 0 shorts on that board)", "",
       "repeatable = value seen in >=2 runs of one version, or a single run at or below the E524 band low end", "",
       "| board | v73 | min ever (ver) | best repeatable (ver) | clean in >=2 runs |", "|---|---|---|---|---|"]
for b, n73 in B10.items():
    allv = [(min(x[0] for x in L), v) for v, L in tbl[b].items()]
    mn = min(allv) if allv else None
    rp = min(((o, v) for (bb, v), o in rep.items() if bb == b), default=None)
    cl = [v for (bb, v) in clean if bb == b]
    out.append("| %s | %d | %s | %s | %s |" % (b[:30], n73, "%d (v%d)" % mn if mn else "-",
                                               "%d (v%d)" % rp if rp else "-", cl or "-"))
out += ["", "Per version: sum over the 10 boards of (v73 - repeatable value)", "",
        "| ver | gain (+) | loss (-) | net | boards with a value |", "|---|---|---|---|---|"]
res = []
for v in vers:
    g = lo = n = 0
    for b, n73 in B10.items():
        if (b, v) in rep:
            dl = n73 - rep[(b, v)]
            n += 1
            g += max(dl, 0)
            lo += min(dl, 0)
    res.append((g, v, lo, n))
for g, v, lo, n in sorted(res, reverse=True):
    out.append("| v%d | %d | %d | %d | %d |" % (v, g, lo, g + lo, n))
out += ["", "Repeatable value per version x board", "",
        "| ver | " + " | ".join("%s(%d)" % (b[:10], n) for b, n in B10.items()) + " |",
        "|---|" + "---|" * len(B10)]
for v in vers:
    out.append("| v%d | " % v + " | ".join(str(rep.get((b, v), ".")) for b in B10) + " |")
os.makedirs("runs/e572", exist_ok=True)
open("runs/e572/ceiling.md", "w").write("\n".join(out) + "\n")
print("runs", len(runs), "versions", len(vers), "ever-clean", sorted(clean))
print("top", sorted(res, reverse=True)[:5])
