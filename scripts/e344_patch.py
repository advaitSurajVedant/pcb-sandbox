from pathlib import Path
p = Path(__file__).resolve().parent / "e344_build.py"
s = p.read_text()
s = s.replace('''                    rp = Wn.rule_path(width, oth, wo, nu, tv)
''', '''                    rp = Wn.rule_path(width, oth, wo, nu, tv)
                    ev = float(np.clip(lab[-1][1], -Wn.V + 0.2, Wn.V - 0.2))
                    ep = Wn.rule_path(width, oth, wo, nu, ev)        # exit rule: aimed at the designer's own exit point
                    r["E_pass"] = Wn.passes(ep, width, oth, wo, nu); r["E_close"] = bool(Wn.close(ep, path))
                    if ROWS_ONLY:
                        r["S_found"] = r["S_pass"] = r["S_close"] = False; xs.append(None); rows.append(r); continue
''')
s = s.replace('OUT = ROOT / "runs/builder/e344"\n', 'OUT = ROOT / "runs/builder/e344"\nROWS_ONLY = os.environ.get("E344_ROWS_ONLY") == "1"   # only the exit-rule rows -> rows_exit.jsonl, data/ untouched\n')
s = s.replace('''        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez''', '''        if ROWS_ONLY:
            for r in rows:
                r["board"] = n
            return n, {"windows": len(xs), "rows": rows}
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez''')
s = s.replace('open(OUT / "rows.jsonl", "w")', 'open(OUT / ("rows_exit.jsonl" if ROWS_ONLY else "rows.jsonl"), "w")')
s = s.replace('open(OUT / "boards.json", "w")', 'open(OUT / ("boards_exit.json" if ROWS_ONLY else "boards.json"), "w")')
p.write_text(s)
