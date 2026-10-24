import json

p = "router/candidates/fr-keepout.json"
d = json.load(open(p))
cmd = d["command"]
for flag in ("--dangling-keep-connected", "--dangling-trim-overhang"):
    cmd.remove(flag)
k = cmd.index("--post-retries")
del cmd[k:k + 2]
d["command"] = cmd
d["note"] = ("v47 (pcb-c0hx, E079): Router v40's command (v46's without --dangling-keep-connected, "
             "--dangling-trim-overhang and --post-retries) plus step snapshots: with PCB_STAGES=1 the board after each "
             "stage goes to stages/ beside the output (router/fr_keepout/snaps.py). Nothing else changes. "
             "Older notes (v46 and before): git history of this file.")
d["version"] = 47
json.dump(d, open(p, "w"))
print(cmd)
