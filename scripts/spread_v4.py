"""Summarize spread-v4 reps (informational). Writes runs/builder/spread-v4/summary.json."""
import json
import re
import statistics as st

rows = []
for k in (1, 2, 3):
    for line in open(f"runs/builder/spread-v4/rep{k}/results.jsonl"):
        r = json.loads(line)
        t = r["tiers"]
        ci = r["candidate_info"]
        try:
            log = open(f"runs/builder/spread-v4/rep{k}/{r['board']}/s0/candidate.log").read()
        except OSError:
            log = ""
        rows.append(dict(
            rep=k, board=r["board"], T2=t["T2_legal_completion"], T3=t["T3_drc_errors"],
            vias=t["T5_vias"], runtime_s=r["runtime_s"], fr_unrouted=ci["fr_final"]["unrouted"],
            legalize_deleted=ci["legalize"]["deleted"], legalize_passes=ci["legalize"]["passes"],
            job_timeout_s=ci["job_timeout_s"], fr_exit=ci["freerouting_exit"],
            log_timeout=bool(re.search("timeout", log, re.I)),
            detail=t.get("detail")))
summ = {}
for b in sorted({r["board"] for r in rows}):
    v = [r["T2"] for r in rows if r["board"] == b]
    summ[b] = dict(min=min(v), mean=st.mean(v), max=max(v), n=len(v))
json.dump(dict(rows=rows, summary=summ), open("runs/builder/spread-v4/summary.json", "w"), indent=1, default=str)
for r in rows:
    print({k: r[k] for k in ("rep", "board", "T2", "T3", "vias", "fr_unrouted", "legalize_deleted", "log_timeout")})
print(json.dumps(summ))
