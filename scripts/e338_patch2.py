p = "router/e338_lay_search.py"
s = open(p).read()
s = s.replace('"WO": {"E338_LAY": "W", "E337_ORACLE": "O"}}', '"WO": {"E338_LAY": "W", "E337_ORACLE": "O"},\n        "DX": {"E338_EXACT": "1"}, "WX": {"E338_LAY": "W", "E338_EXACT": "1"},\n        "RA": {"E338_REPLAY": "1", "E337_ORACLE": "L"}, "RX": {"E338_REPLAY": "1", "E337_ORACLE": "L", "E338_EXACT": "1"}}')
s = s.replace('OUT = ROOT / "runs/builder/e338"', 'OUT = ROOT / "runs/builder/e338/step3"')
s = s.replace('''    try:
        lj = json.loads''', '''    if arm in ("RA", "RX"):
        try:
            lj = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])
            rp = [g["replay"] for g in lj["groups"] if "replay" in g]
            return dict(row, status="ok", secs=round(time.time() - t0, 1), groups=len(rp), wires=sum(x["wires"] for x in rp),
                        tot_mm=round(sum(x["tot_mm"] for x in rp), 1), pad_mm=round(sum(x["blocked_pad_mm"] for x in rp), 1),
                        edge_mm=round(sum(x["blocked_edge_mm"] for x in rp), 1), sealed=sum(x["sealed"] for x in rp))
        except Exception as e:
            return dict(row, status="scoreerr:" + str(e)[:80])
    try:
        lj = json.loads''', 1)
s = s.replace('''                   secs=round(time.time() - t0, 1))
    except Exception as e:
        row.update(status="scoreerr''', '''                   secs=round(time.time() - t0, 1))
        try:
            o_ = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/e338_clr.py"), str(wd / "input.kicad_pcb"), str(wd / "lay.kicad_pcb")],
                                capture_output=True, text=True, timeout=120, cwd=ROOT)
            row["clr_errs"] = json.loads(o_.stdout.strip().splitlines()[-1])["errs"]
        except Exception as e:
            row["clr_errs"] = -1
    except Exception as e:
        row.update(status="scoreerr''', 1)
s = s.replace('default="D,W,WO"', 'default="D,W,DX,WX"')
open(p, "w").write(s)
