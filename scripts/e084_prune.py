"""Drop the learned rows made before the network was wired in (they were plain runs)."""
rows = [x for x in open("runs/builder/e084/b/rows.jsonl") if '"site": "learned"' not in x]
open("runs/builder/e084/b/rows.jsonl", "w").writelines(rows)
print(len(rows), "plain rows kept")
