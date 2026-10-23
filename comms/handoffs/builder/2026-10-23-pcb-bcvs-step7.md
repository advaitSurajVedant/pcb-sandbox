# Handoff pcb-bcvs core step 7 (builder)
Result: bundle-core-v2 NOT registered (NRC2016 still lost). Task pcb-bcvs stays in progress.
Done: frees_room now also probes connections left to Freerouting (unmade non-members + the odd-via-class nets, `exits=nd` from core.py) and drops/re-makes the lanes that wall them; the probe path itself is not kept. ThinkerShield is clean again (IORef pad TV1.5 was walled by /A0 and /A1 stubs; IORef is an odd-via-class net, so it was never probed). Tests green.
NRC2016 (informational, 600 s): 7 open (was 10); 6 with re-make off, so re-making is not the cause. Opens are long bus nets (/D3 /D4 /D6 /RX /S3 /S4, Net-(U1-Pad13), 25-60 mm). 5 conns hit core_time_limit and frees_room is skipped after the deadline (core 174 s vs ~150 s), so those long conns are never exit-checked. Step 5 (core made 18, clean) vs now (28-30).
Next: (1) run the exit check on long unmade conns first / reserve its own time slice; (2) re-run NRC and ThinkerShield; (3) if both clean, run the other 8 and register v2.
Files: runs/builder/bundle-core/step7{,b,c}/, scripts/bcvs7_{peek,opens}.py, registry/runs/2026-10-23-builder-bcvs-step7.json.
