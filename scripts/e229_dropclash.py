"""E229 step 2: per swap, drop the designer copper of nets our bundle copper clashes with; re-run the copy DRC; write drop.md."""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "router"))
import e229_swap as S  # noqa: E402
import pcbnew  # noqa: E402

SRC = ROOT / "runs/builder/e229"
OUT = ROOT / "runs/builder/e229d"
RX = re.compile(r"^(?:Track|Via|Arc) \[(.*)\] on")
KEYS = ("tracks_crossing", "shorting_items", "clearance")


def clash_nets(drc, swap):
    hit = set()
    for v in json.load(open(drc))["violations"]:
        if v["type"] not in KEYS:
            continue
        ns = []
        for it in v["items"]:
            m = RX.match(it["description"])
            if m:
                ns.append(m.group(1))
        if any(n in swap for n in ns):
            hit.update(n for n in ns if n not in swap)
    return hit


def drop(path, nets):
    b = pcbnew.LoadBoard(str(path))
    cnt, ln = 0, 0.0
    for t in list(b.GetTracks()):
        if t.GetNetname() in nets:
            cnt += 1
            if t.Type() != pcbnew.PCB_VIA_T:
                ln += S.seglen(t)
            b.Remove(t)
    pcbnew.SaveBoard(str(path), b)
    return cnt, ln


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = json.load(open(SRC / "drc_base.json"))
    rows = ["| swap | dropped nets | items | length mm | after: crossing/short/clearance (new vs input) |", "|---|---|---|---|---|"]
    only = [int(sys.argv[1])] if len(sys.argv) > 1 else list(range(1, 14))
    for n in only:
        d = OUT / f"S{n}"
        if d.exists():
            shutil.rmtree(d)
        shutil.copytree(SRC / f"S{n}", d)
        cj = json.load(open(d / "copy.json"))
        swap = set(cj["swap_nets"])
        dropped, cnt, ln = set(), 0, 0.0
        cur = {}
        for _ in range(3):
            nets = clash_nets(d / "drc_copy.json", swap) - dropped
            if not nets:
                break
            c, ln1 = drop(d / "input.kicad_pcb", nets)
            dropped |= nets
            cnt += c
            ln += ln1
            cur = dict(S.drc_types(d / "input.kicad_pcb", d / "drc_copy.json"))
        else:
            cur = dict(S.drc_types(d / "input.kicad_pcb", d / "drc_copy.json"))
        if not dropped:
            cur = dict(S.drc_types(d / "input.kicad_pcb", d / "drc_copy.json"))
        new = {k: cur.get(k, 0) - base.get(k, 0) for k in KEYS}
        cj.update(dropped_nets=sorted(dropped), dropped_count=cnt, dropped_len_mm=round(ln, 1), drc_after=new)
        (d / "copy.json").write_text(json.dumps(cj, indent=1))
        rows.append(f"| S{n} | {', '.join(sorted(dropped))} | {cnt} | {ln:.1f} | {new['tracks_crossing']}/{new['shorting_items']}/{new['clearance']} |")
        print(rows[-1][:150], flush=True)
    tag = sys.argv[1] if len(sys.argv) > 1 else "all"
    (OUT / f"drop_{tag}.md").write_text("\n".join(rows) + "\n")


main()
