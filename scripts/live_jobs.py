from pathlib import Path
d = [p.name for p in Path("runs/jobs").iterdir() if p.is_dir() and not (p / "exit_code").exists()]
print(len(list(Path("runs/jobs").iterdir())), "folders; live:", d)
