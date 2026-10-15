import sys, pathlib
sys.path.insert(0, ".")
from router.learn.label_boards import fixture_path
import subprocess, os
for b in sys.argv[1:]:
    raw = pathlib.Path(fixture_path(b))
    suite = pathlib.Path("runs/suites/dev-v2/pcbench__" + b + "/input.kicad_pcb")
    for name, p in (("raw", raw), ("suite", suite)):
        if not p.exists():
            print(b, name, "missing"); continue
        code = ("import pcbnew,sys;b=pcbnew.LoadBoard(sys.argv[1]);"
                "print(bool(pcbnew.ExportSpecctraDSN(b,sys.argv[2])))")
        r = subprocess.run(["/usr/bin/python3", "-c", code, str(p), os.environ.get("TMPDIR", "/tmp") + "/p.dsn"],
                           capture_output=True, text=True)
        print(b, name, r.stdout.strip()[-20:], r.stderr.strip()[-80:])
