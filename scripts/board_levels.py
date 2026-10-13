#!/usr/bin/env python3
"""How completion and clean boards relate to board size/density, per version, from the Referee's stored rows.

Reads data/features/<suite>.json (board_features.py) and stored Referee run files; writes
runs/board-levels/{index.html,table.json,check.json}. No routing, no scoring: only re-reads stored rows.
usage: board_levels.py            (all releases found)
"""
import glob
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs" / "board-levels"
EPS = 1e-9
FEATURES = [  # key, label, log axis
    ("connections", "connections (the scorer's count where stored, else counted)", True),
    ("connections_raw", "connections (counted on the starter board)", True),
    ("components", "components", True),
    ("pads", "pads on routable nets", True),
    ("copper_layers", "copper layers", False),
    ("area_cm2", "board area, bounding box (cm2)", True),
    ("components_per_cm2", "components per cm2", False),
    ("pads_per_cm2", "pads per cm2", False),
    ("connections_per_cm2_per_layer", "connections per cm2 per layer", False),
]
CATS = ["clean_all", "clean_some", "complete", "incomplete", "illegal"]


# ---------------------------------------------------------------- run registry (e7, the default release)
def runs_dir(*ids_suite):
    return [("run", f"runs/eval/{i}/{s}/") for i, s in ids_suite]


E7 = {
    "dev-v2": {
        "fr-keepout v21": [("baseline", "scoreboard/baselines/fr-keepout-v21-e7-dev-v2.json")],
        "fr-keepout v22": [("summary", "runs/eval/fr-keepout@v22-e7-c1/dev-v2/summary.json")],
        "fr-keepout v23": [("summary", "runs/eval/fr-keepout@v23-e7/dev-v2/summary.json"),
                           ("summary", "runs/eval/fr-keepout@v23-e7-rr/dev-v2/summary.json")],
        "freerouting 2.4.1": [("baseline", "scoreboard/baselines/freerouting-2.4.1-e7-dev-v2.json")],
    },
    "dev-v1": {
        "fr-keepout v21": [("baseline", "scoreboard/baselines/fr-keepout-v21-e7-dev-v1.json")],
        "fr-keepout v22": [("summary", "runs/eval/fr-keepout@v22-e7-c1/dev/summary.json")],
        "fr-keepout v23": [("summary", "runs/eval/fr-keepout@v23-e7/dev/summary.json")],
        "freerouting 2.4.1": [("baseline", "scoreboard/baselines/freerouting-2.4.1-e7-dev-v1.json")],
    },
    "place-v1": {
        "grid packing": [("place", f"runs/eval/grid-place-v1-p1-aa{i}-e7/place-v1/") for i in (1, 2, 3)],
        "placement-v4": [("place", f"runs/eval/{r}/place-v1/") for r in
                         ("placement-v4-place-v1-p1-e7", "placement-v4-place-v1-p1-aa2-e7", "placement-v4-place-v1-p1-aa3-e7")],
        "placement-v5": [("place", "runs/eval/placement-v5-place-v1-p1/place-v1/")],
        "joint-search-v2": [("place", "runs/eval/joint-search-v2-place-v1-p1-e7/place-v1/")],
    },
    "place-v2": {
        "grid packing": [("place", f"runs/eval/{r}/place-v2/") for r in
                         ("grid-place-v2-e7-aa1", "grid-place-v2-e7-aa2b", "grid-place-v2-e7-aa3b")],
        "placement-v4": [("place", f"runs/eval/placement-v4-place-v2-e7-r{i}/place-v2/") for i in (1, 2, 3)],
        "joint-search-v2 (3 runs, line_gain yes vs grid)": [("place", f"runs/eval/joint-search-v2-place-v2-e7-r{i}/place-v2/") for i in (1, 2, 3)],
    },
}
# extra stated figures (Referee reports) per run folder: file, field names
REPORT_STATED = {
    "runs/eval/grid-place-v2-e7-aa1/place-v2/": "scoreboard/reports/2026-10-12-place-v2-grid-run1.json",
    "runs/eval/grid-place-v2-e7-aa2b/place-v2/": "scoreboard/reports/2026-10-12-place-v2-grid-run2.json",
    "runs/eval/grid-place-v2-e7-aa3b/place-v2/": "scoreboard/reports/2026-10-12-place-v2-grid-run3.json",
    "runs/eval/placement-v4-place-v2-e7-r1/place-v2/": "scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run1.json",
    "runs/eval/placement-v4-place-v2-e7-r2/place-v2/": "scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run2.json",
    "runs/eval/placement-v4-place-v2-e7-r3/place-v2/": "scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run3.json",
    "runs/eval/joint-search-v2-place-v2-e7-r1/place-v2/": "scoreboard/reports/2026-10-12-joint-search-v2-place-v2-e7-run1.json",
    "runs/eval/joint-search-v2-place-v2-e7-r2/place-v2/": "scoreboard/reports/2026-10-13-joint-search-v2-place-v2-e7-run2.json",
    "runs/eval/joint-search-v2-place-v2-e7-r3/place-v2/": "scoreboard/reports/2026-10-13-joint-search-v2-place-v2-e7-run3.json",
}
BASELINE_STATED = {  # place-v1 grid runs: baseline file lists runs[i].mean_T2 / clean
    "runs/eval/grid-place-v1-p1-aa1-e7/place-v1/": ("scoreboard/baselines/grid-e7-place-v1.json", 0),
    "runs/eval/grid-place-v1-p1-aa2-e7/place-v1/": ("scoreboard/baselines/grid-e7-place-v1.json", 1),
    "runs/eval/grid-place-v1-p1-aa3-e7/place-v1/": ("scoreboard/baselines/grid-e7-place-v1.json", 2),
}


