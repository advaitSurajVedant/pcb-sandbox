import json
D = "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0/"
p = json.load(open(D + "input.kicad_pro"))
r = p["board"]["design_settings"]["rules"]
print({k: v for k, v in r.items() if "min_" in k})
print([(c["name"], c["track_width"], c["clearance"]) for c in p["net_settings"]["classes"]])
