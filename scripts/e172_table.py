import json
rows = {
    "Balthazar": [10, 5, "fallback starts 364 of 917 s; batch 2 took 357 s, accepted 0"],
    "Nunchuk": [2, 2, "fallback starts 93.5 of 560 s, ends in 4.6 s, accepted 0"],
    "poncho": [3, 1, "n/a"],
    "pwm": [6, 6, "n/a (p2-out-0 shows 6 live + 4 dead)"],
}
out = dict(per_board=rows, fields="fr_output_opens, final_opens, fallback time", laid_by_fr_deleted=0,
           same_opens_in_6_runs=True, clean_runs=0)
json.dump(out, open("runs/builder/e172/table.json", "w"), indent=1)
