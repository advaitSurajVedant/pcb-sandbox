import glob, re
for r in (1, 2, 3):
    for part in ("Horticulture", "pwm-2420-lus", "wavegen"):
        for f in glob.glob(f"runs/eval/fr-keepout@v40-e11-r{r}/dev-v2-rs2/pcbench__{part}*/s0/candidate.log"):
            m = re.findall(r'"total_s": ([0-9.]+)', open(f, errors="replace").read())
            print(r, part, m[-1:] )
