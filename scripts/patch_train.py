p = "router/learn/viaspot/train.py"
s = open(p).read()
s = s.replace('''    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tr, ho = load("train_*.npz", maxf), load("heldout_*.npz", maxf)''', '''    dev = "cuda" if torch.cuda.is_available() else "cpu"
    opts = {x.split("=")[0]: x.split("=")[1] for x in sys.argv[1:] if x.startswith("--") and "=" in x}
    upto = int(opts.get("--upto", epochs))
    evalpart = opts.get("--eval")
    tr, ho = load("train_*.npz", maxf), load("heldout_*.npz", maxf)''')
s = s.replace('''    t0, hist = time.time(), []
    tgt =''', '''    t0, hist, ep0 = time.time(), [], 0
    ck = OUT / "ckpt.pt"
    if evalpart:
        net.load_state_dict(torch.load(OUT / "viaspot.pt"))
        if evalpart == "train":
            boxes = [tr[i] for i in np.random.default_rng(1).permutation(len(tr))[:150]]
        else:
            k = int(evalpart[2:])
            boxes = ho[k::2]
        r = evaluate(net, boxes, dev)
        r["boxes"] = len(boxes)
        json.dump(r, open(OUT / f"eval_{evalpart}.json", "w"), indent=1)
        print(json.dumps(r), flush=True)
        return
    if ck.exists():
        c = torch.load(ck, weights_only=False)
        net.load_state_dict(c["net"])
        opt.load_state_dict(c["opt"])
        sched.load_state_dict(c["sched"])
        rng.bit_generator.state = c["rng"]
        hist = c["hist"]
        ep0 = c["ep"]
    tgt =''')
s = s.replace("    for ep in range(epochs):\n        order", "    for ep in range(ep0, min(epochs, upto)):\n        order")
s = s.replace('''    if not dry:
        OUT.mkdir(parents=True, exist_ok=True)
        torch.save(net.state_dict(), OUT / "viaspot.pt")
''', '''    if not dry:
        OUT.mkdir(parents=True, exist_ok=True)
        torch.save(net.state_dict(), OUT / "viaspot.pt")
        torch.save({"net": net.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(),
                    "rng": rng.bit_generator.state, "hist": hist, "ep": len(hist)}, ck)
        json.dump({"loss_per_epoch": hist, "epochs": epochs}, open(OUT / "loss.json", "w"), indent=1)
        return
''')
open(p, "w").write(s)
