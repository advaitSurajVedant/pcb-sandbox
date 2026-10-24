# e12 release record (pcb-932l, 2026-10-24)
- Owner set eval/VERSION = e12 in c9ee8de8 (RFC comms/rfc/2026-10-22-e12-release.md). eval/ since staging: only VERSION changed.
- eval/RELEASES line: e12 c9ee8de8ea7e6e3b0ec7f74480f6fbb7ffc4b6dd (release = approval commit, as e11).
- Tree guard: scoreboard/tools/e12_tree_rule.py + e12_tree_content.json (sha256 ca28b413..., 1562 files); read on the main tree: ok, content e12.
- No tier changes: staged e12 rescore of stored rows, 182 pairs (v37 e10 r1 56, v40 e11 r1 56, js-v5 e10 35, js-v5 e11 35): tiers_differ 0
  (runs/referee/pcb-932l/s2/rescore_e12.json). The 4 tidy-vs-routed differences are boards where the scorer deleted copper.
- test_p1_release passes. e12 adds the tidiness numbers on every row, decides nothing.
