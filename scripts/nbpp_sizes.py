import subprocess
base = 'runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs/pcbench__%s/s0/input.kicad_pcb'
for b in ['mppt-2420-hc_mppt-2420-hc', 'pwm-2420-lus_pwm-2420-lus', 'kitspace_dropbot-front-panel']:
    o = subprocess.run(['python3', 'tools/board_summary.py', base % b], capture_output=True, text=True).stdout
    print(b, [ln[:160] for ln in o.splitlines() if 'bbox' in ln.lower() or 'size' in ln.lower() or 'layers' in ln.lower()][:3])
