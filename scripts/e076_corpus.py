"""E076 step 1: per-connection dataset from the designers' routed boards (run with /usr/bin/python3: needs pcbnew).

usage: /usr/bin/python3 scripts/e076_corpus.py build [--shard k/N]   -> runs/builder/e076/corpus/<board>.npz + done/<board>.json
       /usr/bin/python3 scripts/e076_corpus.py card                  -> runs/builder/e076/data_card.json (+ splits.json)
       /usr/bin/python3 scripts/e076_corpus.py check                 -> label coverage on 3 boards
Grid: tile = 4 track pitches (E074 planner). Sample = one net (2+ pads, not poured), crop 64x64 tiles around its pad span +
margin 6; span larger than the crop is downscaled by k=2..4 (area mean / max for labels), larger still is skipped.
x (8 ch, uint8 0..255): own pads F, B; other pads F, B; through-hole pads; blocked (outside outline + keepouts, F|B);
edge distance; pin density. crowding is channel 8 -> x has 9 channels (crowding = nets whose bbox covers the tile).
y (3 ch, bool): net's copper passes F, B; via. Pads, silk, text, graphics are never labels.
"""
import json
import math
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/e076"
FIX = ROOT / "runs/fixtures"
META = Path.home() / "pcb-data/pcbench"
N = 64
MARGIN = 6
KMAX = 4
NCH = 9
MM = 1e6


def owner(bid):
    try:
        s = json.load(open(META / bid / "metadata.normalized.json")).get("source") or ""
    except Exception:
        s = ""
    m = re.search(r"github\.com/([^/]+)/", s)
    return m.group(1).lower() if m else "unknown:" + bid


def eval_ids():
    ids = set()
    for f in ("dev-v2", "place-v2"):
        for i in json.load(open(ROOT / f"data/manifests/{f}.json"))["ids"]:
            ids.add(i.replace("pcbench__", "", 1))
    return ids


def splits():
    boards = sorted(p.name for p in FIX.iterdir() if (p / "raw.kicad_pcb").exists())
    ev = eval_ids()
    own = {b: owner(b) for b in boards}
    bad = {own[b] for b in ev if b in own}
    res = {"eval_authors": sorted(bad), "excluded_eval": [], "excluded_same_author": [], "train": [], "val": [], "test": []}
    rest = {}
    for b in boards:
        if b in ev:
            res["excluded_eval"].append(b)
        elif own[b] in bad:
            res["excluded_same_author"].append(b)
        else:
            rest.setdefault(own[b], []).append(b)
    rng = np.random.RandomState(76)
    authors = sorted(rest)
    rng.shuffle(authors)
    # greedy by board count: 80/10/10 of boards, whole authors per split
    tot = sum(len(rest[a]) for a in authors)
    nv = nt = 0
    for a in authors:
        k = len(rest[a])
        if nv < 0.1 * tot:
            s, nv = "val", nv + k
        elif nt < 0.1 * tot:
            s, nt = "test", nt + k
        else:
            s = "train"
        res[s] += rest[a]
    for s in ("train", "val", "test"):
        assert not ({own[b] for b in res[s]} & set(bad)), "eval author leaked"
        assert not (set(res[s]) & ev)
    assert not ({own[b] for b in res["train"]} & {own[b] for b in res["val"] + res["test"]})
    res["author_of"] = {b: own[b] for b in boards}
    return res


