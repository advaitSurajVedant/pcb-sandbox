import json
import os

p = os.environ["TMPDIR"] + "/stages.json"
d = json.load(open(p))
i = [s["id"] for s in d].index("fallback")
fb = d[i]
fb.setdefault("params", {})["window_share"] = "with --learned-vias the grid fallback ends halfway through the window v40 leaves"
d.insert(i + 1, {
    "id": "learned-vias", "label": "Close via opens with learned via spots", "kind": "learn",
    "does": "The grouped-via finisher closes the via-cause open connections, picking via spots by the E076 network's via probability (computed live on CPU); kept only if shorts, opens and errors do not rise.",
    "params": {"switch": "--learned-vias", "site_score": "learned", "model": "runs/builder/e076/train/t1/model.pt",
               "model_sha256": "ebe3e34fb305da49554f4e4d876d6b6147ba7ec03fdaaaf1d5b8e0af10bc1420", "device": "cpu",
               "time": "second half of the window left after Freerouting, min 15 s"}})
json.dump(d, open(p, "w"))
