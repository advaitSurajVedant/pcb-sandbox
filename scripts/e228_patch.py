p = 'router/learn/viaspot/e228_measure.py'
s = open(p).read()
a = s.index('def work_file')
b = s.index('TARGETS = ')
new = '''def work_conn(args):
    f, i = args
    import torch
    from router.learn.viaspot import train as T
    from e206_offline import xy, base_idx
    torch.set_num_threads(1)
    net = T.Net()
    net.load_state_dict(torch.load("runs/builder/e125/viaspot.pt", map_location="cpu"))
    net.eval()
    z = np.load(f)
    m = json.loads(str(z["meta"]))[i]
    cells = z[f"cells{i}"]
    px, py = xy(m, cells)
    pos = m["pos"]

    def near(q):
        return min(math.hypot(px[q] - px[p], py[q] - py[p]) for p in pos) <= R
    r = {"file": os.path.basename(f), "i": i, "conns": 1, "rule": int(near(base_idx(m, px, py)))}
    fe = T.feats(m, cells)
    for v in VARS:
        padt = T.prep(zero(z[f"crop{i}"], v), "cpu")
        sc = []
        with torch.no_grad():
            for s in range(0, len(cells), 4096):
                c = torch.from_numpy(cells[s:s + 4096].astype(np.int64))
                sc.append(net(T.patches(padt, c), torch.from_numpy(fe[s:s + 4096])).numpy())
        r[v] = int(near(int(np.argmax(np.concatenate(sc)))))
    return r


def heldout():
    fs = sorted(glob.glob("runs/builder/e125/data/heldout_*.npz"))
    tasks = [(f, i) for f in fs for i in range(len(json.loads(str(np.load(f)["meta"]))))]
    pp = OUT / "heldout_partial.json"
    rows = json.load(open(pp)) if pp.exists() else []
    rows = [r for r in rows if "i" in r]
    done = {(r["file"], r["i"]) for r in rows}
    todo = [t for t in tasks if (os.path.basename(t[0]), t[1]) not in done]
    with Pool(24) as p:
        for r in p.imap_unordered(work_conn, todo):
            rows.append(r)
            json.dump(rows, open(pp, "w"))
    if len(rows) < len(tasks):
        return
    json.dump(rows, open(OUT / "heldout.json", "w"))
    n = len(rows)
    print({k: round(sum(r[k] for r in rows) / n, 3) for k in KEYS}, n)


'''
open(p, 'w').write(s[:a] + new + s[b:])