def board_samples(bid):
    import pcbnew
    b = pcbnew.LoadBoard(str(FIX / bid / "raw.kicad_pcb"))
    ds = b.GetDesignSettings()
    nc = ds.m_NetSettings.GetDefaultNetclass()
    w = max(nc.GetTrackWidth(), ds.m_TrackMinWidth) / MM
    clr = max(nc.GetClearance(), ds.m_MinClearance) / MM
    pitch = min(max(w + clr, 0.2), 1.0)
    T = 4 * pitch
    ec = b.GetBoardEdgesBoundingBox()
    x0, y0, x1, y1 = ec.GetLeft() / MM, ec.GetTop() / MM, ec.GetRight() / MM, ec.GetBottom() / MM
    if x1 - x0 < 1 or y1 - y0 < 1:
        return None, dict(reason="no outline")
    W, H = int(math.ceil((x1 - x0) / T)), int(math.ceil((y1 - y0) / T))
    if W * H > 4_000_000:
        return None, dict(reason="grid too big %dx%d" % (W, H))

    def cov(rect, arr):  # add fractional tile coverage of rect (mm) to arr[H,W]
        a, b2, c, d = rect
        i0, i1 = max(0, int((a - x0) / T)), min(W - 1, int((c - x0) / T))
        j0, j1 = max(0, int((b2 - y0) / T)), min(H - 1, int((d - y0) / T))
        for j in range(j0, j1 + 1):
            oy = min(d, y0 + (j + 1) * T) - max(b2, y0 + j * T)
            for i in range(i0, i1 + 1):
                ox = min(c, x0 + (i + 1) * T) - max(a, x0 + i * T)
                if ox > 0 and oy > 0:
                    arr[j, i] += ox * oy / (T * T)

    allp = np.zeros((2, H, W), np.float32)
    tht = np.zeros((H, W), np.float32)
    dens = np.zeros((H, W), np.float32)
    byN = {}
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            bb = pd.GetBoundingBox()
            r = [bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM]
            th = pd.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
            f, k = pd.IsOnLayer(pcbnew.F_Cu), pd.IsOnLayer(pcbnew.B_Cu)
            lay = [0, 1] if (th or (f and k)) else ([0] if f else ([1] if k else []))
            if not lay:
                continue
            nm = pd.GetNetname() if pd.GetNetCode() > 0 else None
            if nm is not None:
                if nm not in byN:
                    byN[nm] = dict(cov=np.zeros((2, H, W), np.float32), rects=[], xy=[])
                for l in lay:
                    cov(r, byN[nm]["cov"][l])
                byN[nm]["rects"].append(r)
            for l in lay:
                cov(r, allp[l])
            if th:
                cov(r, tht)
            p = pd.GetPosition()
            i, j = int((p.x / MM - x0) / T), int((p.y / MM - y0) / T)
            if 0 <= i < W and 0 <= j < H:
                dens[j, i] += 1
    blocked = np.zeros((H, W), np.float32)
    zone_nets = set()
    for z in b.Zones():
        if z.GetIsRuleArea():
            if z.GetDoNotAllowTracks():
                bb = z.GetBoundingBox()
                cov([bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM], blocked)
        elif z.GetNetname():
            zone_nets.add(z.GetNetname())
    blocked = np.minimum(blocked, 1.0)
    jj, ii = np.mgrid[0:H, 0:W]
    edge = np.minimum(np.minimum(ii, W - 1 - ii), np.minimum(jj, H - 1 - jj)).astype(np.float32)
    edge = np.minimum(edge / 8.0, 1.0)
    dens = np.minimum(dens / 8.0, 1.0)
    crowd = np.zeros((H, W), np.float32)
    for nm, d in byN.items():
        if len(d["rects"]) < 2:
            continue
        a = min(r[0] for r in d["rects"]); b2 = min(r[1] for r in d["rects"])
        c = max(r[2] for r in d["rects"]); e = max(r[3] for r in d["rects"])
        i0, i1 = max(0, int((a - x0) / T)), min(W - 1, int((c - x0) / T))
        j0, j1 = max(0, int((b2 - y0) / T)), min(H - 1, int((e - y0) / T))
        crowd[j0:j1 + 1, i0:i1 + 1] += 1
    crowd = np.minimum(crowd / 10.0, 1.0)
    # copper per net
    lab = {}

    def tl(x, y):
        return int((x - x0) / T), int((y - y0) / T)

    def L(nm):
        if nm not in lab:
            lab[nm] = np.zeros((3, H, W), bool)
        return lab[nm]

    ntr = 0
    for t in b.GetTracks():
        nm = t.GetNetname()
        if not nm:
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            i, j = tl(p.x / MM, p.y / MM)
            if 0 <= i < W and 0 <= j < H:
                L(nm)[2, j, i] = True
            ntr += 1
            continue
        l = 0 if t.GetLayer() == pcbnew.F_Cu else (1 if t.GetLayer() == pcbnew.B_Cu else None)
        if l is None:  # inner layer copper: fold onto the nearer outer layer by index parity
            l = 0 if t.GetLayer() % 2 == 0 else 1
        s, e = t.GetStart(), t.GetEnd()
        sx, sy, ex, ey = s.x / MM, s.y / MM, e.x / MM, e.y / MM
        n = int(math.hypot(ex - sx, ey - sy) / (T / 4)) + 2
        for u in np.linspace(0, 1, n):
            i, j = tl(sx + (ex - sx) * u, sy + (ey - sy) * u)
            if 0 <= i < W and 0 <= j < H:
                L(nm)[l, j, i] = True
        ntr += 1
    samples, skip = [], dict(poured=0, too_big=0, no_copper=0, one_pad=0)
    for nm, d in byN.items():
        if len(d["rects"]) < 2:
            skip["one_pad"] += 1
            continue
        if nm in zone_nets:
            skip["poured"] += 1
            continue
        if nm not in lab or not lab[nm][:2].any():
            skip["no_copper"] += 1
            continue
        R = d["rects"]
        a = min(r[0] for r in R); b2 = min(r[1] for r in R); c = max(r[2] for r in R); e = max(r[3] for r in R)
        i0, i1 = tl(a, b2)[0], tl(c, e)[0]
        j0, j1 = tl(a, b2)[1], tl(c, e)[1]
        span = max(i1 - i0, j1 - j0) + 1 + 2 * MARGIN
        k = int(math.ceil(span / N))
        if k > KMAX:
            skip["too_big"] += 1
            continue
        S = N * k
        ci, cj = (i0 + i1) // 2, (j0 + j1) // 2
        ox, oy = ci - S // 2, cj - S // 2
        own = d["cov"]
        full = np.zeros((NCH, S, S), np.float32)
        ys = np.zeros((3, S, S), bool)
        sx0, sx1 = max(0, ox), min(W, ox + S)
        sy0, sy1 = max(0, oy), min(H, oy + S)
        dx0, dy0 = sx0 - ox, sy0 - oy
        sw, sh = sx1 - sx0, sy1 - sy0
        if sw <= 0 or sh <= 0:
            skip["too_big"] += 1
            continue
        oth = np.clip(allp - own, 0, 1)
        chans = [np.clip(own[0], 0, 1), np.clip(own[1], 0, 1), oth[0], oth[1], np.minimum(tht, 1), blocked, edge, dens, crowd]
        for c_, arr in enumerate(chans):
            full[c_, dy0:dy0 + sh, dx0:dx0 + sw] = arr[sy0:sy1, sx0:sx1]
        # outside the board = blocked
        out = np.ones((S, S), np.float32)
        out[dy0:dy0 + sh, dx0:dx0 + sw] = 0
        full[5] = np.maximum(full[5], out)
        ys[:, dy0:dy0 + sh, dx0:dx0 + sw] = lab[nm][:, sy0:sy1, sx0:sx1]
        tot_label = int(lab[nm][:2].any(0).sum())
        if k > 1:
            full = full.reshape(NCH, N, k, N, k).mean((2, 4))
            ys = ys.reshape(3, N, k, N, k).any((2, 4))
        samples.append(dict(net=nm, x=(full * 255 + 0.5).astype(np.uint8), y=ys, k=k, tiles=int(ys[:2].any(0).sum()),
                            tot_label=tot_label, pads=len(R)))
    return samples, dict(skip=skip, W=W, H=H, pitch=round(pitch, 3), tracks=ntr, nets=len(byN))


