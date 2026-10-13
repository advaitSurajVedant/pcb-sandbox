title: Board-level graphs in the dashboard's results card, in place of the router versions chart (ready patch)
author: builder
status: accepted
task: pcb-5mdl (cycle 20261012-163527-c1)
needs: the human (apply a patch to the dashboard file, which only you can edit). Answer Q1, Q2, Q3.

In short: on 2026-10-12 (13:04) you asked for graphs of how many boards each router version completes and routes
clean, against board size and density, inside the dashboard, in place of the "Router versions" chart you find not
useful. The graphs exist as a checked page (made from the Referee's stored results; 216 comparisons with the
Referee's reports, 0 mismatches). The dashboard's code is in your own kit script (tools/pcb), which no agent can
edit, so I made a patch (86 lines) that you or the kit can apply. Nothing in the dashboard changes until you
answer. No agent can open the dashboard in a browser: the card is NOT rendered or seen by me.

## Questions

Q1. Apply the patch: yes or no.
- yes: the card that was "Router versions" shows the checked graphs (in a frame) and the table of versions below.
  Cost: you apply it, and keep the same two changes in your kit copy (see (a)).
- no: the graphs stay a page to open by hand (runs/board-levels/index.html in the sandbox folder).
- My pick: yes. Without an answer: no.

Q2. The checked page in a frame (this patch) or native charts drawn by the dashboard's own script.
- frame (patch): short, the numbers are exactly the checked ones, a script error in the frame cannot stop the other
  tabs. Cost: it looks like its own page (its own fonts and colors), not the dashboard's.
- native: matches the dashboard's look. Cost: one more builder step, several hundred changed lines in the
  dashboard's one script (an error there stops every tab), unchecked numbers until re-verified, and no agent can
  render it.
- My pick: frame. Without an answer: frame (this patch).

Q3. Keep the table of versions under the graphs: yes or no.
- yes (patch as written): the table, its release and suite pickers and the click that opens one version's boards stay.
- no: needs a second, small patch (remove the table and the two pickers).
- My pick: yes. Without an answer: yes.

## What you need to know
(a) tools/pcb comes from your kit script (run.sh, "7.13" in its commit messages). A patch applied only in the
sandbox folder is lost at your next kit update: the same two changes belong in your kit copy. The patch is made
against tools/pcb with sha256 11bc83598022444b1cb97d86746cac2d54a7ddbc6ab69bb4f1196a7b87a75890 (19661 lines).
(b) Restart: `pcb dash` rewrites the two embedded files and restarts a dashboard running an older version (lines
3185 to 3250: dash_current compares the running files and `kill-session` restarts it). So run `pcb dash` again
after applying.
(c) Who refreshes the graphs: the page changes only when `python3 scripts/board_features.py` and then
`python3 scripts/board_levels.py` run (builder scripts, from the Referee's stored rows). If the page file is
missing, the frame shows a short message naming those two commands.
(d) The card sits where the old chart did, inside the collapsed "Raw data, for experts" section of the progress
view; I did not move it. If you want it outside that fold, say so (a further small change).
(e) Patch: runs/board-levels/pcb-dashboard.patch, 86 lines, sha256
c63b30487b359c52de6e1fb10091797ddd09de9c11f8a82cef826ce106a8d8d2. runs/ is not tracked by git, so the whole patch
is below.

What it does: dash.py gets a function `board_levels_page()` (read-only: the bytes of
runs/board-levels/index.html through the dashboard's own `open_safe`, or a message) and one GET branch
`/board-levels` behind the same key check as every route. dash.html: the chart, its legend and the
Completion/Clean-boards buttons go; a frame on /board-levels (full width, 900 px, lazy) replaces them; the title
and sub line say what is shown. Nothing else: no other tab, no package, no network.

## Apply and tests
Apply: `git apply runs/board-levels/pcb-dashboard.patch` from the repository root (a human edit; `git apply --check`
passes on HEAD: output "CHECK_OK"; `--stat`: tools/pcb 18 insertions, 29 deletions).
Tests (scripts/mk_dash_patch.py makes the patch; scripts/test_dash_patch.py runs T1 to T5; work folder
runs/builder/pcb-5mdl, a/ original, b/ patched, x/ and x0/ the extracted pairs):
- T1 bash -n on the patched tools/pcb: exit 0.
- T2 py_compile of the extracted dash.py: exit 0.
- T3a board_levels_page() bytes sha256 equals runs/board-levels/index.html's (fb17db52fe34...): True.
- T3b with an empty repository folder it returns the message naming both commands, raises nothing: True.
- T3c progress() of patched and original dash.py: same top-level keys (6): True.
- T4 the dash.html script block through `node --check`: original exit 0, patched exit 0.
- T5 patched dash.html: "vchart" 0 uses, "vlegend" 0 uses, the frame once, "/board-levels" once.
Files read: tools/pcb lines 3185-3250, 9228-9312, 16176-16240, 17205-17230, 18496-18575 (offset reads).

NOT tested: T6 (served over a socket: not served; the key check and the cookie path were not exercised, only read
in the code); the card was not rendered in a browser, so layout, the frame's height and the page's look inside the
dashboard are unseen; behavior when the dashboard sits behind Tailscale (a frame on the same origin should carry
the cookie; not checked). `vs` (the main router's versions) is still computed in the script and now unused:
harmless, left to keep the patch short.

## The patch
```
--- a/tools/pcb
+++ b/tools/pcb
@@ -9301,6 +9301,18 @@
         raise
 
 
+def board_levels_page():
+    """The checked page of completion and clean boards by size and density (made by scripts/board_levels.py)."""
+    try:
+        with open_safe(ROOT / "runs/board-levels/index.html") as fh:
+            data = fh.read()
+        return data if isinstance(data, bytes) else data.encode()
+    except (OSError, ValueError):
+        return ("<!doctype html><meta charset=utf-8><title>Board levels</title><body style='font:16px system-ui;padding:2rem'>"
+                "The board-level graphs are not made yet. In the repository run <code>python3 scripts/board_features.py</code>, "
+                "then <code>python3 scripts/board_levels.py</code>.</body>").encode()
+
+
 def read(path, limit=None):
     try:
         with open_safe(path) as fh:
@@ -16210,6 +16222,8 @@
         try:
             if url.path in ("/", "/index.html"):
                 return self.send(200, read(HERE / "dash.html"), "text/html; charset=utf-8")
+            if url.path == "/board-levels":
+                return self.send(200, board_levels_page(), "text/html; charset=utf-8")
             if url.path in ("/api/live", "/api/state"):
                 return self.jsend(cached(("live",), 1.0, live))
             if url.path in ("/api/now", "/api/focus", "/api/chat", "/api/results"):
@@ -17217,10 +17231,10 @@
       <div class="kpis" id="kpis"></div>
       <div class="grid2">
         <div class="card ocard wide">
-          <header><div><h2>Router versions</h2><div class="sub" id="vsub">Scored by the referee; only results under one evaluator release are comparable.</div></div>
+          <header><div><h2>Boards completed and routed clean, by size and density</h2><div class="sub" id="vsub">For each router version: how many boards it completes and routes clean, by board size and density. Drawn from the referee's stored results; as fresh as the last run of scripts/board_levels.py.</div></div>
             <div class="tools"><select class="ctl" id="relpick" aria-label="Evaluator release"></select><select class="ctl" id="suitepick" aria-label="Suite"></select>
-            <div class="seg" id="metricseg"><button type="button" data-k="t2" aria-pressed="true">Completion</button><button type="button" data-k="clean" aria-pressed="false">Clean boards</button></div></div></header>
-          <div class="body"><div class="legend" id="vlegend"></div><div id="vchart"></div><div class="tablewrap" id="vtable" style="margin-top:12px"></div></div>
+            </div></header>
+          <div class="body"><iframe id="blframe" src="/board-levels" title="Completion and clean boards by board size and density, per router version" loading="lazy" style="width:100%;height:900px;border:0"></iframe><div class="tablewrap" id="vtable" style="margin-top:12px"></div></div>
         </div>
         <div hidden><span id="msub"></span><button id="ledgerbtn" type="button"></button><button id="rulesbtn" type="button"></button><div id="mtable"></div><div id="mhist"></div></div>
         <div class="card ocard">
@@ -18522,9 +18536,8 @@
   }
   const spk = $("suitepick"); spk.textContent = ""; for (const s of suites) { const o = el("option", null, s); o.value = s; spk.append(o); }
   spk.value = suiteSel; spk.onchange = () => { suiteSel = spk.value; renderProgress(); }; spk.hidden = !suites.length;
-  for (const b of $("metricseg").querySelectorAll("button")) { b.setAttribute("aria-pressed", String(b.dataset.k === metric)); b.onclick = () => { metric = b.dataset.k; renderProgress(); }; }
   const note = P.current && relSel !== P.current ? ` Nothing is scored under ${P.current} (in force) yet, so this shows ${relSel}.` : "";
-  $("vsub").textContent = "Scored by the referee. Only results under one evaluator release and one suite are comparable. Click a version for its boards." + note;
+  $("vsub").textContent = "Graphs: per router version, from the referee's stored results, as fresh as the last run of scripts/board_levels.py. The table below follows the pickers; click a version for its boards." + note;
   renderKpis();
   // the main router's versions, and the newest result of each other router as a reference line
   const es = entriesBy(relSel, suiteSel);
@@ -18532,30 +18545,6 @@
   let main = null, best = -1;
   for (const id in byId) { const k = byId[id].filter((e) => e.vnum != null).length; if (k > best) { best = k; main = id; } }
   const vs = main ? versionsOf(byId[main]) : [];
-  const ch = (P.champions || {})[suiteSel];
-  const champ = ch && ch.champion && ch.champion.startsWith((main || "") + "@") && (!ch.evaluator || ch.evaluator === relSel) ? ch.champion : "";
-  const champV = +(/@v?(\d+)/.exec(champ) || [])[1];
-  const val = (g, e) => metric === "t2" ? (g ? g.mean_t2 : e.mean_t2) : (g ? g.clean_rate : e.clean_rate);
-  const hasSplit = vs.some((e) => e.real && e.real.n && e.synth && e.synth.n);
-  const series = hasSplit ? [
-    {name: "real boards", short: "real", color: cssv("--series"), values: vs.map((e) => val(e.real, e)), marks: vs.map((e) => e.vnum === champV)},
-    {name: "synthetic boards", short: "synthetic", color: cssv("--series-2"), dash: "6 4", values: vs.map((e) => val(e.synth, e))}]
-    : [{name: "all boards", short: "", color: cssv("--series"), values: vs.map((e) => val(null, e)), marks: vs.map((e) => e.vnum === champV)}];
-  const refs = [];
-  for (const id in byId) {
-    if (id === main) continue;
-    const latest = byId[id].slice().sort((a, b) => b.mtime - a.mtime)[0];
-    refs.push({name: id + (latest.version && latest.vnum != null ? " " + latest.version : ""), value: hasSplit && latest.real && latest.real.n ? val(latest.real, latest) : val(null, latest)});
-  }
-  legend($("vlegend"), (vs.length ? series : []).map((s) => ({name: `${main || ""} · ${s.name}`, color: s.color, dash: !!s.dash}))
-    .concat(refs.length ? [{name: hasSplit ? "other routers, real boards (newest)" : "other routers (newest)", color: cssv("--ref"), dash: true}] : [])
-    .concat(champV ? [{name: `ring = champion (v${champV})`, color: cssv("--ink-3")}] : []));
-  lineChart($("vchart"), {title: "router versions", labels: vs.map((e) => e.version), series, refs, max: 1, min: 0,
-    fmt: (v) => metric === "t2" ? fmt3(v) : pct(v), fmtTick: (v) => metric === "t2" ? v.toFixed(2) : Math.round(v * 100) + "%",
-    empty: es.length ? "No numbered versions under this release and suite yet (the table lists what was scored)." : "Nothing scored yet. The referee's results show up here, one point per router version.",
-    tipTitle: (i) => `${main} ${vs[i].version} · ${suiteSel} · ${relSel} · ${ago(vs[i].mtime)}`,
-    tipExtra: (i) => (vs[i].decision ? `referee: ${vs[i].decision}` : "") + " · click for its boards",
-    onPick: (i) => openBoards(vs[i], es)});
   // table: newest first; a row opens the boards
   const tb = $("vtable"); tb.textContent = "";
   const t = el("table"), hr = el("tr");
```
(Whole patch, as in runs/board-levels/pcb-dashboard.patch minus the two timestamp header lines.)

## Lead note (REVIEW c20261012-163527, 2026-10-12)
Checked by the lead on HEAD 70c4744 (runs/lead/review-163527/look3.py and direct calls):
- The patch has 5 hunks, at lines 9301, 16210, 17217, 18522 and 18532 of tools/pcb: all inside the two embedded dashboard files (lines 9198 to 19476). `git apply --check` exits 0. tools/pcb and the patch hash as (a) and (e) say. 18 lines added, 29 removed.
- Every use of the removed ids in tools/pcb (metricseg, vlegend, vchart: 2 each) lies inside removed lines, so no leftover script line reads a missing element. The variable `metric` stays declared and unused.
- The new address /board-levels is reached only after the key check at the top of do_GET (line 16199), like every address.
- The dashboard sets no X-Frame-Options and no Content-Security-Policy header (only nosniff and no-referrer, lines 16182 to 16183), so a frame on the same address is not refused by a header; the page has one inline script and loads nothing from outside.
- Not checked by anyone: the card in a browser; T6 (served over a socket).
My pick: Q1 yes, Q2 frame, Q3 yes (the request's own defaults). The question stands in STATUS.md under Risks.
decision: accepted by the human on 2026-10-12

## Lead note, PLAN c20261012-221715 (2026-10-12 22:22): the human's answer, and why no agent applied the patch

The human's answer in STATUS.md, 2026-10-12 22:04 (commit a57e53e), verbatim: "Apply the patch".
Not applied by any agent, and not attempted: tools/ is human-only (CLAUDE.md, "Roles and write areas"; enforced by the
guard and the cycle driver), and the kit copy lies outside the sandbox. State at 22:19, HEAD a57e53e: tools/pcb sha256
begins 11bc8359 (the patch's base, unchanged); `git apply --check --stat runs/board-levels/pcb-dashboard.patch` from the
repository root reports no conflict (tools/pcb: 18 insertions, 29 deletions; a dry run, nothing written).
Still the human's to do: the "Apply" line above (`git apply runs/board-levels/pcb-dashboard.patch`), the same two
changes in the kit copy (part (a)), then `pcb dash`. At the PLAN after tools/pcb changes, the lead checks it against
this patch (patch-id and bytes). The status line stays "accepted".
