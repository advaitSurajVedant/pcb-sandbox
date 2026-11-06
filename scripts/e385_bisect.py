"""E385 s5: which nets does Freerouting call unrouted? Chunk the nets of the quote-fixed DSN, run FR for the start count only.
usage: e385_bisect.py <short> <chunk>   -> runs/builder/e385/s5_<short>_chunks.json"""
import re, subprocess, sys, json, collections
from pathlib import Path
sys.path.insert(0, "scripts")
import section_route3 as M
import e139_relay as R
from eval.baselines import freerouting as base

short, K = sys.argv[1], int(sys.argv[2])
w = Path("/home/advait/pcb-sandbox/runs/builder/e385/s5work") / short / "quote"
text = (w / "r.dsn").read_text()
net = re.findall(r'\(net ("[^"]*"|\S+)\s*(?:\(type [^)]*\))?\s*\(pins ([^)]*)\)', text[text.index("(network"):])
multi = [n.strip('"') for n, p in net if len(p.split()) > 1]
routed = M.SUITE / M.BOARDS[short] / "s0" / "routed.kicad_pcb"
kop = collections.Counter(n for n, *_ in M.F.opens(M.F.drc(routed)))
kop = {re.sub(r'"([^"\n()]*/)"(\w+)""', r'"\1_\2_"', k): v for k, v in kop.items()}
good = [n for n in multi if n not in kop]
print("multipin", len(multi), "kicad-open nets", len(kop), "good", len(good))


def start_count(nets):
    t = M.single_pin(text, set(nets))
    d = w / "chunk.dsn"
    d.write_text(t)
    lg = w / "chunk.log"
    with open(lg, "w") as lf:
        try:
            subprocess.run([str(base.FREEROUTING), "-de", str(d), "-do", str(w / "chunk.ses"), "-mt", "1",
                            "--router.job_timeout=00:00:03", "--router.fanout.enabled=false"],
                           stdout=lf, stderr=subprocess.STDOUT, timeout=60, cwd=w)
        except subprocess.TimeoutExpired:
            pass
    m = re.search(r"for (\d+) unrouted", lg.read_text())
    return int(m.group(1)) if m else None


res = []
for i in range(0, len(good), K):
    c = good[i:i + K]
    res.append({"nets": c, "fr": start_count(c)})
    print(i, res[-1]["fr"], flush=True)
json.dump({"kicad_open": kop, "chunks": res}, open(f"/home/advait/pcb-sandbox/runs/builder/e385/s5_{short}_chunks.json", "w"))
print("total", sum(r["fr"] or 0 for r in res))
