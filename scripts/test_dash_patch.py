"""Tests T1-T5 for the dashboard patch (pcb-5mdl). Work folder runs/builder/pcb-5mdl. Prints one line per test."""
import hashlib, importlib.util, os, re, subprocess, sys, tempfile
from pathlib import Path

W = Path("runs/builder/pcb-5mdl").resolve()
REPO = Path(".").resolve()


def extract(src, outdir, name):
    lines = Path(src).read_text().split("\n")
    out = {}
    for f in ("dash.py", "dash.html"):
        b = lines.index(f"#==> BEGIN {f}")
        e = lines.index(f"#==> END {f}")
        out[f] = "\n".join(lines[b + 1:e]) + "\n"
    outdir.mkdir(parents=True, exist_ok=True)
    for f, t in out.items():
        (outdir / f).write_text(t)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()[-200:]


print("T1 bash -n", run(["bash", "-n", str(W / "b/tools/pcb")]))
extract(W / "b/tools/pcb", W / "x", "x")
extract(W / "a/tools/pcb", W / "x0", "x0")
print("T2 py_compile", run([sys.executable, "-m", "py_compile", str(W / "x/dash.py")]))


def load(path, repo, state):
    os.environ["PCB_REPO"] = str(repo)
    os.environ["PCB_STATE"] = str(state)
    spec = importlib.util.spec_from_file_location("d" + hashlib.md5(str(path).encode()).hexdigest()[:6], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


tmp = Path(tempfile.mkdtemp(dir=os.environ.get("TMPDIR")))
(tmp / "state").mkdir()
m = load(W / "x/dash.py", REPO, tmp / "state")
got = hashlib.sha256(m.board_levels_page()).hexdigest()
want = hashlib.sha256((REPO / "runs/board-levels/index.html").read_bytes()).hexdigest()
print("T3a page sha equal", got == want, got[:12])
(tmp / "empty").mkdir()
m2 = load(W / "x/dash.py", tmp / "empty", tmp / "state")
msg = m2.board_levels_page().decode()
print("T3b missing-file message", "board_levels.py" in msg and "board_features.py" in msg)
m = load(W / "x/dash.py", REPO, tmp / "state")
m0 = load(W / "x0/dash.py", REPO, tmp / "state")
kx, k0 = sorted(m.progress().keys()), sorted(m0.progress().keys())
print("T3c progress keys same", kx == k0, len(kx))


def script_blocks(html):
    return re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)


for tag, d in (("x0", W / "x0"), ("x", W / "x")):
    bl = script_blocks((d / "dash.html").read_text())
    big = max(bl, key=len)
    f = d / "script.js"
    f.write_text(big)
    print("T4", tag, "blocks", len(bl), run(["node", "--check", str(f)]))
h = (W / "x/dash.html").read_text()
print("T5 vchart uses", h.count("vchart"), "vlegend", h.count("vlegend"), "frame", h.count('id="blframe"'), "/board-levels", h.count("/board-levels"))
