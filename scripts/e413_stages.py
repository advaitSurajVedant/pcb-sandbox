"""Write the v67 stage map (v63's, rules stage with the scoped neck switch) to the path in argv[1]."""
import json, subprocess, sys
s = json.loads(subprocess.run(["python3", "tools/lab.py", "version", "stages", "fr-keepout-v63"], capture_output=True, text=True, check=True).stdout)
for st in s:
    if st["id"] == "rules":
        st["params"] = dict(st.get("params") or {}, neck_walled="scoped: only the nets in data/neck_walled_pins.json for this board, at the narrowest width its own rules pass")
        st["does"] = st["does"].rstrip(".") + "; for the listed walled power-pin nets of ExG and pwm, use the narrow legal width."
json.dump(s, open(sys.argv[1], "w"), indent=1)
