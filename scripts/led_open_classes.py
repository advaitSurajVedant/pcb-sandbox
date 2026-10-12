"""pcb-w2nj [measure] (informational): class the open connections of LED_port-status (place-v2, pin = fr-keepout v21)
by the stage that dropped their copper. Input: runs/builder/led-open/run-r1|r2 (scripts/led_open_run.py: in.kicad_pcb,
out.kicad_pcb, keep/pre_fallback + keep/pre_cleanup). The cleanup stage is replayed with the router's own
drop_named_own on a copy of pre_cleanup, recording each DRC report, so every deleted group has the errors that named it.
Details: runs/builder/led-open/{table.tsv, summary.json, detail-<run>.json}. Prints at most 20 lines.
usage: python3 scripts/led_open_classes.py [r1 r2]"""
import copy
import json
import shutil
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr  # noqa: E402
from router.fr_keepout import fallback  # noqa: E402

OUT = ROOT / "runs/builder/led-open"


def report_of(path, inp):
    return drc.run(path, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)["report"]


def desc_short(it):
    return (it.get("description") or "")[:70]


def unconnected_pairs(rep):
    out = []
    for u in rep.get("unconnected_items") or []:
        its = u.get("items") or []
        out.append({"uuids": frozenset(i.get("uuid") for i in its), "desc": [desc_short(i) for i in its],
                    "net": next((m.group(1) for i in its for m in [__import__("re").search(r"\[([^\]]*)\]", i.get("description", ""))] if m), "")})
    return out


