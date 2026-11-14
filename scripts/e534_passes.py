import re, json
for t in (1, 2):
    D = "runs/eval/fr-keepout@v70-e14-t%d/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/" % t
    print("== t", t)
    for l in open(D + "fr-work/freerouting.log", errors="replace"):
        m = re.search(r"^(\S+ \S+).*pass #(\d+).*in ([\d.]+) seconds with score ([\d.]+) \((\d+) unrouted", l)
        if m:
            print(m.group(1)[11:19], "pass", m.group(2), m.group(3) + "s", "unrouted", m.group(5))
    for l in open(D + "candidate.log").read().splitlines():
        if l.startswith("{"):
            j = json.loads(l)
            e = j.get("e190", {})
            fb = j.get("fallback", {})
            print("total", j.get("total_s"), "fr_final", j.get("fr_final"), "retry_final", j.get("retry_final"))
            print("reroute_s", j.get("reroute", {}).get("s"), "fallback", fb.get("before"), fb.get("after"), j.get("fallback_s"),
                  "pour", j.get("pour", {}).get("before"), j.get("pour", {}).get("after"),
                  "e190", e.get("before"), e.get("after"), e.get("s"), "dangling_s", j.get("dangling", {}).get("s"),
                  "legalize_deleted", j.get("legalize", {}).get("deleted"))
