"""pcb-vfti: build runs/builder/fr-keepout-v32/table.json + table.md from fixed/*.jsonl."""
import glob
import json

rows = []
for f in sorted(glob.glob("runs/builder/fr-keepout-v32/fixed/*.jsonl")):
    rows += [json.loads(ln) for ln in open(f)]
T = ["4_digit", "Balthazar", "ExG", "P8000", "dropbot", "srambo"]
rows.sort(key=lambda r: (r["board"], r["tag"][:2] != "on", r["route"]))
out = []
for r in rows:
    mode = "ON" if r["tag"].startswith("on") else "OFF"
    e = r.get("early") or {}
    out.append(dict(board=r["board"].split("__", 1)[1][:34], mode=mode, route=r["route"], clean=r.get("clean"),
                    open=r.get("open"), errors=r.get("errors"), fired=e.get("fired"), rr_open=r.get("rr_before"),
                    fb_start=r.get("fb_start"), fb_stopped=r.get("fb_stopped"), total_s=r.get("total_s")))
json.dump(out, open("runs/builder/fr-keepout-v32/table.json", "w"), indent=1)
L = ["| board | mode | r | clean | open | err | fired | open@reroute | fb start s | fb stop | total s |", "|" + "---|" * 11]
for o in out:
    L.append("| " + " | ".join(str(o[k]) for k in ("board", "mode", "route", "clean", "open", "errors", "fired", "rr_open",
                                                     "fb_start", "fb_stopped", "total_s")) + " |")
open("runs/builder/fr-keepout-v32/table.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))