def jl(path):
    return json.loads((ROOT / path).read_text())


def row(t2, clean, ok):
    return {"t2": 0.0 if (t2 is None or not ok) else float(t2), "clean": bool(clean) and ok, "illegal": not ok}


def runs_from_baseline(path):
    """-> (list of runs, each {board: row}), stated list per run."""
    d = jl(path)
    bs = d["boards"]
    runs, stated = [], []
    if bs and "T2_by_run" in bs[0]:
        n = max(len(b["T2_by_run"]) for b in bs)
        for i in range(n):
            r = {}
            for b in bs:
                if i >= len(b["T2_by_run"]):
                    continue
                t0 = (b.get("T0_by_run") or [True] * n)[i]
                ok = bool(t0)
                r[b["board"]] = row(b["T2_by_run"][i], (b.get("clean_by_run") or [False] * n)[i], ok)
            runs.append(r)
        agg, real = d.get("aggregate") or {}, ((d.get("groups") or {}).get("real") or {})
        for i in range(n):
            s = {}
            if agg.get("run_means_T2"):
                s["all"] = {"mean_T2": agg["run_means_T2"][i], "clean": agg["clean_by_run"][i], "n": agg["n_boards"]}
            if real.get("run_means_T2"):
                s["real"] = {"mean_T2": real["run_means_T2"][i], "clean": real["clean_by_run"][i], "n": real["n_boards"]}
            stated.append({"file": path, "by": s})
    else:  # one run, rows with tiers
        r = {}
        for b in bs:
            t = b.get("tiers") or {}
            r[b["board"]] = row(t.get("T2_legal_completion"), t.get("clean_pass"),
                                bool(t.get("T0_integrity_ok", True)) and b.get("status", "ok") == "ok")
        runs.append(r)
        a = d.get("aggregate") or {}
        s = {"all": {"mean_T2": a.get("mean_T2"), "clean": round(a.get("clean_pass_rate", 0) * a.get("n", 0)), "n": a.get("n")}}
        stated.append({"file": path, "by": s})
    return runs, stated


def runs_from_summary(path):
    d = jl(path)
    r = {}
    for b in d["rows"]:
        t = b.get("tiers") or {}
        r[b["board"]] = row(t.get("T2_legal_completion"), t.get("clean_pass"),
                            bool(t.get("T0_integrity_ok", True)) and b.get("status", "ok") == "ok")
    a = d.get("aggregate") or {}
    s = {"all": {"mean_T2": a.get("mean_T2"), "clean": round(a.get("clean_pass_rate", 0) * a.get("n", 0)), "n": a.get("n")}}
    return [r], [{"file": path, "by": s}]


