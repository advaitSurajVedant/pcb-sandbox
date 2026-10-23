import json,glob
for b in ("Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4","74Logic_SA_ADC_SA-ADC","wavegen_waveform-generator"):
    v=[]
    for r in glob.glob("runs/eval/fr-keepout@v*-e11-r*/dev-v2-rs2/pcbench__%s/s0/*.json"%b):
        try:
            j=json.load(open(r))
        except Exception: continue
        if isinstance(j,dict) and "runtime_s" in j: v.append(j["runtime_s"])
    print(b[:12],max(v) if v else None,len(v))
