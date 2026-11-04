"""usage: e336_chunk.py <lo> <hi>: run the E336 search on train30 boards [lo:hi]"""
import json, subprocess, sys
b = [r[0] for r in json.load(open("runs/builder/e335/train30.json"))][int(sys.argv[1]):int(sys.argv[2])]
subprocess.run(["uv", "run", "python", "-m", "router.e336_lay_search", "--boards", ",".join(b), "--procs", "16", "--cap", "300"], check=False)
