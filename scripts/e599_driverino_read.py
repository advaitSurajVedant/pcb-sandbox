import hashlib, json, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
rec = root / "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2/kitspace_Driverino-Shield/place"
recwork = rec / "placed.ps-work"
pick = root / "runs/e599/pick/kitspace_Driverino-Shield"
sh = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:8] if p.exists() else "-"
log = json.loads((rec / "placer.log").read_text().splitlines()[0])
print("record argv-ish keys:", {k: v for k, v in log.items() if k != "trials"})
for t in log["trials"]:
    v = t["setting"]
    row = [sh(recwork / v / "placed.kicad_pcb")] + [sh(pick / f"s{s}/work/{v}/placed.kicad_pcb") for s in range(3)]
    print(v, "rec", t["value"], t["route_s"], t["value_s"], "sha rec/s0/s1/s2", row)
for s in range(3):
    for v in ("icm4", "spread0", "spread3", "v4-spread2"):
        d = pick / f"s{s}/work/{v}"
        for f in sorted(d.glob("val4/**/*.json"))[:3]:
            print(s, v, f.name, f.read_text()[:150].replace("\n", " "))
        rl = d / "router.log"
        if rl.exists():
            print(s, v, "router.log tail:", rl.read_text()[-200:].replace("\n", " | "))
