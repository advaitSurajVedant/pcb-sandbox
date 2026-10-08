#!/bin/bash
# usage: scripts/clone_repos.sh owner/repo ...   shallow-clones into runs/tmp/<owner>__<repo>, prints kicad_pcb counts
cd "$(dirname "$0")/../runs/tmp" || exit 1
export GIT_TERMINAL_PROMPT=0
for r in "$@"; do
  n=$(echo "$r" | sed 's#/#__#')
  [ -d "$n" ] || timeout 120 git clone -q --depth 1 "https://github.com/$r" "$n" >/dev/null 2>&1
  echo "$r $(find "$n" -name '*.kicad_pcb' 2>/dev/null | wc -l)"
done
