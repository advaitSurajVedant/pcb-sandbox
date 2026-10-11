"""pcb-ll1p: verdict table, pooled change and rule branch from dev-v2/trial.tsv (informational)."""
import csv
import pathlib
import statistics as st

T = pathlib.Path(__file__).resolve().parents[1] / "runs/builder/fr-clearance-trial/dev-v2/trial.tsv"
STORED = {  # board -> stored open x3 (the bead's table)
    "pcbench__cat-trainer_teensy_base_pcb": (0, 0, 0),
    "pcbench__4_digit_hex_display_4_digit_display": (8, 8, 6),
    "pcbench__NRC2016_usb_sio": (16, 15, 8),
    "pcbench__srambo_1_srambo_1": (26, 24, 23),
    "pcbench__kitspace_dropbot-front-panel": (64, 49, 47),
    "pcbench__kitspace_120-channel-test-board": (118, 117, 114),
    "pcbench__mearm-base-pcb_ServoPCB": (6, 6, 6),
    "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4": (3, 3, 3),
    "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator": (22, 22, 21),
    "pcbench__Aleste-520EX_aleste": (673, 673, 673),
}
rows = list(csv.DictReader(open(T), delimiter="\t"))
out = []
pool = {"strict": [], "equal": []}
for i, (b, sto) in enumerate(STORED.items(), 1):
    r = [x for x in rows if x["board"] == b]
    if not r:
        continue
    c = [int(x["unconnected_legal"]) for x in r if x["arm"] == "C"]
    g = [int(x["unconnected_legal"]) for x in r if x["arm"] == "G"]
    ct = st.mean(float(x["T2"]) for x in r if x["arm"] == "C")
    gt = st.mean(float(x["T2"]) for x in r if x["arm"] == "G")
    if max(g) == 0 and min(c) >= 1:
        w = "CLOSES"
        s = "yes" if max(g) < min(sto) else "no"
    elif max(g) < min(c):
        w = "HELPS"
        s = "yes" if max(g) < min(sto) else "no"
    elif min(g) > max(c):
        w = "HARMS"
        s = "yes" if min(g) > max(sto) else "no"
    else:
        w, s = "NO DIFFERENCE", ""
    cls = r[0]["class"]
    pool[cls].append(gt - ct)
    note = "C outside stored range" if (min(c) < min(sto) or max(c) > max(sto)) else ""
    out.append(f"{i} {b[:34]:34s} {cls:6s} C {c} G {g} stored {list(sto)} {w} {s} dT2 {gt - ct:+.4f} {note}")
print("\n".join(out))
for k, v in pool.items():
    if v:
        m = st.mean(v)
        print(k, "boards", len(v), "mean dT2 %+.4f" % m, "x n/56 = %+.5f" % (m * len(v) / 56))
