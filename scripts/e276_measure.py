"""E276 s1 measure: on vs off, alone_in routed with Router v40 flags. Informational. Run with uv run python.
Numbers: kept side-by-side mm (E266 split), class b spread mm (E273 split), FANOUT, open bundle nets, DRC errors."""
import json, subprocess, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S
import e268_parts as P
import e273_lib as L3
ROOT, ap = S.ROOT, S.ap
E = ROOT / "runs/builder/e276"
E0 = ROOT / "runs/builder/e270"


def drc(pcb):
    out = pcb.with_suffix(".drc.json")
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--all-track-errors",
                    "-o", str(out), str(pcb)], capture_output=True)
    try:
        j = json.loads(out.read_text())
        return len(j.get("violations", [])) + len(j.get("unconnected_items", []))
    except Exception:
        return -1


res, T = {}, defaultdict(float)
L = ["# E276 s1 (informational): forced-start ribbon vs off, bundle-only boards, Router v40 flags, same seed"]
for bd in sorted(p for p in E.iterdir() if p.is_dir() and p.name.startswith("pcbench")):
    n = bd.name
    inp = E0 / n / "s0/input.kicad_pcb"
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    bn = {x for b in bundles for x in b["nets"]}
    for tag in ("off", "forced"):
        d = bd / tag
        if not (d / "routed.kicad_pcb").exists():
            continue
        (d / "input.kicad_pcb").write_bytes(inp.read_bytes()) if not (d / "input.kicad_pcb").exists() else None
        S.RUN = P.RUN = E / n.rsplit("/", 1)[-1]
        # e266/e268 read RUN/<n>/s0: link layout
        s0 = E / "_lay" / tag / n / "s0"
        s0.mkdir(parents=True, exist_ok=True)
        for f, g in (("input.kicad_pcb", inp), ("routed.kicad_pcb", d / "routed.kicad_pcb")):
            t = s0 / f
            if t.exists() or t.is_symlink():
                t.unlink()
            t.symlink_to(g)
        S.RUN = P.RUN = E / "_lay" / tag
        k = S.run(n)
        c = P.run(n)
        b = ap.parse_board(d / "routed.kicad_pcb")
        nid = {x: i for i, x in enumerate(b["nets"])}
        on_ = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
        g = S.build_grid(b)
        cls = defaultdict(float)
        for s in L3.samples(bundles, g, ap._segs_by_net(b), on_, nid):
            if s["kind"] == "spread":
                cls[s["cls"]] += s["w"]
        r = dict(kept=k["kept"], fan=c["cls"].get("FANOUT", 0), spread_b=cls["b"], spread_all=sum(cls.values()),
                 open_bundle=len(on_ & bn), drc=drc(d / "routed.kicad_pcb"))
        res[f"{n}:{tag}"] = r
        L.append(f"- {n.split('__')[-1]} {tag}: " + json.dumps({a: round(v) for a, v in r.items()}))
        for a, v in r.items():
            T[f"{tag}.{a}"] += v
L.append("TOTAL " + json.dumps({a: round(v) for a, v in T.items()}))
L.append("Bar: spread_b on <= 785 (off baseline 1570), kept on >= 1991 of designers' 2844 (off 1659), open_bundle 0, drc on <= off")
(E / "s1_measure.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
