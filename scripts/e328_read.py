"""E328 read: per board pair, full-run opens (v40 e14 c1,c2; v57 e14 c1) vs 10%/25% runs (A=v40, B=v57+E190; Aleste T vs C).
Writes runs/builder/e328/s2.md and s2.json. Usage: python3 scripts/e328_read.py"""
import importlib.util, json, statistics as st
from pathlib import Path

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py")
au = importlib.util.module_from_spec(spec)
spec.loader.exec_module(au)
BD = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board",
      "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "karabas": "pcbench__karabas-nano_karabas-nano-revB",
      "ExG": "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield", "Aleste": "pcbench__Aleste-520EX_aleste"}
E = R / "runs/eval"
O = R / "runs/builder/e328"
cache = O / "full_cache.json"
C = json.loads(cache.read_text()) if cache.exists() else {}


def full(run, b):
    k = run + "/" + b
    if k not in C:
        d = E / run / "dev-v2-rs2" / BD[b] / "s0"
        if not (d / "routed.kicad_pcb").exists():
            return None
        a = au.autopsy(str(d / "routed.kicad_pcb"), str(d / "input.kicad_pcb"))
        C[k] = a["opens"]
    return C[k]


def cut(v, f, b):
    out = []
    for r in (1, 2):
        p = O / v / f / str(r) / b / "autopsy.json"
        try:
            a, _ = json.JSONDecoder().raw_decode(p.read_text())
            c = a["classes"]
            out.append(dict(opens=a["opens"], free=c["free"], via=c["via"], wires=c["wires"], walled=c["walled"],
                            score=a["live"]["score"]))
        except Exception:
            continue
    return out


pairs = [("PSLab", "A", "B"), ("120ch", "A", "B"), ("P8000", "A", "B"), ("karabas", "A", "B"), ("ExG", "A", "B"),
         ("Aleste", "T", "C")]
RUNS = {"A": ["fr-keepout@v40-e14-c1", "fr-keepout@v40-e14-c2"], "B": ["fr-keepout@v57-e14-c1"]}
res = {}
L = ["| board | full A (v40) | full B (v57+E190) | 10% A | 10% B | 25% A | 25% B | full better | 25% better | spread 25% A/B | gap 25% |",
     "|" + "---|" * 11]
agree = n = 0


def m(l, k="opens"):
    return st.mean(i[k] for i in l) if l else None


def fmt(l):
    if not l:
        return "pending"
    return "/".join(str(i["opens"]) for i in l) + " (free %d, via %d, wires %d, walled %d; score %.3f)" % (
        sum(i["free"] for i in l), sum(i["via"] for i in l), sum(i["wires"] for i in l), sum(i["walled"] for i in l),
        m(l, "score"))


def sp(l):
    return "-" if len(l) < 2 else abs(l[0]["opens"] - l[1]["opens"])


for b, x, y in pairs:
    if b == "Aleste":
        fa, fb = [125], [46]
    else:
        fa = [o for o in (full(r, b) for r in RUNS["A"]) if o is not None]
        fb = [o for o in (full(r, b) for r in RUNS["B"]) if o is not None]
    r10 = (cut(x, "0.1", b), cut(y, "0.1", b))
    a25, b25 = cut(x, "0.25", b), cut(y, "0.25", b)
    fm = (st.mean(fa) if fa else None, st.mean(fb) if fb else None)
    fr = "n/a" if None in fm else (x if fm[0] < fm[1] else y if fm[1] < fm[0] else "tie")
    cr = "pending" if not a25 or not b25 else (x if m(a25) < m(b25) else y if m(b25) < m(a25) else "tie")
    if fr not in ("n/a", "tie") and cr != "pending":
        n += 1
        agree += fr == cr
    gap = "-" if not a25 or not b25 else round(abs(m(a25) - m(b25)), 1)
    L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s/%s | %s |" % (
        b, fa, fb, fmt(r10[0]), fmt(r10[1]), fmt(a25), fmt(b25), fr, cr, sp(a25), sp(b25), gap))
    res[b] = dict(full=[fa, fb], full_better=fr, cut25_better=cr, gap=gap)
cache.write_text(json.dumps(C))
L.append("\nranking agreement at 25%%: %d of %d decided pairs" % (agree, n))
(O / "s2.md").write_text("\n".join(L) + "\n")
(O / "s2.json").write_text(json.dumps(res))
print("\n".join(L))
