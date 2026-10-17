import json,sys
sys.path.insert(0,'.')
T=["kitspace_Driverino-Shield","kitspace_USB-C-Screen-Adapter-LDR6023SS","VariableGainAmplifier_AnalogFrontEnd"]
C=["ThinkerShield_ThinkerShield","bee-light-measurement-matrix_bee-light-measurement-matrix","fan_controller_fan_controller","ESP07-Breakout_ESP07-Breakout","Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M"]
p="runs/eval/joint-search-v4-place-v2-rs-e9-pin34-r1/place-v2-rs/rows.jsonl"
out=["# off_ref: stored js-v4 pin34 r1 (Referee run), informational","board | clean | open | T0 | route_s"]
for l in open(p):
    r=json.loads(l)
    if r["board"] in T+C:
        t=r.get("tiers") or {};d=t.get("detail") or {};rj=d.get("required_joins") or {}
        o=rj["suite_nets"]-rj.get("made",0) if rj.get("suite_nets") is not None else None
        out.append(f'{r["board"]} | {bool(t.get("clean_pass"))} | {o} | {t.get("T0_integrity_ok")} | {t.get("T5_runtime_s")}')
open("runs/builder/joint-search-v6/off_ref.md","w").write("\n".join(out)+"\n")
print("\n".join(out))