def classify_run(rn):
    d = OUT / ("run-" + rn)
    work = d / "cls"
    work.mkdir(exist_ok=True)
    inp = d / "in.kicad_pcb"
    pre_fb, pre_cl, final = d / "keep/pre_fallback.kicad_pcb", d / "keep/pre_cleanup.kicad_pcb", d / "out.kicad_pcb"
    for src in (pre_fb, pre_cl, final):
        shutil.copy(inp.with_suffix(".kicad_pro"), work / (src.stem + ".kicad_pro"))
    # (a) replay the cleanup on a copy of pre_cleanup, recording each report
    rc = work / "replay.kicad_pcb"
    shutil.copy(pre_cl, rc)
    shutil.copy(inp.with_suffix(".kicad_pro"), rc.with_suffix(".kicad_pro"))
    reports = []

    def run_drc(path):
        r = drc.run(path, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
        reports.append(r["report"])
        return r
    before = fallback.copper_fps(pre_fb)
    cl = fallback.drop_named_own(rc, before, run_drc, time.monotonic() + 1e9)
    cl.pop("last", None)
    # (b) groups of the pre_cleanup board (same normalisation as drop_named_own)
    tree = sexpr.parse_file(pre_cl)
    metrics._normalize_uuids(tree)
    own = {geom.uuid_of(c) for c in geom.copper(tree) if fallback._fp(c) not in before}
    nets = metrics.item_nets(tree)
    group = fallback.own_groups(tree, own, nets)
    gnet = {}
    for u, g in group.items():
        gnet.setdefault(g, nets.get(u, ""))
    kept = fallback.copper_fps(rc)
    items_fp = {geom.uuid_of(c): fallback._fp(c) for c in geom.copper(tree)}
    deleted = {u for u in own if items_fp[u] not in kept}
    # errors naming each deleted group (all rounds)
    named = defaultdict(list)       # group -> [(round, type, other items)]
    for ri, rep in enumerate(reports):
        for v in rep.get("violations") or []:
            if v.get("type") in metrics.ENV_TYPES:
                continue
            its = v.get("items") or []
            for it in its:
                u = it.get("uuid")
                if u in own:
                    named[group[u]].append((ri + 1, v.get("type"), [desc_short(o) for o in its if o.get("uuid") != u]))
    gdel = defaultdict(set)
    for u in deleted:
        gdel[group[u]].add(u)
    # (c) open connections at the three stages
    rep_cl, rep_out = reports[0], report_of(final, inp)
    rep_fb = report_of(pre_fb, inp)
    p_fb, p_cl, p_out = unconnected_pairs(rep_fb), unconnected_pairs(rep_cl), unconnected_pairs(rep_out)
    cl_keys = Counter(p["net"] for p in p_cl)
    rows = []
    lost_by_net = Counter()
    seen_pre = Counter()
    for p in p_out:
        # never connected at pre_cleanup: the same net still had an open connection there
        if seen_pre[p["net"]] < cl_keys[p["net"]]:
            seen_pre[p["net"]] += 1
            rows.append({"p": p, "stage": "open-at-pre_cleanup"})
        else:
            lost_by_net[p["net"]] += 1
            rows.append({"p": p, "stage": "lost-at-cleanup"})
    # counterfactual: restore deleted groups of one kind onto the final board, count open per net again
    def kind(g):
        ts = {t for _, t, _ in named[g]}
        return "A" if ts == {"solder_mask_bridge"} else ("AB" if "solder_mask_bridge" in ts else "B")
    kinds = {g: kind(g) for g in gdel}

    def open_by_net(restore, tag):
        gone = {u for g in gdel for u in gdel[g] if g not in restore}
        t = copy.deepcopy(tree)
        t[:] = [c for c in t if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in gone)]
        pth = work / ("cf-%s.kicad_pcb" % tag)
        metrics._write(t, pth)
        shutil.copy(inp.with_suffix(".kicad_pro"), pth.with_suffix(".kicad_pro"))
        return Counter(p["net"] for p in unconnected_pairs(report_of(pth, inp)))
    out_n = Counter(p["net"] for p in p_out)
    cf = {"A": open_by_net({g for g in gdel if kinds[g] == "A"}, "A"),
          "AB": open_by_net({g for g in gdel if kinds[g] == "AB"}, "AB"),
          "B": open_by_net({g for g in gdel if kinds[g] == "B"}, "B"),
          "all": open_by_net(set(gdel), "all")}
    credit = {k: {n: out_n[n] - cf[k][n] for n in out_n} for k in cf}
    ng = Counter(kinds.values())
    typ = defaultdict(Counter)
    for g in gdel:
        for _, t, _ in named[g]:
            typ[kinds[g]][t] += 1
    out_rows = []
    left = {k: dict(credit[k]) for k in ("A", "AB", "B")}
    for r in rows:
        p = r["p"]
        rec = {"run": rn, "net": p["net"], "items": " | ".join(p["desc"]), "stage": r["stage"]}
        if r["stage"] == "open-at-pre_cleanup":
            rec.update(cls="C", why="no copper joined it at pre_cleanup (A* failed or an earlier stage dropped it)")
        else:
            for k, cl_ in (("A", "A"), ("AB", "A"), ("B", "B")):
                if left[k].get(p["net"], 0) > 0:
                    left[k][p["net"]] -= 1
                    ts = sorted({t for g in gdel if gnet[g] == p["net"] and kinds[g] == k for _, t, _ in named[g]})
                    rec.update(cls=cl_, why="group kind %s: %s" % (k, ",".join(ts)))
                    break
            else:
                rec.update(cls="U", why="restoring no one kind of deleted group closes it")
        out_rows.append(rec)
    det = {"run": rn, "cleanup": cl, "reports": len(reports), "open_fb": len(p_fb), "open_cl": len(p_cl),
           "open_out": len(p_out), "groups_deleted": len(gdel), "items_deleted": len(deleted),
           "group_kinds": dict(ng), "error_types_by_kind": {k: dict(v) for k, v in typ.items()},
           "credit": {k: sum(v.values()) for k, v in credit.items()},
           "deleted_groups": [{"net": gnet[g], "n": len(gdel[g]),
                               "errors": sorted({(t, tuple(o)) for _, t, o in named[g]})[:6]} for g in gdel],
           "errors_pre_cleanup": dict(Counter(v.get("type") for v in reports[0].get("violations") or [])),
           "errors_out": dict(Counter(v.get("type") for v in rep_out.get("violations") or []))}
    (OUT / ("detail-%s.json" % rn)).write_text(json.dumps(det, indent=1, default=str))
    return out_rows, det


def main():
    runs = sys.argv[1:] or ["r2", "r1"]
    allrows, summ = [], {}
    for rn in runs:
        rows, det = classify_run(rn)
        allrows += rows
        c = Counter(r["cls"] for r in rows)
        summ[rn] = {"counts": dict(c), "open_fb": det["open_fb"], "open_pre_cleanup": det["open_cl"], "open_out": det["open_out"],
                    "group_kinds": det["group_kinds"], "credit": det["credit"], "types": det["error_types_by_kind"],
                    "cleanup_deleted": det["cleanup"]["deleted"], "groups_deleted": det["groups_deleted"],
                    "errors_pre_cleanup": det["errors_pre_cleanup"], "errors_out": det["errors_out"]}
        print(rn, json.dumps(summ[rn])[:600])
    with open(OUT / "table.tsv", "w") as f:
        f.write("run\tnet\titems\tstage\tclass\twhy\n")
        for r in allrows:
            f.write("\t".join(str(r.get(k, "")) for k in ("run", "net", "items", "stage", "cls", "why")) + "\n")
    (OUT / "summary.partial.json").write_text(json.dumps(summ, indent=1))


main()
