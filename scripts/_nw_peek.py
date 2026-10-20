import json, os
from pathlib import Path
d = json.load(open("eval/suites/rs/dev-v2-rs/pcbench__4_digit_hex_display_4_digit_display/input.rules.json"))
print(list(d))
for k in ("classes", "class_width_rules", "net_classes", "nets"):
    if k in d:
        print(k, json.dumps(d[k])[:600])
R = Path("runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs")
b = R / "pcbench__4_digit_hex_display_4_digit_display"
print(sorted(os.listdir(b))[:20])
for s in sorted(os.listdir(b))[:1]:
    if (b / s).is_dir():
        print(s, sorted(os.listdir(b / s))[:25])
P = Path("runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r3")
print(sorted(os.listdir(P))[:5])
print([x for x in os.listdir("runs/fixtures") if "4_digit" in x])
