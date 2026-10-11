"""pcb-r6xi: list the boards behind counts b1, b2, b4 (from partb-*.tsv)."""
from pathlib import Path

B = Path(__file__).resolve().parents[1] / "runs/builder/route-repeat"
for suite in ("dev-v2", "place-v1"):
    for ln in (B / f"partb-{suite}.tsv").read_text().splitlines()[1:]:
        c = ln.split("\t")
        if len(c) < 11:
            continue
        tag = []
        if c[1] == "True" and len(set(c[3].split("/"))) > 1:
            tag.append("b1")
        if c[1] == "False":
            tag.append("b2" + ("T" if "timeout" in c[4] else ""))
        if c[9] == "True":
            tag.append("b4")
        if tag:
            print(suite[:3], c[0].replace("pcbench__", "")[:34], "|", ",".join(tag), c[3], c[4].replace("own-stop", "own"), c[5], c[7].split("/")[0])
