p = "router/learn/viaspot/train.py"
s = open(p).read()
a = s.index("def sample(")
s = s[:a] + '''def sample(box, rng, dev):
    m, padt, cells = box
    j = int(rng.choice(m["pos"]))
    n = len(cells)
    f_all = feats(m, cells)
    near = np.argsort(np.minimum(f_all[:, 2], f_all[:, 5]))[: NNEG * 4]
    neg = np.concatenate([rng.choice(n, NNEG // 2, replace=n < NNEG // 2), rng.choice(near, NNEG - NNEG // 2)])
    neg = neg[neg != j]
    ids = np.concatenate([[j], neg])
    c = torch.from_numpy(cells[ids].astype(np.int64)).to(dev)
    return patches(padt, c), torch.from_numpy(f_all[ids]).to(dev)


def ranks_of(sc, pos):
    return [int((sc < sc[j]).sum()) + 1 for j in pos]


def summ(r):
    r = sorted(r)
    n = max(1, len(r))
    return {"n": len(r), "median_rank": r[len(r) // 2] if r else None, "top40": round(sum(x <= 40 for x in r) / n, 3),
            "top200": round(sum(x <= 200 for x in r) / n, 3)}


def evaluate(net, boxes, dev, limit=0):
    """Rank of every designer cell among all cells of its box: the net and the two plain rules (same boxes)."""
    rn, ra_, rb_ = [], [], []
    net.eval()
    with torch.no_grad():
        for m, padt, cells in (boxes[:limit] if limit else boxes):
            f = feats(m, cells)
            sc = []
            for s in range(0, len(cells), 4096):
                c = torch.from_numpy(cells[s:s + 4096].astype(np.int64)).to(dev)
                sc.append(net(patches(padt, c), torch.from_numpy(f[s:s + 4096]).to(dev)).cpu().numpy())
            sc = -np.concatenate(sc)
            ra, rb = rules(m, cells)
            rn += ranks_of(sc, m["pos"])
            ra_ += ranks_of(ra, m["pos"])
            rb_ += ranks_of(rb, m["pos"])
    net.train()
    return {"net": summ(rn), "rule_pad_line": summ(ra_), "rule_nearest_pad": summ(rb_)}


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    dry = "--dry" in sys.argv
    epochs = int(a[0]) if a else 8
    maxf = int(a[1]) if len(a) > 1 else 0
    bs = int(a[2]) if len(a) > 2 else 32
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tr, ho = load("train_*.npz", maxf), load("heldout_*.npz", maxf)
    tr = [(m, prep(c, dev), y) for m, c, y in tr]
    ho = [(m, prep(c, dev), y) for m, c, y in ho]
    print({"train_boxes": len(tr), "heldout_boxes": len(ho), "dev": dev}, flush=True)
    net = Net().to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, max(1, epochs))
    rng = np.random.default_rng(0)
    t0, hist = time.time(), []
    tgt = torch.zeros(bs, dtype=torch.long, device=dev)
    for ep in range(epochs):
        order = rng.permutation(len(tr))
        tot, nb = 0.0, 0
        for s in range(0, len(order), bs):
            ids = order[s:s + bs]
            ps, fs = zip(*[sample(tr[i], rng, dev) for i in ids])
            n = [len(x) for x in ps]
            sc = net(torch.cat(ps), torch.cat(fs))
            lists = torch.nn.utils.rnn.pad_sequence(list(sc.split(n)), batch_first=True, padding_value=-1e9)
            loss = Fn.cross_entropy(lists, tgt[:len(ids)])
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss)
            nb += 1
            if nb % 10 == 0:
                print({"epoch": ep, "batch": nb, "loss": round(tot / nb, 4), "s": round(time.time() - t0)}, flush=True)
            if dry:
                break
        sched.step()
        h = {"epoch": ep, "loss": round(tot / max(1, nb), 4), "s": round(time.time() - t0)}
        if dry or ep % 2 == 1 or ep == epochs - 1:
            h["heldout"] = evaluate(net, ho, dev, 4 if dry else 0)["net"]
        hist.append(h)
        print(h, flush=True)
        if dry:
            break
    if not dry:
        OUT.mkdir(parents=True, exist_ok=True)
        torch.save(net.state_dict(), OUT / "viaspot.pt")
        sub = [tr[i] for i in np.random.default_rng(1).permutation(len(tr))[:400]]
        res = {"loss_per_epoch": hist, "epochs": epochs, "train_eval_boxes": len(sub), "heldout_boxes": len(ho),
               "train": evaluate(net, sub, dev), "heldout": evaluate(net, ho, dev), "seconds": round(time.time() - t0)}
        json.dump(res, open(OUT / "train.json", "w"), indent=1)
        print(json.dumps({k: res[k] for k in ("train", "heldout")}), flush=True)


if __name__ == "__main__":
    main()
'''
open(p, "w").write(s)
