"""Part 1 of pcb-i5ps: per-board stage table from stored Referee runs (no routing).
usage: stops_v35.py [--keys] ; writes runs/builder/fr-keepout-v35/stops_raw.md
"""
import json, sys, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
runs = {"v30r1": "fr-keepout@v30-e9-r1", "v30r2": "fr-keepout@v30-e9-r2", "v30r3": "fr-keepout@v30-e9-r3",
        "v34r1": "fr-keepout@v34-e9-r1"}
if "--keys" in sys.argv:
    r = json.loads(open(root / "runs/eval" / runs["v34r1"] / "dev-v2-rs/results.jsonl").readline())
    print([k for k in r if k != "candidate_info"])
    print({k: v for k, v in r.items() if k not in ("candidate_info", "input_sha256", "routed_sha256")})
    sys.exit()
out = root / "runs/builder/fr-keepout-v35"
out.mkdir(parents=True, exist_ok=True)
lines = []
for tag, d in runs.items():
    p = root / "runs/eval" / d / "dev-v2-rs/results.jsonl"
    if not p.exists():
        continue
    for ln in open(p):
        r = json.loads(ln)
        ci = r.get("candidate_info", {})
        rr = ci.get("reroute", {})
        fb = ci.get("fallback", {})
        rp = ci.get("fr_ripup", {})
        t = r.get("tiers", {})
        rj = t.get("detail", {}).get("required_joins", {})
        row = {"board": r["board"].split("__", 1)[-1][:28], "open": rj.get("suite_nets", 0) - rj.get("made", 0),
               "errs": t.get("T3_drc_errors"), "clean": t.get("clean_pass"), "run_s": r.get("runtime_s")}
        lines.append(json.dumps({"tag": tag, **row,
                                 "fr_final": ci.get("fr_final"),
                                 "rr_before": rr.get("before"), "rr_after": rr.get("after"), "rr_s": rr.get("s"),
                                 "rr_rem": rr.get("remaining_s"),
                                 "fb_tried": fb.get("tried"), "fb_added": fb.get("added"), "fb_fail": fb.get("routed_fail"),
                                 "fb_before": fb.get("before"), "fb_after": fb.get("after"), "fb_left": fb.get("end_left_s"),
                                 "rp_att": len(rp.get("attempts", [])), "rp_kept": rp.get("kept"),
                                 "total_s": ci.get("total_s")}))
(out / "stage_rows.jsonl").write_text("\n".join(lines))
print(len(lines), "rows")
