"""make the E067 check scripts from the E066 ones"""
import pathlib
for a, b in (("e066_s3", "e067_s1"), ("e066_score", "e067_score")):
    s = pathlib.Path(f"scripts/{a}.py").read_text()
    s = s.replace("runs/builder/e066/s3_r", "runs/builder/e067/s1_r").replace("runs/builder/e066/moves", "runs/builder/e067/moves")
    s = s.replace("step=3", "step=1")
    if b == "e067_s1":
        s = s.replace("import glob\n", "import glob\nimport os\nos.environ.setdefault('BUNDLE_CHAIN', '2')\n", 1)
    pathlib.Path(f"scripts/{b}.py").write_text(s)
pathlib.Path("runs/builder/e067").mkdir(parents=True, exist_ok=True)
