import json
d = json.load(open("eval/suites/rs/dev-v2-rs2/dev-v2-rs2.json"))
cs = d.get("cases") or d.get("boards")
for c in cs:
    if any(s in c["id"] for s in ("ExG_Shield_Open", "P8000", "wavegen_waveform-generator")) and "Test" not in c["id"]:
        print({k: v for k, v in c.items() if k != "required"})
