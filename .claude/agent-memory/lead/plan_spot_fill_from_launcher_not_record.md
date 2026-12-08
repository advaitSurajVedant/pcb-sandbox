---
name: plan-spot-fill-from-launcher-not-record
description: E597 big-part spots were filled by the launcher placer, not the record layout; Flash OWN 13 v RECORD 4 so spots (best 4) could not beat record
metadata:
  type: project
---
E597 (12-08): spot arms moved big parts but re-filled small parts with the launcher's placer (Flash OWN 13/13/13 v RECORD 4/4/4). USB-C spots cut 6->2 (OWN = RECORD = 6) yet 0 clean; Flash best spot 4 = record.
**Why:** a spot arm is judged against the record, so its fill must start from the record layout or the gain is hidden by a worse fill.
**How to apply:** before a spot/placement job, require arms built by editing the record's placed.kicad_pcb (move big parts only), and read OWN v RECORD first; near-clean spots (2 opens) -> autopsy last opens (E598) before another job. See [[plan-launcher-free-not-record-layout]].
