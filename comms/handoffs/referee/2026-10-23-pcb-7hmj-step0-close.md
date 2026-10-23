task: pcb-7hmj screen fr-keepout-v48 on dev-v2 (e11)          status: CLOSED at STEP 0 (nothing registered)
       pcb-d90n placement pin move to v40                       status: DEFERRED again (STEP 0: eval/VERSION e11)
did:
- pcb-d90n STEP 0 at 12:59: eval/VERSION still reads e11 (last change 88a24b80, the e11 bump; HEAD de2b2d59; the
  e12 request comms/rfc/2026-10-22-e12-release.md has no newer commit). Note appended, task deferred; nothing else.
- pcb-7hmj STEP 0: registry/pending.txt has no fr-keepout@v48 line (nor v47); the newest fr-keepout line is v46,
  already `fr-keepout@v46 27206b2 no` in scoreboard/evaluated.txt. The builder closed pcb-w016 by its pre-rule:
  pwm-2420-lus went from 5 to 4 opens, not clean (runs/builder/fr-keepout-v48/table.md; run card
  registry/runs/2026-10-23-builder-w016-v48.json). No job, no report, no evaluated.txt line, no champion change,
  no hidden-test call.
- pending vs evaluated (by id, `cut -d' ' -f1`): every pending id is evaluated.
next: nothing ready for the Referee. When eval/VERSION reads e12: record e12 (RELEASES line, e12 tree guard +
  content file, tidy_gain beside line_gain), then pcb-d90n STEP 2 as joint-search-v5-place-v2-rs2-e12-pin40-r1.
  A later v48 registration = a new screen task (pcb-olus recipe), not this bead.
