"""E308 table: per arm x board: missing mm, round-0 lane clashes, KiCad unconnected per stage, bundle kept mm.
usage: e308_table.py <run dir> [...]   (default: all runs/builder/e308/<arm>/<board> and the e299b baselines)
Writes <run dir>/e308_row.json; prints one line per dir."""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr
from router.fr_keepout.legalize import seg_key


def clashes(D: Path):
    inp = D / "input.kicad_pcb"
    uu = lambda t: {geom.uuid_of(c) for c in geom.copper(t) if geom.uuid_of(c)}
    base = uu(sexpr.parse_file(inp))
    rk = {seg_key(c) for c in sexpr.parse_file(D / "stages/01-ribbons.kicad_pcb") if seg_key(c) and geom.uuid_of(c) not in base}
    imp = D / "stages/02-import.kicad_pcb"
    t = sexpr.parse_file(imp); nm = geom.netmap(t)
    segs = {geom.uuid_of(c): (geom.net_of(c, nm), seg_key(c) in rk and geom.uuid_of(c) not in base) for c in geom.copper(t) if geom.uuid_of(c)}
    r = drc.run(imp, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    n = 0
    for v in r["report"]["violations"]:
        if v.get("type") != "shorting_items": continue
        its = [i["uuid"] for i in v["items"] if i.get("uuid") in segs]
        lanes = [u for u in its if segs[u][1]]; frs = [u for u in its if not segs[u][1]]
        if len(lanes) == 1 and len(frs) == 1 and segs[lanes[0]][0] != segs[frs[0]][0]: n += 1
    return n


def missing(D: Path):
    for f in ("run.json", "log.json"):
        p = D / f
        if p.exists():
            m = re.search(r'"export_check":\s*(\{.*?\}\})', p.read_text())
            if m:
                try: return json.loads(m.group(1))
                except Exception: pass
    return None


def unconnected(D: Path):
    out = {}
    for s in sorted((D / "stages").glob("*.kicad_pcb")):
        try: out[s.stem[:2]] = drc.run(s, rules_from=D / "input.kicad_pcb", severity_overrides=metrics.POLICY)["unconnected"]
        except Exception: out[s.stem[:2]] = None
    return out


def kept(D: Path):
    j = D / "bundles.json"
    r = subprocess.run(["uv", "run", "python", str(ROOT / "tools/autopsy.py"), "bundles", str(D / "input.kicad_pcb"),
                        "--routed", str(D / "routed.kicad_pcb"), "--json", str(j)], capture_output=True, text=True)
    try: d = json.loads(j.read_text())
    except Exception: return r.stdout[-200:]
    return {k: d[k] for k in d if k in ("ours_mm", "ours_vias", "ours_vias_grouped")} or None


def row(D: Path):
    u = unconnected(D)
    r = dict(dir=str(D.relative_to(ROOT)), export_check=missing(D), clashes=clashes(D), unconnected=u, bundle=kept(D))
    (D / "e308_row.json").write_text(json.dumps(r))
    return r


if __name__ == "__main__":
    dirs = [Path(a).resolve() for a in sys.argv[1:]] or sorted(p for p in (ROOT / "runs/builder/e308").glob("*/*") if p.is_dir())
    rows = [row(D) for D in dirs]
    for r in rows:
        u = r["unconnected"]; last = u[max(u)] if u else None
        print(r["dir"], "missing", (r["export_check"] or {}).get("missing_mm"), "clash", r["clashes"], "unconn", last, "bundle", str(r["bundle"])[:60])
