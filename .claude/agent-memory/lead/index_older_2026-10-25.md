---
name: index-older-2026-10-25
description: Lead memory index lines moved out of MEMORY.md on 2026-10-25 (PLAN entries from E076 learn-data back to pcb 8.0)
metadata:
  type: reference
---
- [PLAN: learn bet → count designer copper on disk first (runs/fixtures raw: 947 boards, 878 with 50+); E062/63 used 10-19; split by author](plan_learn_bet_count_data_on_disk_first.md) — D006/E076 10-24
- [PLAN: owner yes on a re-measure job + main bet needs the Referee slot soon → record part now, job blocked-by main-bet launch; git log shows applied yeses](plan_owner_yes_remeasure_chain_after_main_bet_job.md) — e12/d90n 10-24
- [PLAN: hand-off dry shows wires_laid ~0 → job tests fallback only; spec copper fix now (job read = PART 1), relaunch gated; Bash refuses $(...)](plan_dry_lays_nothing_queue_copper_fix_before_job_read.md) — E074 10-24
- [PLAN: learn slot trigger fires + planner's rough estimate is weak → learn it from copper, split by board; labels censored → used edges only, cap=max(prior,learned)](plan_learn_bet_on_weak_model_quantity_copper_labels.md) — E075 10-24
- [PLAN: ceiling job on designer placements → 9 of 16 fail our P0 (overlaps), never routed; pre-rule the bar on P0-legal only](plan_ceiling_job_designer_placements_fail_p0.md) — E071 10-24
- [PLAN: builder skips "same session, then task B" → reopen+block task A so B is the only ready one; launch gates = checks, not marker files](plan_builder_one_task_per_step_block_the_other.md) — E072/E071 10-24
- [PLAN: router/ job script needs a fix → builder fix + dry through imports AND harness sha/view checks; Referee reruns dry, launches same cycle](plan_router_script_launch_by_referee_same_cycle.md) — E071 x4 10-24
- [PLAN: "rerun via gpu-run" note → check router/|eval/ path + role slot; else foreground --shard k/N, timeout 560 each](plan_rerun_spec_check_gpu_run_rules_else_foreground_shards.md) — E072 10-24
- [PLAN: lever on long no-gain streak + designer files exist → step 1 = ceiling job (our router on designers' placements), pre-ruled stop](plan_lever_ceiling_before_next_idea.md) — E071 10-24
- [PLAN: exp similar → 2 short mechanism-word queries + rg router/ before why-new (long prose missed E039 part-turns)](plan_exp_similar_query_phrasing_mechanism_words.md) — E070 10-24
- [PLAN: "read how designers do X" spec → check designer copper exists first (pcbench = unrouted + stats only)](plan_designer_copper_check_exists_before_spec.md) — E068 10-24
- [PLAN: exp similar can't see pre-8.0 work → rg board in STATUS Risks / bd search; spec "already tried" with bead ids](plan_exp_similar_misses_pre8_work_check_risks.md) — E068 pwm pours 10-24
- [PLAN: lab steps can count 2 per builder step (start+end notes) → next spec = last, register-or-stop](plan_lab_step_count_can_jump_two_per_builder_step.md) — E067 10-24
- [PLAN: exp mid-scoring + next idea is its v2 → new exp (v1 verdict closes old), v2 Referee task blocked-by builder, note v1 task](plan_refinement_while_scoring_new_experiment.md) — E066→E067 10-24
- [PLAN: add-on gate met in 2 of 3 stored runs → opt-in switch on champion's reg-commit cmd, own candidate file, 3-run job r1 stop; next step = failing-run case](plan_stored_gate_met_register_own_candidate_and_every_run_risk.md) — E066 s3 10-24
- [PLAN: finisher closes last opens on stored runs → noise file T3_by_run first (Hort 1,1,0); gate on "scores clean", PART 1 re-score](plan_opens_closed_is_not_clean_check_t3_rows.md) — E066 s2 10-24
- [PLAN: "time left" table → cap = suite manifest wall (rs2 600 s, eval/suites/rs/), not router budget_s 560; formula in the bead](plan_time_left_uses_harness_wall_not_router_budget.md) — E066 s1 10-24
- [PLAN: 4 learn tries lost (few labels; then own labels but no headroom: order 1/20) → no 5th learn exp without a choice that matters; slot empty + trigger](plan_learn_bet_fails_twice_switch_to_dense_target.md) — E060-64 10-23
- [PLAN: directive linked only to stopped exps reads "planned" → directive read --exp <OPEN ids only> re-links; no open carrier → read without --exp + fix draft in comms/plans/](plan_relink_directive_from_stopped_experiment.md) — D005, E087 10-24
- [PLAN: read step may register → pre-create Referee score task --deps blocked-by:<builder task>; 19 of 109 copper boards are designers'](plan_referee_task_blocked_by_registering_task.md) — E059/E062 10-23
- [PLAN: core hand-off loses a clean board by 1-few opens → read FR 1st-pass unrouted; spec pre-hand-off free-path yield, not post-FR retry](plan_core_handoff_loss_prehandoff_reachability_yield.md) — E059 s2 AVR-ZIF 10-23
- [REVIEW: net held-out AUC far below 0.5 → diagnose (board-level features flipping, overfit; not just labels); held-out-picked fix → no-peek re-check; miss → stop, fix directive result, more boards](review_net_auc_below_half_bug_check_first.md) — E060 10-23
- [PLAN: gpu-run = 1 job per role + clean router/ → launch first call; tiny net training foreground on CPU, not a 2nd job](plan_one_job_slot_tiny_net_foreground.md) — E060 10-23
- [PLAN: builder end-to-end test of new code = code step, gpu-run launch step (sandbox can't start FR), read step; pair the launch with another exp](plan_launch_step_pairs_with_other_experiment.md) — E059 s1 10-23
- [pcb 8.0 (10-23 19:35) replaced method lines/parks/windows/measuring caps with lab.py directives + experiments; older park rules = history](project_pcb8_supersedes_method_rules.md)
- [PLAN: owner says eval/VERSION reads X but no → `tools/pcb requests-json`: release RFC lacking "eval/VERSION" = lead "decide", Approve inert; reword](plan_owner_says_file_bumped_verify_before_acting.md) — e12 x4, 10-23
- [REVIEW: last Never-idle fix unregistered, no lever on any line → WAITING FOR OWNER first in Now, follow-up as option (d), no-answer = paused](review_never_idle_fix_unregistered_waiting_for_owner.md) — r0xj s2 10-23
- [PLAN: switch with a pre-route plan on every board → plan-only pass on all starters first (acted list, ≤5 s elsewhere), route acted + fast controls](plan_switch_preroute_plan_pass_on_all_starters_first.md) — r0xj s2 10-23
- [PLAN: copper-adding fix for one board → PART 1 probes starter (pre-route) AND stored routed boards r1-r3 (post-route stage); prefer post](plan_probe_both_pre_and_post_route_forms.md) — r0xj 10-23
- [REVIEW: protected line parks at its last screen → post-mortem, REWRITE [human], defer owner-waiting task; bd --notes REPLACES (use --append-notes)](review_park_protected_line_rewrite_human_and_defer_waiting_task.md) — bcvs 10-23
- [PLAN: main line parks this read, rest parked/gated → Never-idle 1-change fix on fallback, same-opens-every-run board, untested probe form](plan_never_idle_pick_deterministic_board_untested_probe_form.md) — pcb-jp64 10-23
- [PLAN: line's last step → a gated task ("starts at M1") with no dep is ready; builder claims it on close → defer it](plan_last_step_defer_gated_ready_task.md) — pcb-31sp 10-23