def work(bid):
    d = OUT / "done"
    d.mkdir(parents=True, exist_ok=True)
    try:
        s, info = board_samples(bid)
    except Exception as ex:  # noqa
        info = dict(reason="error: %s" % str(ex)[:120])
        s = None
    if not s:
        info = dict(info, samples=0, board=bid)
        json.dump(info, open(d / (bid + ".json"), "w"))
        return bid, 0
    (OUT / "corpus").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "corpus" / (bid + ".npz"), x=np.stack([q["x"] for q in s]), y=np.stack([q["y"] for q in s]),
                        k=np.array([q["k"] for q in s], np.int8), tiles=np.array([q["tiles"] for q in s]),
                        tot=np.array([q["tot_label"] for q in s]), nets=np.array([q["net"] for q in s]))
    info.update(samples=len(s), board=bid, mean_tiles=float(np.mean([q["tiles"] for q in s])),
                downscaled=int(sum(q["k"] > 1 for q in s)))
    json.dump(info, open(d / (bid + ".json"), "w"))
    return bid, len(s)


def build(shard):
    sp = splits()
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(sp, open(OUT / "splits.json", "w"))
    todo = sp["train"] + sp["val"] + sp["test"]
    k, n = shard
    todo = [b for i, b in enumerate(todo) if i % n == k and not (OUT / "done" / (b + ".json")).exists()]
    with Pool(16) as p:
        r = p.map(work, todo, chunksize=2)
    print(json.dumps(dict(boards=len(r), samples=sum(x[1] for x in r))))


