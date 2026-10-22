"""Informational probe (pcb-7rus part 2): Freerouting alone on a stored DSN, with extra --router.* options; prints via count."""
import subprocess, sys, re, os, pathlib
board, tag = sys.argv[1], sys.argv[2]
extra = sys.argv[3:]
out = pathlib.Path(os.environ.get("TMPDIR", "/tmp")) / f"probe_{board}_{tag}.ses"
dsn = f"runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2/pcbench__{board}/s0/fr-work/board.dsn"
subprocess.run(["tools/freerouting", "-de", dsn, "-do", str(out), "-mt", "1", "--router.job_timeout=00:01:30", *extra],
               capture_output=True, timeout=200)
t = out.read_text()
print(board, tag, "vias", len(re.findall(r"\(via ", t)), "wires", len(re.findall(r"\(wire", t)))
