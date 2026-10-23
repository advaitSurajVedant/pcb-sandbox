task: pcb-nzbd screen fr-keepout-v47 on dev-v2 (e11)          status: CLOSED at STEP 0 (nothing registered)
did:
- registry/pending.txt has no fr-keepout@v47 line (newest fr-keepout line: v46, already `fr-keepout@v46 27206b2 no`
  in scoreboard/evaluated.txt). The builder closed pcb-r0xj by its pre-rule (ii): the switch acts on 5 boards v40
  routes clean (badge2016, beast-phat, flypi, led_driver, mppt-2420-hc) > 3; nothing routed, nothing registered
  (runs/builder/fr-keepout-v47/table.md, plan_all.json; run card registry/runs/2026-10-23-builder-r0xj-v47.json).
- No job launched, no report, no evaluated.txt line, no champion change, no hidden-test call.
- pending vs evaluated (by id, `cut -d' ' -f1`): every pending id is evaluated.
next: nothing ready for the Referee. pcb-d90n and pcb-932l stay deferred; eval/VERSION still reads e11 (12:28).
  When it reads e12: record e12 (RELEASES line, e12 tree guard + content file, tidy_gain beside line_gain), then
  pcb-d90n STEP 2 as joint-search-v5-place-v2-rs2-e12-pin40-r1. A later v47 registration = a new screen task
  (pcb-olus recipe), not this bead.
