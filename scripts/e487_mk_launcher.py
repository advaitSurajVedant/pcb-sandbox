from pathlib import Path
R = Path("/home/advait/pcb-sandbox")
s = (R / "router/e485_launch.py").read_text()
reps = [
    ('OUT = ROOT / "runs/builder/e485"', 'OUT = ROOT / "runs/builder/e487"'),
    ('arg("--arms", "A,B,C")', 'arg("--arms", "A,A2,C")'),
    ('"""E485 s3:', '"""E487 (copy of e485_launch.py): arms A, A2 (second plain copy = noise band) and C (designer bus, E487_LOCK_BUS=1: '
     'the bus wins legalize clashes and is exempt from dangling clean-up). Launch (bare): tools/gpu-run e487 uv run python '
     'router/e487_launch.py\nOriginal doc: E485 s3:'),
    ('if arm != "A":\n        pf = make_plan(arm)\n        env.update(',
     'if arm not in ("A", "A2"):\n        pf = make_plan(arm)\n        env.update(E487_LOCK_BUS="1", '),
    ('if a_ == "A":', 'if a_ in ("A", "A2"):'),
    ('            if arm != "A":\n                cr', '            if arm not in ("A", "A2"):\n                cr'),
    ('"PCB_E464"):', '"PCB_E464", "E487_LOCK_BUS"):'),
    ('"e485_" + arm', '"e487_" + arm'),
    ('"e485s3_"', '"e487s3_"'),
]
for a, b in reps:
    assert a in s, a
    s = s.replace(a, b)
(R / "router/e487_launch.py").write_text(s)
