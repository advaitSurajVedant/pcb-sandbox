p = "scripts/e344_build.py"
s = open(p).read()
s = s.replace('''ROWS_ONLY = "--rows-only" in sys.argv; sys.argv = [a for a in sys.argv if a != "--rows-only"]''',
'''MODELS = "--models" in sys.argv; sys.argv = [a for a in sys.argv if a != "--models"]   # E344 step 6: pad-pass / within-0.2 of the two trained models on val boards -> rows_model.jsonl
ROWS_ONLY = "--rows-only" in sys.argv or MODELS; sys.argv = [a for a in sys.argv if a != "--rows-only"]''')
s = s.replace('''                    if ROWS_ONLY:
                        r["S_found"]''','''                    if MODELS:
                        import torch
                        sys.path.insert(0, str(ROOT / "scripts"))
                        from e344_props import exit_mark
                        for key, t in (("Mr", "ribbon"), ("Me", "exit")):
                            xx = x if t == "ribbon" else exit_mark(x, ev)
                            with torch.no_grad():
                                pw = NETS[t](torch.from_numpy(xx.astype(np.float32))[None])[0].numpy()
                            r[key + "_pass"] = Wn.passes(pw, width, oth, wo, nu); r[key + "_close"] = bool(Wn.close(pw, path))
                    if ROWS_ONLY:
                        r["S_found"]''')
s = s.replace('''def load_ap():''','''NETS = {}
if MODELS:
    import torch
    from router.learn import e344_fanout as F
    for t in ("ribbon", "exit"):
        ck = torch.load(ROOT / "runs/builder/e344/job" / (t + ".pt"), map_location="cpu")
        NETS[t] = F.Net(); NETS[t].load_state_dict(ck["state"]); NETS[t].eval()


def load_ap():''',1)
s = s.replace('("rows_exit.jsonl" if ROWS_ONLY else "rows.jsonl")','("rows_model.jsonl" if MODELS else "rows_exit.jsonl" if ROWS_ONLY else "rows.jsonl")')
s = s.replace('("boards_exit.json" if ROWS_ONLY else "boards.json")','("boards_model.json" if MODELS else "boards_exit.json" if ROWS_ONLY else "boards.json")')
s = s.replace('for k in ("train", "val") for n in sp[k]','for k in (("val",) if MODELS else ("train", "val")) for n in sp[k]')
open(p, "w").write(s)
