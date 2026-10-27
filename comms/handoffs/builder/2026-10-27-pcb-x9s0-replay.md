# pcb-x9s0 closed (E156 step 2): STOP
Informational. Replay of legalize on 01-import snapshots (ExG/P8000: runs/e143/e161; Aleste: runs/referee/tp8m), off vs PCB_LEGALIZE_SEGMENTS=1 (scripts/e156_replay.py, e156_all.sh -> runs/builder/e156r).
- ExG: before 100 DRC/18 shorts; off: deleted 81, 11 DRC, 25 open (12 live+13 dead); seg: deleted 77, 12 DRC, 25 open.
- P8000: identical both arms: deleted 137, 40 DRC, 29 open.
- Aleste: identical: deleted 32, 24 DRC, 0 shorts, 747 live open (was 741).
- Pre-rule not met -> E156 stopped; pcb-g6q4 closed. Lesson: the clearance-pair rule rarely matters; leftover DRC after 3 passes, not over-deletion, is the loss.
