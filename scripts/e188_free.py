"""E188 (informational): why do the autopsy's `free` opens stay open? Per open: log evidence, the grid fallback replayed on the final
copper, and the autopsy path test with the fallback's pitch / clearance / width one at a time."""
import importlib.util, json, os, subprocess, sys, tempfile, time
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RUN = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2"
AUT = ROOT / "runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2"
BOARDS = {"Aleste": "pcbench__Aleste-520EX_aleste",
          "ExG": "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield",
          "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"}
OUT = ROOT / "runs/e188"
TMP = Path(os.environ.get("TMPDIR", "/tmp")) / "e188"
FLAGS = ["grid-rules", "grid-net-width", "grid-legal"]   # router v40's fallback settings
CAP = 60.0


def _autopsy_mod():
    spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rules_of(short):
    s0 = RUN / BOARDS[short] / "s0"
    p = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/e188_rules.py"), str(s0 / "routed.kicad_pcb"), "0.15"],
                       capture_output=True, text=True)
    return json.loads(p.stdout.strip().splitlines()[-1])


def variant(arg):
    """Autopsy of one board under one variant; returns the keys of the opens still `free`."""
    short, name, fr = arg
    os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
    A = _autopsy_mod()
    s0 = RUN / BOARDS[short] / "s0"
    base = json.loads((AUT / (BOARDS[short] + ".json")).read_text())
    rp = None
    rules = dict(base["rules"])
    if name in ("clearance", "width", "all"):
        rules = {"clearance": base["rules"]["clearance"], "default_width": base["rules"]["default_width"],
                 "via": base["rules"]["via"], "edge_clearance": base["rules"]["edge_clearance"]}
        if name in ("clearance", "all"):
            rules["clearance"] = fr["clearance"]
            rules["edge_clearance"] = max(rules["clearance"], base["rules"]["edge_clearance"])
        if name in ("width", "all"):
            rules["widths"] = fr["widths"]
            rules["default_width"] = fr["widths"].get("", rules["default_width"])
        rp = OUT / f"rules_{short}_{name}.json"
        rp.write_text(json.dumps(rules))
    if name in ("pitch", "all"):
        orig = A.Grid
        A.Grid = lambda *a, **k: orig(*a, pitch=0.1, **k)
    t0 = time.time()
    r = A.autopsy(s0 / "routed.kicad_pcb", s0 / "input.kicad_pcb", rules_path=rp, crossings_budget=0)
    got = {(x["net"], tuple(x["a"]), tuple(x["b"])): x["class"] for x in r["list"]}
    return short, name, {"classes": r["classes"], "grid_mm": r["grid_mm"], "s": round(time.time() - t0, 1),
                         "rows": [[k[0], list(k[1]), list(k[2]), v] for k, v in got.items()]}


