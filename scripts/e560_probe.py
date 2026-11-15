import json
R = "runs/eval/fr-keepout@v71-e14-q1/dev-v2-rs2/pcbench__kitspace_BalthazarKeyboard3-keycaps/s0/candidate.log"
t = open(R).read().strip().splitlines()[-1]
d = json.loads(t)
print({k: v for k, v in d.items() if k in ("flags", "argv", "cmd", "env")})
print(list(d))
