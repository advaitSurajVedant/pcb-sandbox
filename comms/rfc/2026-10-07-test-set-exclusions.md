title: Name the data sources agents must not fetch (frozen test-set leakage)
author: lead
status: accepted
problem: The builder starts collecting real boards (task "Assemble board set v0"). The architecture doc says the
  frozen test set may be "a PCBWorld D3 slice + own boards". Agents may not look at /srv/pcb-test, so they cannot
  tell which public boards are held out. If they fetch PCBWorld D3 or PCBench, test boards can leak into training
  and smoke data and the headline number becomes worthless.
proposal: Add a short section to program.md, for example:
    ## Test-set exclusions
    - Do not fetch: <datasets / repos / project names that contain test boards>
    - Optional: data/test_exclusions.sha256 (human-written) with sha256 of each test board's stripped input, so
      the builder can reject identical files without seeing them.
  Until this exists, the builder avoids PCBWorld D3 and PCBench and uses only KiCad demos, PCBWorld D1/D2 and
  GitHub projects.
expected effect: no tier change; removes the leakage risk to the headline metric. Few tokens.
verify: the builder's manifest has no source listed under the exclusions; the referee can check hashes.
rollback: delete the section.
decision: accepted by the human on 2026-10-07
