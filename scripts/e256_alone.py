"""E256 step 1: lay the core's ribbons alone on the empty board, each bus on the layer v40 routed most of its nets on.
usage: uv run python scripts/e256_alone.py   -> runs/builder/e256/alone.md (informational)"""
import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e255_split as e5  # noqa: E402

BOARDS = ["pcbench__srambo_1_srambo_1", "pcbench__kitspace_Control_20Board", "pcbench__tiny-8088_Computer",
          "pcbench__wavegen_waveform-generator", "pcbench__Thremal-Printer_thermal_printer"]
OUT = ROOT / "runs/builder/e256"
V40 = {"pcbench__srambo_1_srambo_1": 473, "pcbench__kitspace_Control_20Board": 199, "pcbench__tiny-8088_Computer": 507,
       "pcbench__wavegen_waveform-generator": 92, "pcbench__Thremal-Printer_thermal_printer": 48}


def drc(pcb, rpt):
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error",
                    "--output", str(rpt), str(pcb)], capture_output=True, text=True)
    try:
        return json.loads(Path(rpt).read_text()).get("violations", [])
    except Exception:
        return None


def main():
    rows, tot = [], dict(K=0.0, D=0.0, A=0.0, base=0)
    for name in BOARDS:
        d = e5.RUN / name / "s0"
        wd = OUT / name
        wd.mkdir(parents=True, exist_ok=True)
        dst = wd / "core.kicad_pcb"
        env = dict(os.environ, PCB_E256_LAYERS=str(d / "routed.kicad_pcb"))
        r = subprocess.run([sys.executable, "-m", "router.bundle_core", str(d / "input.kicad_pcb"), str(dst), "300", "0",
                            "--core-only"], capture_output=True, text=True, cwd=ROOT, env=env)
        try:
            st = json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            rows.append(f"| {name[:30]} | FAIL {r.stderr[-150:]!r} |")
            continue
        res = e5.run(name, rt_override=dst, ignore_open=True)
        K = sum(x["K"] for x in res["rows"])
        D = sum(x["D"] for x in res["rows"])
        a_rows = [x for x in res["rows"] if x["D"] - x["K"] > 0]
        base = drc(d / "input.kicad_pcb", wd / "drc_in.json")
        out = drc(dst, wd / "drc_core.json")
        key = lambda v: (v["type"], json.dumps(v["items"][0].get("pos"), sort_keys=True) if v.get("items") else "")
        bk = {key(v) for v in (base or [])}
        new = [v for v in (out or []) if key(v) not in bk]
        found, made = st.get("ribbon_conns"), st.get("core_total")
        rows.append(f"| {name.replace('pcbench__', '')[:30]} | {st.get('corridors_placed')}/{len(st.get('traffic') or {}) or '?'} | "
                    f"{found} conns, {made} laid | {K:.0f} | {V40[name]} | {D:.0f} | {len(new)} |")
        tot["K"] += K
        tot["D"] += D
        tot["base"] += V40[name]
        (wd / "stats.json").write_text(json.dumps(st))
    lines = ["# E256 step 1: ribbons alone on the empty board, layers from v40's own route (informational)", "",
             "| board | corridors placed | ribbon conns / laid (all core copper) | ribbons alone kept mm | v40 kept mm | designer mm | new DRC errors |",
             "|---|---|---|---|---|---|---|"] + rows
    lines += ["", f"TOTAL ribbons-alone kept {tot['K']:.0f} of designer {tot['D']:.0f}; v40 kept {tot['base']}; GO line 1719"]
    (OUT / "alone.md").write_text("\n".join(lines))
    print("\n".join(lines[-3:]))


if __name__ == "__main__":
    main()