def run_from_place(folder):
    p = ROOT / folder / "rows.jsonl"
    r = {}
    for ln in p.read_text().splitlines():
        if not ln.strip():
            continue
        b = json.loads(ln)
        t = b.get("tiers") or {}
        ok = bool(b.get("P0_ok")) and bool(t.get("T0_integrity_ok", False)) and (
            (b.get("router") or {}).get("status", "ok") == "ok")
        r[b["board"]] = row(t.get("T2_legal_completion"), t.get("clean_pass"), ok)
    s = jl(folder + "summary.json")
    stated = [{"file": folder + "summary.json",
               "by": {"all": {"mean_T2": s.get("mean_T2"), "clean": s.get("clean"), "n": s.get("n")}}}]
    if folder in REPORT_STATED:
        rep = jl(REPORT_STATED[folder])
        stated.append({"file": REPORT_STATED[folder],
                       "by": {"all": {"mean_T2": rep.get("mean_T2"), "clean": rep.get("clean"), "n": rep.get("n")}}})
    if folder in BASELINE_STATED:
        f, i = BASELINE_STATED[folder]
        rr = jl(f)["runs"][i]
        stated.append({"file": f, "by": {"all": {"mean_T2": rr.get("mean_T2"), "clean": rr.get("clean"), "n": None}}})
    return r, stated


def discover_old():
    """Baselines of older releases (e5, e6) of the dev suites: {release: {suite: {version: [(kind, path)]}}}."""
    out = {}
    for f in sorted(glob.glob(str(ROOT / "scoreboard/baselines/*-e[56]*-dev-v[12].json"))):
        name = Path(f).name[:-5]
        m = re.search(r"-(e\d)(-r\d)?-dev-(v[12])$", name)
        if not m:
            continue
        rel, rr, suite = m.group(1), m.group(2) or "", "dev-" + m.group(3)
        ver = name[:m.start()]
        ver = re.sub(r"^fr-keepout[@-]v", "fr-keepout v", ver).replace("freerouting-", "freerouting ") + rr.replace("-", " ")
        out.setdefault(rel, {}).setdefault(suite, {}).setdefault(ver, []).append(("baseline", str(Path(f).relative_to(ROOT))))
    return out


# ---------------------------------------------------------------- aggregation
def categorize(rows_by_run):
    """-> {board: {t2, cat, runs, clean_runs}} over the boards of every run."""
    boards = sorted({b for r in rows_by_run for b in r})
    out = {}
    for b in boards:
        rs = [r[b] for r in rows_by_run if b in r]
        t2 = sum(x["t2"] for x in rs) / len(rs)
        nclean = sum(1 for x in rs if x["clean"])
        if all(x["illegal"] for x in rs):
            cat = "illegal"
        elif nclean == len(rs):
            cat = "clean_all"
        elif nclean:
            cat = "clean_some"
        elif all(x["t2"] >= 1 - EPS and not x["illegal"] for x in rs):
            cat = "complete"
        else:
            cat = "incomplete"
        out[b] = {"t2": round(t2, 6), "cat": cat, "runs": len(rs), "clean_runs": nclean,
                  "complete_all": all(x["t2"] >= 1 - EPS and not x["illegal"] for x in rs)}
    return out


def feature_value(f, key):
    if key == "connections":
        return f.get("connections_scored") if f.get("connections_scored") is not None else f.get("connections")
    if key == "connections_raw":
        return f.get("connections")
    return f.get(key)


def make_bins(vals):
    """Edges from the suite's quartiles; same for every version. Returns (labels, assign(v))."""
    s = sorted(vals)
    dist = sorted(set(s))
    if len(dist) <= 4:
        labels = [f"{d:g}" for d in dist]
        return labels, (lambda v: dist.index(v)), None
    q = statistics.quantiles(s, n=4, method="inclusive")
    edges = [s[0]] + q + [s[-1]]

    def assign(v):
        for i in range(3):
            if v <= q[i]:
                return i
        return 3
    labels = [f"{edges[i]:.3g} to {edges[i + 1]:.3g}" if i == 0 else f">{edges[i]:.3g} to {edges[i + 1]:.3g}" for i in range(4)]
    return labels, assign, edges


