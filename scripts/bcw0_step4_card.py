"""pcb-bcw0 step 4: finish step4.json and write the run card."""
import json

p = "runs/builder/pcb-bcw0/step4.json"
d = json.load(open(p))
d["finisher_cannot_clean"] = ["mppt-2420-hc_mppt-2420-hc", "pwm-2420-lus_pwm-2420-lus"]
d["part2_result"] = ("open_first rip-up (open net routed first, at most 2 nets ripped) kept 0 moves on all 4: opens "
                     "mppt 1->1, pwm 5->5, Balthazar 9->6, ExG 14->10 (same as step 3); mppt: even with GPIOB_2 ripped "
                     "and +3V3 routed first the gap stays open => pads of other nets in the QFP field block the "
                     "rule-set-width path (case d); finisher seconds 53/279/278/276; errors not worse. No target "
                     "clean, so no fr-keepout-v37.")
json.dump(d, open(p, "w"), indent=1)
card = json.load(open("registry/runs/2026-10-21-builder-bcw0-step3-bundle-moves.json"))
card.update(
    run_id="2026-10-21-builder-bcw0-step4-power-net-opens",
    hypothesis=("the 6 power-net opens on mppt-2420/pwm-2420 are blocked by single wires that a rip-up routing the "
                "open first (at most 2 nets ripped) can clear"),
    commit="working tree (ripup.py open_first, finisher.py --open-first; tests/test_finisher_moves.py; scripts/bcw0_step4*.py)",
    config={"budget_s": "150+150 s, 4 boards parallel, CPUs 0-7,16-23",
            "switch": "finisher.py --moves --open-first (opt-in; off = v34 byte-identical)"},
    outputs=["runs/builder/pcb-bcw0/step4.json", "runs/builder/pcb-bcw0/step4_run.json", "runs/builder/pcb-bcw0/step4/"],
    used={"wall_s": 900, "gpu_h": 0},
    informational_metrics={
        "opens_after": {"mppt": 1, "pwm": 5, "Balthazar": 6, "ExG": 10}, "wire_kept": 0,
        "cause": "5 of 6 opens were poured by the designer (zone absent from the starter board); path blocked by pads and wires of a QFP pin field",
        "verdict": "finisher cannot clean mppt-2420 or pwm-2420; no v37"})
json.dump(card, open("registry/runs/2026-10-21-builder-bcw0-step4-power-net-opens.json", "w"), indent=1)
