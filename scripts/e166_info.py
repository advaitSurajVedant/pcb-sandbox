import json
R = "runs/e143/e161/pcbench__"
for b in ["OpenHardwareExG_Shield_OpenHardwareExG_Shield", "P8000_WDC_Emulator_P8000_WDC_Emulator"]:
    d = json.load(open(R + b + "/log.json"))
    print(b[:8], {k: d.get(k) for k in ["job_timeout_s", "freerouting_cap_s", "minima", "ses_widened", "extra_fr_args", "threads", "no_fanout"]})