def bins_for(cats, feats, ids, key):
    vals = {b: feature_value(feats[b], key) for b in ids if b in feats}
    vals = {b: v for b, v in vals.items() if v is not None}
    if len(vals) < 2:
        return None
    labels, assign, edges = make_bins(list(vals.values()))
    med = statistics.median(vals.values())
    out = [{"label": l, "n": 0, "clean": 0, "complete": 0, "t2sum": 0.0} for l in labels]
    below = [0, 0]
    above = [0, 0]
    for b, v in vals.items():
        c = cats.get(b)
        if not c:
            continue
        o = out[assign(v)]
        o["n"] += 1
        o["clean"] += c["cat"] == "clean_all"
        o["complete"] += c["complete_all"]
        o["t2sum"] += c["t2"]
        side = below if v <= med else above
        side[0] += c["cat"] == "clean_all"
        side[1] += 1
    for o in out:
        o["mean_t2"] = round(o.pop("t2sum") / o["n"], 6) if o["n"] else None
    return {"bins": out, "edges": edges, "median": med, "below": {"clean": below[0], "n": below[1]},
            "above": {"clean": above[0], "n": above[1]}}


def is_synth(b):
    return b.lower().startswith("synth")


def build():
    registry = {"e7": E7}
    registry.update(discover_old())
    tables, check, skipped = {}, [], []
    feats = {s: jl(f"data/features/{s}.json") for s in ("dev-v2", "dev-v1", "place-v1", "place-v2")}
    page = {"releases": {}, "features": [(k, l, lg) for k, l, lg in FEATURES], "cats": CATS}
    for rel, suites in registry.items():
        for suite, versions in suites.items():
            f = feats[suite]["boards"]
            suite_ids = list(f)
            for ver, srcs in versions.items():
                try:
                    runs, stated = [], []
                    for kind, path in srcs:
                        if kind == "baseline":
                            r, s = runs_from_baseline(path)
                            runs += r
                            stated += s
                        elif kind == "summary":
                            r, s = runs_from_summary(path)
                            runs += r
                            stated += s
                        else:
                            r, s = run_from_place(path)
                            runs.append(r)
                            stated.append(s)
                except Exception as e:
                    skipped.append({"release": rel, "suite": suite, "version": ver, "reason": f"{type(e).__name__}: {e}"[:200]})
                    continue
                cats = categorize(runs)
                files = [p for _, p in srcs]
                missing = [b for b in suite_ids if b not in cats]
                entry = {"runs": len(runs), "files": files, "boards_missing": missing,
                         "rows": {b: cats[b] for b in cats if b in f}}
                for grp in ("all", "real"):
                    ids = [b for b in suite_ids if grp == "all" or not is_synth(b)]
                    entry[grp] = {"n": len([b for b in ids if b in cats]),
                                  "clean_all": sum(1 for b in ids if b in cats and cats[b]["cat"] == "clean_all"),
                                  "mean_t2": round(statistics.mean(cats[b]["t2"] for b in ids if b in cats), 6)
                                  if any(b in cats for b in ids) else None,
                                  "by_feature": {k: bins_for(cats, f, ids, k) for k, _, _ in FEATURES}}
                    # check against what the Referee's files state, run by run
                    for i, r in enumerate(runs):
                        sts = stated[i] if i < len(stated) else None
                        sts = sts if isinstance(sts, list) else ([sts] if sts else [])
                        for st in sts:
                            want = st["by"].get(grp)
                            if not want:
                                continue
                            ids_in = [b for b in ids if b in r]
                            mine_clean = sum(1 for b in ids_in if r[b]["clean"])
                            mine_t2 = sum(r[b]["t2"] for b in ids_in) / len(ids_in) if ids_in else None
                            for what, mine, stat in (("clean", mine_clean, want.get("clean")),
                                                     ("mean_T2", mine_t2, want.get("mean_T2")),
                                                     ("n", len(ids_in), want.get("n"))):
                                if stat is None:
                                    continue
                                ok = abs(float(mine) - float(stat)) < (1.5e-6 if what == "mean_T2" else 0.5)
                                check.append({"release": rel, "suite": suite, "version": ver, "group": grp, "run": i + 1,
                                              "what": what, "page": round(mine, 6) if isinstance(mine, float) else mine,
                                              "stated": stat, "source": st["file"], "match": ok})
                tables.setdefault(rel, {}).setdefault(suite, {})[ver] = {k: v for k, v in entry.items() if k != "rows"}
                page["releases"].setdefault(rel, {}).setdefault(suite, {"boards": {}, "versions": {}})
                page["releases"][rel][suite]["versions"][ver] = entry
    for rel in page["releases"]:
        for suite in page["releases"][rel]:
            fb = feats[suite]["boards"]
            page["releases"][rel][suite]["boards"] = {
                b: {**{k: feature_value(fb[b], k) for k, _, _ in FEATURES}, "synth": is_synth(b),
                    "human_track": fb[b].get("human_track_mm_per_cm2_per_layer")} for b in fb}
            page["releases"][rel][suite]["suite_sha256"] = feats[suite]["suite_sha256"]
    return page, tables, check, skipped