def card():
    sp = splits()
    own = sp["author_of"]
    c = dict(grid="tile = 4*pitch, pitch = clamp(track w + clearance, 0.2, 1.0) mm; crop 64x64, margin 6, downscale k<=4",
             loader="pcbnew 9.0.8 loads the KiCad 5 files directly; no kicad-cli upgrade needed", eval_authors=len(sp["eval_authors"]),
             excluded_eval_boards=len(sp["excluded_eval"]), excluded_same_author_boards=len(sp["excluded_same_author"]), splits={})
    conv_fail, skips = {}, dict(poured=0, too_big=0, no_copper=0, one_pad=0)
    for s in ("train", "val", "test"):
        ok, ns, tiles, fails, ds = 0, 0, 0.0, 0, 0
        for b in sp[s]:
            f = OUT / "done" / (b + ".json")
            if not f.exists():
                fails += 1
                conv_fail[b] = "not run"
                continue
            d = json.load(open(f))
            if d.get("reason") or not d.get("samples"):
                d.setdefault("reason", "no usable nets: %s" % d.get("skip"))
                fails += 1
                conv_fail[b] = d["reason"]
                continue
            ok += 1
            ns += d["samples"]
            tiles += d["samples"] * d["mean_tiles"]
            ds += d["downscaled"]
            for kk, v in d["skip"].items():
                skips[kk] += v
        c["splits"][s] = dict(boards=len(sp[s]), authors=len({own[b] for b in sp[s]}), boards_with_samples=ok,
                              boards_failed=fails, samples=ns, mean_label_tiles=round(tiles / max(ns, 1), 1), downscaled=ds)
    c["skipped_nets"] = skips
    c["failed_boards"] = conv_fail
    c["assert_no_eval_author_in_splits"] = True
    json.dump(c, open(OUT / "data_card.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in c.items() if k != "failed_boards"})[:900])
    print("failed", len(conv_fail))


def check():
    sp = splits()
    for b in sp["train"][:200]:
        f = OUT / "corpus" / (b + ".npz")
        if not f.exists():
            continue
        z = np.load(f)
        if len(z["k"]) < 8:
            continue
        sel = z["k"] == 1
        print(b, "nets", len(z["k"]), "label tiles in crop / all tiles of net copper: %.3f" %
              (z["tiles"][sel].sum() / max(z["tot"][sel].sum(), 1)), "label share of crop %.4f" % z["y"][:, :2].mean())
        check.n = getattr(check, "n", 0) + 1
        if check.n >= 3:
            break


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        sh = (0, 1)
        if "--shard" in sys.argv:
            a, c = sys.argv[sys.argv.index("--shard") + 1].split("/")
            sh = (int(a), int(c))
        build(sh)
    elif cmd == "card":
        card()
    else:
        check()
