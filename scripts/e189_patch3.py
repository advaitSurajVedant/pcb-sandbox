p = "router/fr_keepout/e182_both.py"
s = open(p).read()
s = s.replace("    if sdir is not None:  # rule files the run folder lacks come from the board's own suite folder",
              "    if sdir is not None and name != \"v40\":  # E195: the v40 arm runs in the folder plain v40 gets (no extra rule files); the plan arm's come from the suite folder")
s = s.replace("def key(w: Path):", "def key(w: Path, sdir=None):")
s = s.replace("    shutil.copyfile(w / \"input.kicad_pcb\", sc / \"input.kicad_pcb\")\n",
 "    if sdir is not None:  # scoring always sees the board's own rule files (what the Referee reads), whichever arm\n"
 "        for suf in RULE_FILES:\n"
 "            if (sdir / (\"input.\" + suf)).is_file():\n"
 "                shutil.copyfile(sdir / (\"input.\" + suf), sc / (\"input.\" + suf))\n"
 "                shutil.copyfile(sdir / (\"input.\" + suf), sc / (\"routed.\" + suf))\n"
 "    shutil.copyfile(w / \"input.kicad_pcb\", sc / \"input.kicad_pcb\")\n")
s = s.replace("def _score(w: Path, q):", "def _score(w: Path, q, sdir=None):").replace("key(w)), None))", "key(w, sdir)), None))").replace("q.put((w.name, key(w), None))", "q.put((w.name, key(w, sdir), None))")
s = s.replace("args=(work / n, q)", "args=(work / n, q, sdir)")
open(p, "w").write(s)
