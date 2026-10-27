"""E171 (3): per dev-v2 board, pads whose own clearance exceeds the default class clearance."""
import json, re, glob, collections
from pathlib import Path
R = Path("runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2")
out = {}
for b in sorted(R.iterdir()):
    inp = b / "s0" / "input.kicad_pcb"
    if not inp.exists():
        continue
    txt = inp.read_text()
    pro = json.loads((b / "s0" / "input.kicad_pro").read_text()) if (b / "s0" / "input.kicad_pro").exists() else {}
    cls = {c.get("name"): c.get("clearance") for c in pro.get("net_settings", {}).get("classes", [])}
    base = cls.get("Default") or 0.2
    mx = max([v for v in cls.values() if v] or [base])
    # pad blocks: split on "(pad " and read clearance inside, skipping zone_connect lines etc.
    n = 0; big = []
    for m in re.finditer(r"\(pad \"?[^\s\"]*\"? (\w+) (\w+)", txt):
        seg = txt[m.end(): m.end() + 900]
        end = re.search(r"\n\t\t\(pad |\n\t\)", seg)
        seg = seg[: end.start()] if end else seg
        c = re.search(r"\(clearance ([0-9.]+)\)", seg)
        if c and float(c.group(1)) > mx + 1e-6:
            big.append((float(c.group(1)), m.group(2)))
    if big:
        out[b.name.replace("pcbench__", "")] = {"pads_above_class": len(big), "default": base, "max_class": mx,
                                              "max_pad": max(x[0] for x in big), "types": dict(collections.Counter(x[1] for x in big))}
Path("runs/builder/e171/survey.json").write_text(json.dumps(out, indent=1))
print(len(out), "boards with pads above class")
for k, v in sorted(out.items(), key=lambda kv: -kv[1]["pads_above_class"])[:12]:
    print(k[:40], v["pads_above_class"], v["max_pad"], v["max_class"], v["types"])