def replay(arg):
    """The fallback (gridroute.py, v40 settings) alone on one connection over the final copper."""
    short, i, net, ua, ub, minima = arg
    s0 = RUN / BOARDS[short] / "s0"
    d = TMP / short
    d.mkdir(parents=True, exist_ok=True)
    dst = d / f"c{i}.kicad_pcb"
    t0 = time.time()
    try:
        p = subprocess.run(["/usr/bin/python3", str(ROOT / "router/fr_keepout/gridroute.py"), str(s0 / "routed.kicad_pcb"), str(dst),
                            net, ua, ub, str(minima["min_track_width"]), str(minima["min_clearance"]),
                            str(minima.get("min_copper_edge_clearance", 0.3)), str(CAP)] + FLAGS,
                           capture_output=True, text=True, timeout=CAP + 60)
        res = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
    except Exception as e:  # noqa: BLE001
        res = {"ok": False, "error": f"{type(e).__name__}: {str(e)[:80]}"}
    gate = None
    if res.get("ok"):   # step 4: would the fallback's own accept test (refill + DRC gate score) keep this path alone?
        try:
            from eval import drc, kicad_py, metrics
            from router.fr_keepout import reroute
            inp = s0 / "input.kicad_pcb"

            def score(q):
                r = drc.run(q, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
                return tuple(reroute.gate_score(r, r["unconnected"]))
            before = score(s0 / "routed.kicad_pcb")
            kicad_py.run("refill", dst, dst)
            after = score(dst)
            gate = {"before": list(before), "after": list(after), "accepted_alone": after < before}
        except Exception as e:  # noqa: BLE001
            gate = {"error": f"{type(e).__name__}: {str(e)[:80]}"}
    dst.unlink(missing_ok=True)
    return short, i, {"gate": gate, "ok": bool(res.get("ok")), "error": res.get("error"), "clr_mm": res.get("clr_mm"), "w_mm": res.get("w_mm"),
                      "s": round(time.time() - t0, 1)}


def log_info(short):
    for ln in (RUN / BOARDS[short] / "s0/candidate.log").read_text(errors="replace").splitlines():
        if ln.startswith("{") and '"fallback"' in ln:
            try:
                j = json.loads(ln)
            except ValueError:
                continue
            fb = dict(j.get("fallback") or {})
            batch_nets = sorted({n for b in fb.get("batches", []) for n in b.get("nets", [])})
            return {"tried": fb.get("tried"), "added": fb.get("added"), "unconnected_at_start": fb.get("unconnected"),
                    "before": fb.get("before"), "after": fb.get("after"), "cleanup": fb.get("cleanup"),
                    "stopped": fb.get("stopped"), "routed_fail": fb.get("routed_fail"), "batch_nets": batch_nets,
                    "batch_nets_capped": any(len(b.get("nets", [])) >= 6 for b in fb.get("batches", [])),
                    "legalize_deleted": (j.get("legalize") or {}).get("deleted"),
                    "dangling_deleted": (j.get("dangling") or {}).get("deleted"),
                    "retry_final": j.get("retry_final"), "pour": {k: (v if not isinstance(v, list) else len(v))
                                                                  for k, v in (j.get("pour") or {}).items()}}
    return {}


def match(short):
    """Free opens of the autopsy with the uuid of the pad at each end (the pad nearest its position, on that net)."""
    from router.fr_keepout import keepout
    s0 = RUN / BOARDS[short] / "s0"
    inp = s0 / "input.kicad_pcb"
    minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
    free = [x for x in json.loads((AUT / (BOARDS[short] + ".json")).read_text())["list"] if x["class"] == "free"]
    q = [[x["net"], x[e]] for x in free for e in ("a", "b")]
    fi, fo = OUT / f"pads_in_{short}.json", OUT / f"pads_out_{short}.json"
    fi.write_text(json.dumps(q))
    subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/e188_pads.py"), str(s0 / "routed.kicad_pcb"), str(fi), str(fo)], check=True)
    got = json.loads(fo.read_text())
    rows = []
    for i, x in enumerate(free):
        (ua, da), (ub, db) = got[2 * i], got[2 * i + 1]
        rows.append({**{k: x[k] for k in ("net", "a", "b", "width", "length")}, "ua": ua, "ub": ub,
                     "matched": ua is not None and ub is not None and da < 0.05 and db < 0.05 and ua != ub})
    return rows, minima, 0


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    meta, rows_by, minima_by, frs = {}, {}, {}, {}
    for s in BOARDS:
        rows_by[s], minima_by[s], ncp = match(s)
        frs[s] = rules_of(s)
        meta[s] = {"log": log_info(s), "drc_unconnected_pairs": ncp,
                   "autopsy_free": len(rows_by[s]), "matched": sum(r["matched"] for r in rows_by[s]),
                   "fallback_clearance": frs[s]["clearance"]}
    jobs = [(s, i, r["net"], r["ua"], r["ub"], minima_by[s]) for s in BOARDS for i, r in enumerate(rows_by[s]) if r["matched"]]
    vjobs = [(s, n, frs[s]) for s in BOARDS for n in ("base", "pitch", "clearance", "width", "all")]
    with Pool(8) as p:
        vres = p.map_async(variant, vjobs)
        rres = p.map(replay, jobs)
        vres = vres.get()
    var = {(s, n): v for s, n, v in vres}
    for s, i, res in rres:
        rows_by[s][i]["replay"] = res
    summary = {"per_board": {}, "all": {}}
    allc = {}
    for s in BOARDS:
        v = {n: {tuple([r[0], tuple(r[1]), tuple(r[2])]): r[3] for r in var[(s, n)]["rows"]} for n in ("base", "pitch", "clearance", "width", "all")}
        nets_tried = set(meta[s]["log"].get("batch_nets", []))
        cnt = {}
        for r in rows_by[s]:
            k = (r["net"], tuple(r["a"]), tuple(r["b"]))
            r["variants"] = {n: v[n].get(k) for n in v}
            rp = r.get("replay")
            flips = [n for n in ("pitch", "clearance", "width") if r["variants"][n] not in (None, "free")]
            r["first_flip"] = flips[0] if flips else (("combined" if r["variants"]["all"] not in (None, "free") else None))
            r["net_in_fallback_batches"] = r["net"] in nets_tried
            if rp and rp["ok"]:
                g = rp.get("gate") or {}
                part = "found_kept_alone" if g.get("accepted_alone") else ("found_rejected_by_gate" if "after" in g else "found_gate_error")
            elif r["first_flip"]:
                part = "blocked_by_" + r["first_flip"]
            elif rp:
                part = "other_" + str(rp["error"]).split(" ")[0] + (rp["error"] and "_" + "_".join(str(rp["error"]).split(" ")[1:2]) or "")
            else:
                part = "unmatched"
            r["part"] = part
            cnt[part] = cnt.get(part, 0) + 1
            allc[part] = allc.get(part, 0) + 1
        summary["per_board"][s] = {"parts": cnt, "meta": meta[s],
                                   "autopsy_classes": {n: var[(s, n)]["classes"] for n in ("base", "pitch", "clearance", "width", "all")},
                                   "grid_mm": {n: var[(s, n)]["grid_mm"] for n in ("base", "pitch", "all")}}
    summary["all"] = allc
    summary["total"] = sum(allc.values())
    summary["elapsed_s"] = round(time.time() - t0, 1)
    (OUT / "rows.json").write_text(json.dumps(rows_by, indent=1, default=str))
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
    print(json.dumps({"all": allc, "board": {s: summary["per_board"][s]["parts"] for s in BOARDS}, "s": summary["elapsed_s"]}))
