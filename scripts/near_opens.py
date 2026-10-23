"""List open connections on near-clean v40 boards (read-only on runs; DRC on a copy)."""
import json, os, re, shutil, subprocess, sys, tempfile
ROOT = "/home/advait/pcb-sandbox"
BOARDS = ["ponchoeduciaaiot_ponchoeduciaaiot", "nunchuk_rf_hw_NunchukRF_V3", "kitspace_BalthazarKeyboard3-keycaps",
          "pwm-2420-lus_pwm-2420-lus",
          "Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"]
out = os.path.join(ROOT, "runs/builder/fr-keepout-near")
os.makedirs(out, exist_ok=True)
res = {}
tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))
for b in BOARDS:
    for r in (1, 2, 3):
        d = f"{ROOT}/runs/eval/fr-keepout@v40-e11-r{r}/dev-v2-rs2/pcbench__{b}/s0"
        w = f"{tmp}/{b[:12]}_{r}"
        os.makedirs(w, exist_ok=True)
        for ext in ("kicad_pcb", "kicad_pro", "kicad_dru"):
            shutil.copy(f"{d}/routed.{ext}", f"{w}/routed.{ext}")
        js = f"{w}/drc.json"
        subprocess.run([f"{ROOT}/tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all",
                        "--all-track-errors", "-o", js, f"{w}/routed.kicad_pcb"], capture_output=True)
        try:
            j = json.load(open(js))
        except Exception as e:
            res[f"{b}|{r}"] = {"err": str(e)}
            continue
        un = []
        for u in j.get("unconnected_items", []):
            un.append([(i.get("description", "")) for i in u.get("items", [])])
        viol = {}
        for v in j.get("violations", []):
            viol[v["type"]] = viol.get(v["type"], 0) + 1
        lines = []
        for l in open(f"{d}/candidate.log", errors="replace"):
            if l.startswith("{") or l.startswith("retry") or re.match(r"dangling-clean: rounds=\d+ deleted=0", l):
                continue
            lines.append(l.rstrip()[:240])
        open(f"{out}/log_{b[:14]}_r{r}.txt", "w").write("\n".join(lines))
        res[f"{b}|{r}"] = {"unconnected": un, "viol": viol, "nlog": len(lines)}
json.dump(res, open(f"{out}/opens.json", "w"), indent=1)
for k, v in res.items():
    print(k[:30], len(v.get("unconnected", [])), v.get("viol"), v.get("nlog"))
