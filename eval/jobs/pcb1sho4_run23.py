import subprocess
R = "/home/advait/pcb-sandbox"
cmd = "uv run python /home/advait/pcb-sandbox/runs/referee/pcb-ugt1n/keep.py INPUT.kicad_pcb FIXED.json OUT.kicad_pcb"
for k in (2, 3):
    rid = f"joint-search-v10-place-v2-rs2-e14-pin74-r{k}"
    r = subprocess.run(["uv", "run", "python", "eval/jobs/place_release.py", rid, "--source", "placer", "--manifest",
                        "eval/suites/rs/place-v2-rs2/place-v2-rs2.json", "--jobs", "4", "--cpus", "8-15,24-31",
                        "--commit", "6303c4b7f", "--cmd", cmd, "--pin-spec", "data/e575_pin_v74.json"], cwd=R)
    print(rid, r.returncode, flush=True)
