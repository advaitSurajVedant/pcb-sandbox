import json, sys, shutil, subprocess, tempfile, pathlib
from collections import Counter
R = pathlib.Path("/home/advait/pcb-sandbox")
FL = ["--format", "json", "--severity-all", "--severity-exclusions", "--all-track-errors", "--units", "mm"]


def run(board, inp, tag):
    out = R / "runs/e607" / f"{tag}.json"
    if out.exists():
        return json.load(open(out))
    td = pathlib.Path(tempfile.mkdtemp(dir=R / "runs/e607"))
    b = td / "b.kicad_pcb"
    shutil.copy(board, b)
    for ext in (".kicad_pro", ".kicad_dru"):
        p = pathlib.Path(inp).with_suffix(ext)
        if p.is_file():
            shutil.copy(p, b.with_suffix(ext))
    subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", *FL, "-o", str(out), str(b)],
                   capture_output=True, timeout=900)
    shutil.rmtree(td, ignore_errors=True)
    return json.load(open(out))


if __name__ == "__main__":
    board, inp, tag = sys.argv[1:4]
    r = run(board, inp, tag)
    v = [x for x in r.get("violations", []) if x.get("severity") == "error"]
    print(tag, len(v), dict(Counter(x["type"] for x in v)))
