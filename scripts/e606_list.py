import json,glob,os
for b in ["VariableGainAmplifier_AnalogFrontEnd","kitspace_USB-C-Screen-Adapter-LDR6023SS","FlashProgrammer_flash_programmer","LiPoSensor_lipo_sensor","LED_port-status_LED_port-status","TMC261-stepstick_TMC261-stepstick-v1.1"]:
    for l in open("runs/e601/rows.jsonl"):
        r=json.loads(l)
        if r["board"]==b and r.get("kept"): print(b[:12],r["arm"],r["run"],r["opens"],r["route_s"],r["budget_s"],r["drc"],r["causes"]); 
    print(sorted(os.listdir("runs/e601/out/"+b)))