# ---------------------------------------------------------------- page
HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>What level of board the router handles</title>
<style>
body{font:14px/1.45 system-ui,sans-serif;margin:20px auto;max-width:1100px;color:#222;padding:0 12px}
h1{font-size:20px}h2{font-size:16px;margin:22px 0 4px}label{margin-right:14px}select{margin-left:4px}
.note{color:#555}.warn{background:#fff3cd;padding:6px 10px;border-radius:4px}svg{background:#fafafa;border:1px solid #ddd}
.sent{margin:4px 0 12px;font-weight:600}footer{margin-top:28px;color:#555;font-size:12px;border-top:1px solid #ccc;padding-top:8px}
.sw{display:inline-block;width:10px;height:10px;border-radius:5px;margin:0 3px 0 10px}
</style></head><body>
<h1>What level of board the router handles</h1>
<p class="note">Each dot or bar group is a set of real boards. A board is <b>clean</b> when it is fully connected with no rule
errors; <b>complete</b> when every connection is made in every run. Board properties are measured by the builder
(informational); the scores are the Referee's stored results.</p>
<div id="ctl">
<label>Evaluator <select id="rel"></select></label><label>Suite <select id="suite"></select></label>
<label>Boards <select id="grp"><option value="all">all</option><option value="real">real only (no synthetic)</option></select></label>
<label>Measure <select id="feat"></select></label><br><br>
<label>Version <select id="va"></select></label><label>Compare with <select id="vb"></select></label></div>
<div id="warn" class="warn" style="display:none"></div>
<h2>(a) Every board: completion against the measure</h2><div id="legend"></div><svg id="sa" width="1060" height="380"></svg>
<div class="sent" id="sentA"></div>
<h2>(b) Boards in four groups of the measure (same edges for every version of the suite)</h2><svg id="sb" width="1060" height="300"></svg>
<div class="sent" id="sentB"></div>
<h2>(c) Two versions on the same groups</h2><svg id="sc" width="1060" height="320"></svg>
<div class="sent" id="sentC"></div>
<footer><div id="foot"></div><p id="def"></p></footer>
<script>
const D=__DATA__;
const COL={clean_all:"#2a9d4a",clean_some:"#9bd36a",complete:"#e9c46a",incomplete:"#e76f51",illegal:"#555"};
const NAME={clean_all:"clean in every run",clean_some:"clean in some runs",complete:"complete, not clean",incomplete:"incomplete",illegal:"illegal or run error"};
const $=id=>document.getElementById(id), NS="http://www.w3.org/2000/svg";
function el(p,n,a,t){const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(t!=null)e.textContent=t;p.appendChild(e);return e}
function opts(s,list,sel){s.innerHTML="";list.forEach(v=>{const o=document.createElement("option");o.value=o.textContent=v;s.appendChild(o)});if(sel&&list.includes(sel))s.value=sel}
function init(){opts($("rel"),Object.keys(D.releases),"e7");$("rel").onchange=fillSuite;
 opts($("feat"),D.features.map(f=>f[0]));[...$("feat").options].forEach((o,i)=>o.textContent=D.features[i][1]);
 ["suite","grp","feat","va","vb"].forEach(i=>$(i).onchange=draw);$("suite").onchange=fillVer;fillSuite()}
function fillSuite(){opts($("suite"),Object.keys(D.releases[$("rel").value]),"dev-v2");fillVer()}
function fillVer(){const v=Object.keys(D.releases[$("rel").value][$("suite").value].versions);opts($("va"),v,v[0]);opts($("vb"),v,v[1]||v[0]);draw()}
function cur(){const r=D.releases[$("rel").value][$("suite").value];return {r,grp:$("grp").value,feat:$("feat").value,fl:D.features.find(f=>f[0]==$("feat").value),va:r.versions[$("va").value],vb:r.versions[$("vb").value]}}
function sentence(name,v,feat,fl,grp){const b=v[grp].by_feature[feat];if(!b)return name+": no values for this measure.";
 const m=+(+b.median).toPrecision(4);return name+": clean in every run on "+b.below.clean+" of "+b.below.n+" boards with up to "+m+" ("+fl[1]+"), on "+b.above.clean+" of "+b.above.n+" above."}
function draw(){const c=cur();const rel=$("rel").value;
 const w=$("warn");w.style.display=rel==="e7"?"none":"block";w.textContent="Results from evaluator "+rel+": not comparable with e7.";
 const ids=Object.keys(c.va.rows).filter(b=>c.grp==="all"||!c.r.boards[b].synth);
 const sa=$("sa");sa.innerHTML="";const W=1060,H=380,L=60,R=20,T=14,B=48;
 const xs=ids.map(b=>c.r.boards[b][c.feat]).filter(v=>v!=null&&(!c.fl[2]||v>0));
 if(!xs.length){el(sa,"text",{x:20,y:30},"no values");return}
 let lo=Math.min(...xs),hi=Math.max(...xs);if(lo===hi){lo-=1;hi+=1}
 const X=v=>L+(c.fl[2]?(Math.log(v)-Math.log(lo))/(Math.log(hi)-Math.log(lo)):(v-lo)/(hi-lo))*(W-L-R),Y=v=>T+(1-v)*(H-T-B);
 for(let g=0;g<=1.001;g+=.25){el(sa,"line",{x1:L,x2:W-R,y1:Y(g),y2:Y(g),stroke:"#ddd"});el(sa,"text",{x:L-6,y:Y(g)+4,"text-anchor":"end"},g.toFixed(2))}
 el(sa,"text",{x:8,y:20,"font-size":11},"completion");
 const nt=c.fl[2]?[1,2,5].flatMap(m=>[0,1,2,3,4].map(e=>m*10**e)).filter(v=>v>=lo&&v<=hi).sort((a,b)=>a-b):[0,.25,.5,.75,1].map(f=>lo+f*(hi-lo));
 nt.forEach(v=>{el(sa,"line",{x1:X(v),x2:X(v),y1:H-B,y2:H-B+4,stroke:"#888"});el(sa,"text",{x:X(v),y:H-B+16,"text-anchor":"middle","font-size":11},+v.toPrecision(3))});
 el(sa,"text",{x:L+(W-L-R)/2,y:H-8,"text-anchor":"middle"},c.fl[1]+(c.fl[2]?" (log axis)":""));
 const bf=c.va[c.grp].by_feature[c.feat];if(bf&&bf.median>0){el(sa,"line",{x1:X(bf.median),x2:X(bf.median),y1:T,y2:H-B,stroke:"#999","stroke-dasharray":"4 3"})}
 let jit=0;ids.forEach(b=>{const v=c.r.boards[b][c.feat];const r=c.va.rows[b];if(v==null||(c.fl[2]&&v<=0))return;
  const d=el(sa,"circle",{cx:X(v),cy:Y(r.t2)+((jit++%5)-2)*1.2,r:5,fill:COL[r.cat],"fill-opacity":.85,stroke:"#333","stroke-width":.5});
  el(d,"title",{},b+": "+c.fl[0]+" "+v+", completion "+r.t2.toFixed(3)+", "+NAME[r.cat])});
 $("legend").innerHTML=Object.keys(COL).map(k=>'<span class="sw" style="background:'+COL[k]+'"></span>'+NAME[k]).join(" ");
 $("sentA").textContent=sentence($("va").value+" on "+$("suite").value,c.va,c.feat,c.fl,c.grp);
 bars($("sb"),c,[c.va],[$("va").value]);bars($("sc"),c,[c.va,c.vb],[$("va").value,$("vb").value]);
 $("sentB").textContent=$("sentA").textContent;
 $("sentC").textContent=sentence($("va").value,c.va,c.feat,c.fl,c.grp)+"  "+sentence($("vb").value,c.vb,c.feat,c.fl,c.grp);
 $("foot").innerHTML="Scores: the Referee's stored results (files listed below). Board properties: measured by the builder.<br>Suite "+$("suite").value+
  ", evaluator "+rel+"; runs: "+[$("va").value,$("vb").value].filter((x,i,a)=>a.indexOf(x)===i).map(n=>n+" ("+c.r.versions[n].runs+" run"+(c.r.versions[n].runs>1?"s":"")+")").join(", ")+
  ". Files: "+[...new Set([c.va,c.vb].flatMap(v=>v.files))].join(", ")+"."}
function bars(svg,c,vs,names){svg.innerHTML="";const W=1060,H=svg.getAttribute("height")|0,L=60,T=14,B=62;
 const b0=vs[0][c.grp].by_feature[c.feat];if(!b0){el(svg,"text",{x:20,y:30},"no values for this measure");return}
 const nb=b0.bins.length,gw=(W-L-20)/nb,Y=v=>T+(1-v)*(H-T-B);
 for(let g=0;g<=1.001;g+=.25){el(svg,"line",{x1:L,x2:W-20,y1:Y(g),y2:Y(g),stroke:"#ddd"});el(svg,"text",{x:L-6,y:Y(g)+4,"text-anchor":"end"},g.toFixed(2))}
 const series=[["clean","share clean in every run","#2a9d4a"],["complete","share complete in every run","#4c78a8"],["mean","mean completion","#999"]];
 const bw=Math.min(28,(gw-16)/(series.length*vs.length));
 b0.bins.forEach((bin,i)=>{const x0=L+i*gw+8;
  vs.forEach((v,j)=>{const bn=v[c.grp].by_feature[c.feat].bins[i];
   series.forEach((s,k)=>{const val=bn.n?(s[0]==="clean"?bn.clean/bn.n:s[0]==="complete"?bn.complete/bn.n:bn.mean_t2):0;
    const x=x0+(k*vs.length+j)*bw;const r=el(svg,"rect",{x:x,y:Y(val),width:bw-2,height:Math.max(0,Y(0)-Y(val)),fill:s[2],"fill-opacity":j?0.45:1});
    el(r,"title",{},names[j]+", "+s[1]+": "+val.toFixed(3)+" (n="+bn.n+")")})});
  el(svg,"text",{x:x0+gw/2-8,y:H-B+16,"text-anchor":"middle","font-size":11},bin.label);
  el(svg,"text",{x:x0+gw/2-8,y:H-B+30,"text-anchor":"middle","font-size":11,fill:"#555"},"n = "+b0.bins[i].n)});
 el(svg,"text",{x:L,y:H-6,"font-size":11,fill:"#555"},series.map(s=>s[1]).join(" | ")+(vs.length>1?"   (dark = "+names[0]+", light = "+names[1]+")":""))}
$("def").textContent=Object.entries(D.definitions).map(([k,v])=>k+": "+v).join(" · ");
init();
</script></body></html>
"""


def main():
    page, tables, check, skipped = build()
    f = jl("data/features/dev-v2.json")
    page["definitions"] = {k: v for k, v in f["header"].items() if k in
                           ("connections", "components", "pads", "area_cm2", "connections_per_cm2_per_layer", "connections_scored")}
    page["definitions"]["clean"] = "clean_pass = T0 and T1 = 0 and T2 = 1.0 and T3 = 0 (eval/PROTOCOL.md section 2, line 87)"
    page["definitions"]["completion"] = "T2 = legal completion, the share of required connections made legally; mean over a version's stored runs"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(HTML.replace("__DATA__", json.dumps(page, sort_keys=True).replace("</", "<\\/")))
    (OUT / "table.json").write_text(json.dumps({"note": "outcomes = the Referee's stored rows; board properties = informational (builder)",
                                                "bins": tables, "skipped": skipped}, indent=1, sort_keys=True) + "\n")
    bad = [c for c in check if not c["match"]]
    (OUT / "check.json").write_text(json.dumps({"n_checks": len(check), "n_mismatch": len(bad), "mismatches": bad,
                                                "skipped": skipped, "checks": check}, indent=1) + "\n")
    print(json.dumps({"releases": list(tables), "versions": sum(len(v) for r in tables.values() for v in r.values()),
                      "checks": len(check), "mismatches": len(bad), "skipped": len(skipped)}))


if __name__ == "__main__":
    sys.exit(main())
