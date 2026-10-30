import json
for b in ("120", "pslab"):
    for a in "MRN":
        d = json.load(open(f"runs/builder/e242/{b}-{a}/info.json"))
        print(b, a, d["via_opens_before"], d.get("via_opens_after"), d.get("via_nets_before"),
              d.get("via_nets_fully_connected"), d.get("via_net_opens_closed"), d["score_before"],
              d["score_after"], d["new_shorts"], d["new_errors"], d["new_types"], d["kept"], d["s"], d["job_s"])
