import json
d = 'runs/builder/riser-neck-route/'
r1 = json.load(open(d + 'result.json'))
r2 = json.load(open(d + 'result-r2.json'))


def row(tag, seed, r):
    c = r['count']
    return {"route": tag, "seed": seed, "closed_strict": c['closed_strict'], "closed_loose": c['closed_loose'],
            "nets_nothing_open": r.get('nets_nothing_open'), "open_before": r.get('baseline_open'),
            "open_after": r['open'], "T0": r['T0'], "T1": r['T1'], "T2": r['T2'], "T3": r['T3'],
            "violation_types": c['types'], "new_types": r['new_type_counts'], "wall_s": r['wall_s'],
            "load_at_start": r.get('loadavg_before'), "ses_sha256": (r.get('ses_sha256') or {}).get('p2-0.ses')
            or __import__('hashlib').sha256(open(d + 'in/fr-work/p2-0.ses', 'rb').read()).hexdigest(),
            "len_mm": r.get('len_mm')}


rows = [row('1', 0, r1), row('r2', 1, r2),
        {"route": "r3", "seed": 2, "status": "NOT RUN",
         "gate": "1-minute load >= 1.0 (1.14, ~1.05, ~1.0 on three tries right after r2)"}]
out = {"informational": True, "word": "NOT MEASURED",
       "reason": "r3 answered NOT RUN on 3 tries (load gate). Step 4: r2 .ses differs from route 1's, so the seed acts (not DETERMINISTIC)",
       "partial": "2 of 2 measured routes read closed_strict 31 (>=28), no new violation types, T0 true",
       "rows": rows}
json.dump(out, open(d + 'repeat.json', 'w'), indent=1)
print(json.dumps(out)[:300])
