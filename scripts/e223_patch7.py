p = "router/bundle_after.py"
s = open(p).read()
s = s.replace('''    frs = float(a[a.index("--fr-s") + 1]) if "--fr-s" in a else 0.0
''', '''    frs = float(a[a.index("--fr-s") + 1]) if "--fr-s" in a else 0.0
    cross = float(a[a.index("--cross-cost") + 1]) if "--cross-cost" in a else 0.0   # step 3: step surcharge on other nets' copper
    global MAXROOM
    if "--max-cut" in a:
        MAXROOM = int(a[a.index("--max-cut") + 1])
''')
s = s.replace('"--n", "--only", "--fr-s")', '"--n", "--only", "--fr-s", "--cross-cost", "--max-cut")')
s = s.replace('''            fp, nfree, _ = run_core(w / "free.kicad_pcb", "laid_free")
''', '''            if cross:   # the path search sees the routed board's tracks as costed (not hard) obstacles
                os.environ["E223_COSTBOARD"], os.environ["E223_CROSS"] = str(ripped), str(cross)
            fp, nfree, _ = run_core(w / "free.kicad_pcb", "laid_free")
            os.environ.pop("E223_COSTBOARD", None)
            os.environ.pop("E223_CROSS", None)
''')
s = s.replace('''                rec["room_would_cut"] = len(json.loads(Path(str(w / "roomed.kicad_pcb") + ".rm").read_text()))
''', '''                rec["room_would_cut"] = len(json.loads(Path(str(w / "roomed.kicad_pcb") + ".rm").read_text()))
                if nc < 0:
                    rec["why"] = "over cap"
''')
s = s.replace('''            fr = fr_cleanup(laid, nets | cutnets, frs, w / "fr.kicad_pcb")
''', '''            secs_ = max(frs, 15.0 * len(cutnets)) if cross else frs
            rec["fr_s"] = secs_
            fr = fr_cleanup(laid, nets | cutnets, secs_, w / "fr.kicad_pcb")
''')
open(p, "w").write(s)
