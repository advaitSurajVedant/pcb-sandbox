"""E358: blocker-net layer plans. Per board: union over the 3 v57 e14 autopsies of the nets that block 'wires' opens
(power nets dropped); a net is held to the designer's majority copper layer if >= 80% of its designer track length is on
one layer, else left out. Writes router/e358/<board>/plan.json ({net: layer}) and runs/builder/e358/plan_counts.txt."""
import json, math, re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOARDS = ["pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "pcbench__kitspace_PSLab",
          "pcbench__karabas-nano_karabas-nano-revB"]
RAIL = re.compile(r"^(GND|AGND|DGND|VCC|VDD|VSS|AVdd|[+-]?\d*V\d*|V[+-]|\+?3\.3V|\+5V)$", re.I)


def designer_len(path):
    t = Path(path).read_text()
    names = {m.group(1): m.group(2).strip('"') for m in re.finditer(r'^\s*\(net (\d+) ("[^"]*"|[^\s")]+)\)', t, re.M)}
    cu = [(int(m.group(1)), m.group(2)) for m in re.finditer(r"^\s+\((\d+) (\S+) (?:signal|power|mixed|jumper)\)", t, re.M)]
    canon, k = {}, 0
    for i, (num, nm) in enumerate(cu):
        if i == 0:
            canon[nm] = "F.Cu"
        elif i == len(cu) - 1:
            canon[nm] = "B.Cu"
        else:
            k += 1
            canon[nm] = f"In{k}.Cu"
    out = defaultdict(lambda: defaultdict(float))
    for m in re.finditer(r"\(segment \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\) \(width [-\d.]+\) "
                         r'\(layer ("[^"]+"|\S+?)\) \(net (\d+)\)', t):
        x1, y1, x2, y2 = map(float, m.groups()[:4])
        lay = m.group(5).strip('"')
        out[names.get(m.group(6))][canon.get(lay, lay)] += math.hypot(x2 - x1, y2 - y1)
    return out


def main():
    lines = []
    for b in BOARDS:
        blockers, pw, dpath = set(), set(), None
        for k in (1, 2, 3):
            d = json.load(open(ROOT / f"runs/autopsy/fr-keepout@v57-e14-c{k}/dev-v2-rs2/{b}.json"))
            dpath = d["designer"]
            for e in d["list"]:
                if e.get("power"):
                    pw.add(e["net"])
                if e.get("class") == "wires":
                    blockers.update(e.get("blockers", []))
        lens = designer_len(dpath)
        plan, mixed, nolen, pwr = {}, 0, 0, 0
        for n in sorted(blockers):
            if n in pw or RAIL.match(n.strip("/")):
                pwr += 1
                continue
            ls = lens.get(n)
            tot = sum(ls.values()) if ls else 0
            if tot <= 0:
                nolen += 1
                continue
            lay, v = max(ls.items(), key=lambda kv: kv[1])
            if v / tot >= 0.8:
                plan[n] = lay
            else:
                mixed += 1
        short = b.split("__", 1)[1]
        o = ROOT / "router/e358" / short
        o.mkdir(parents=True, exist_ok=True)
        (o / "plan.json").write_text(json.dumps(plan, indent=0))
        lines.append(f"{short}: blockers found {len(blockers)}, power dropped {pwr}, no designer track {nolen}, "
                     f"mixed-layer dropped {mixed}, held {len(plan)}")
    p = ROOT / "runs/builder/e358"
    p.mkdir(parents=True, exist_ok=True)
    (p / "plan_counts.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
