"""Edit v56's stage map into v58's (reads/writes the file given as argv[1])."""
import json
import sys

p = sys.argv[1]
d = json.load(open(p))
d[0]["label"] = "Plain v40 first"
d[0]["does"] = ("Copy the board and its rule files into a work folder and run plain Router v40 (the same call as its own "
                "version, no extra settings) with the whole board time.")
d[0]["params"] = {"order": "v40 first, plan only if v40 is not clean"}
d[-1]["does"] = ("Score the v40 board under the board's rules; if clean (0 shorts, completion 1.0, 0 rule errors) copy it "
                 "to the output; else run the via-free plan arm with its own board time and keep the better by shorts, "
                 "completion, rule errors (ties keep v40). e182.json holds both keys and each arm's runtime.")
json.dump(d, open(p, "w"))
