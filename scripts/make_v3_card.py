"""Write the pcb-6rg run card and update the fr-keepout candidate note: python -m scripts.make_v3_card."""
import json
import shutil

shutil.copy("runs/tmp/wip/compare.json", "registry/runs/2026-10-07-builder-fr-keepout-v3-compare.json")
c = json.load(open("runs/tmp/wip/compare.json"))
card = {
    "run_id": "2026-10-07-builder-fr-keepout-v3-01", "role": "builder", "task": "pcb-6rg",
    "hypothesis": "clamping DSN widths/clearances/via circles to board minima, and widening SES wires narrower "
                  "than min_track_width, removes track_width errors and raises T2",
    "commit": "HEAD + uncommitted work (the driver commits)",
    "config": {"router": "fr-keepout v3", "evaluator": "HEAD eval, --skip-gate, informational"},
    "dataset": "smoke-v1 (14 boards)", "seeds": [0], "budget": {"wall_s": 300, "gpu_h": 0},
    "used": {"wall_s": 1500, "gpu_h": 0},
    "outputs": ["registry/runs/2026-10-07-builder-fr-keepout-v3-compare.json"],
    "informational_metrics": {"per_board [T2_e1, T2_v3, track_width_e1, track_width_v3]":
                              {r["board"]: [r["T2_e1"], r["T2_v3"], r["tw_e1"], r["tw_v3"]] for r in c}},
    "notes": "track_width 0 on all 14 boards. T2 below e1: complex_hierarchy 0.688->0.679 (clamped clearance "
             "changes the Freerouting search, 11 vs 10 unrouted; no legality loss); kit-dev-coldfire 0.669->0.566 "
             "(legal-width DSN: Freerouting leaves 230 unrouted vs 118; e1 counted 145 illegal-width tracks); "
             "video .329->.379, multichannel_mixer 0->.06 (min via 1.5 mm; FR leaves 160 unrouted), stickhub "
             ".748->.885, carte_test .537->.689. Freerouting necks wires below class width at fine-pitch pads "
             "(stickhub 112.4 um vs 150 um class): fixed by SES widening, not in the DSN.",
    "status": "done"}
json.dump(card, open("registry/runs/2026-10-07-builder-fr-keepout-v3-01.json", "w"), indent=1)
p = "router/candidates/fr-keepout.json"
n = json.load(open(p))
n["note"] = ("v3 (pcb-6rg): DSN rule widths/clearances and via padstack circles clamped to .kicad_pro minima; SES "
             "wires narrower than min_track_width widened before import. " + n["note"])
json.dump(n, open(p, "w"))
