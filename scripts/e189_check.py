import sys, shutil, json
from pathlib import Path
sys.path.insert(0, ".")
from router.fr_keepout import e182_both as E
root = Path("runs/wt/e14-v53-r1/runs/eval/fr-keepout@v53-e14-c1/dev-v2-rs2")
res = {}
for b in ("pcbench__74Logic_SA_ADC_SA-ADC", "pcbench__4_digit_hex_display_4_digit_display"):
    s0 = root / b / "s0"
    sd = E.suite_dir(s0 / "routed.kicad_pcb")
    res[b] = {"sdir": str(sd)}
    for arm in ("v40", "plan"):
        w = Path("runs/builder/e189") / b / arm
        shutil.rmtree(w, ignore_errors=True)
        w.mkdir(parents=True)
        a = s0 / "e182_arms" / arm
        for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru", "routed.kicad_pcb"):
            if (a / f).exists():
                shutil.copyfile(a / f, w / f)
        for suf in E.RULE_FILES:
            if (sd / ("input." + suf)).is_file():
                shutil.copyfile(sd / ("input." + suf), w / ("input." + suf))
        try:
            res[b][arm] = E.key(w)
        except Exception as ex:
            res[b][arm] = repr(ex)[:150]
print(json.dumps(res, indent=1))
