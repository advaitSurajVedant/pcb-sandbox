#!/usr/bin/env bash
# doctor — check the sandbox toolchain and wiring. Changes nothing except a temp file in runs/tmp/.
# usage: bash tools/doctor.sh      (exit 1 if anything FAILs)
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 1
fail=0; warn=0
ok()   { printf '  ok    %s\n' "$*"; }
bad()  { printf '  FAIL  %s\n' "$*"; fail=$((fail + 1)); }
note() { printf '  warn  %s\n' "$*"; warn=$((warn + 1)); }
have() { command -v "$1" >/dev/null 2>&1; }

echo "== system"
# shellcheck disable=SC1091
[ -r /etc/os-release ] && . /etc/os-release && ok "${PRETTY_NAME:-linux}, kernel $(uname -r)"
for t in git jq rg tmux make; do
  if have "$t"; then ok "$t"; else bad "$t missing (sudo apt install $t; ripgrep for rg)"; fi
done
if python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
  ok "python3 $(python3 -c 'import platform; print(platform.python_version())')"
else bad "python3 >= 3.11 needed"; fi
if have uv; then ok "uv $(uv --version 2>/dev/null | cut -d' ' -f2)"; else bad "uv missing (curl -LsSf https://astral.sh/uv/install.sh | sh)"; fi
free_gb=$(df -Pk . | awk 'NR==2 {print int($4 / 1048576)}')
if [ "${free_gb:-0}" -ge 30 ]; then ok "disk free ${free_gb} GB"; else note "disk free ${free_gb} GB (< 30 GB; boards + checkpoints grow)"; fi

echo "== claude code"
if have claude; then
  ok "claude $(claude --version 2>/dev/null | head -n1)"
  auth=$(claude auth status 2>/dev/null | jq -r '.authMethod // empty' 2>/dev/null)
  case "$auth" in
    claude.ai|oauth_token) ok "auth: $auth (uses your plan)" ;;
    "") note "auth: couldn't read 'claude auth status' (log in: run claude, then /login)" ;;
    none) bad "not logged in: run claude, then /login" ;;
    *) bad "auth: $auth (would bill the API instead of your Max plan)" ;;
  esac
else
  bad "claude missing (curl -fsSL https://claude.ai/install.sh | bash)"
fi
[ -n "${ANTHROPIC_API_KEY:-}" ] && note "ANTHROPIC_API_KEY is set in this shell (interactive claude asks to use it; tools/cycle.py strips it)"
trust=$(jq -r --arg p "$ROOT" '.projects[$p].hasTrustDialogAccepted // false' "$HOME/.claude.json" 2>/dev/null)
if [ "$trust" = "true" ]; then ok "workspace trusted"; else note "workspace not trusted yet: run 'claude' here once and accept (allow rules are ignored in -p runs until then)"; fi
if have pyright-langserver; then ok "pyright-langserver (for the pyright-lsp plugin)"; else note "pyright-langserver missing (uv tool install pyright)"; fi

echo "== sandbox"
if have bwrap; then ok "bubblewrap"; else bad "bubblewrap missing (sudo apt install bubblewrap socat)"; fi
if have socat; then ok "socat"; else bad "socat missing"; fi
if [ "$(cat /proc/sys/kernel/unprivileged_userns_clone 2>/dev/null || echo 1)" = "0" ]; then
  bad "unprivileged user namespaces are off (Debian sysctl kernel.unprivileged_userns_clone=0): run.sh can enable them"
fi
if [ "$(cat /proc/sys/kernel/apparmor_restrict_unprivileged_userns 2>/dev/null || echo 0)" = "1" ] && [ ! -f /etc/apparmor.d/bwrap ]; then
  bad "AppArmor blocks bwrap user namespaces (Ubuntu 24.04+): run.sh adds the bwrap profile"
fi
if have bwrap; then
  if bwrap --ro-bind / / --dev /dev true 2>/dev/null; then ok "bwrap can create a sandbox"; else bad "bwrap cannot create a sandbox (AppArmor or user namespaces)"; fi
fi

echo "== pcb toolchain"
kv=$(tools/kicad-cli version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -n1)
if [ -z "$kv" ]; then bad "no KiCad found by tools/kicad-cli (run run.sh)"
elif [ "$(printf '%s\n9\n' "$kv" | sort -V | head -n1)" = "9" ]; then ok "KiCad $kv via tools/kicad-cli"
else bad "KiCad $kv is older than 9 (run.sh adds a KiCad 10 AppImage next to it)"; fi
if timeout 120 tools/freerouting -h 2>/dev/null | grep -q USAGE; then ok "Freerouting runs headless via tools/freerouting"
else bad "Freerouting not runnable via tools/freerouting (run run.sh)"; fi

echo "== gpu"
gpu_amd=0; gpu_nv=0
for v in /sys/class/drm/card*/device/vendor; do
  [ -r "$v" ] || continue
  case "$(cat "$v")" in 0x1002) gpu_amd=1 ;; 0x10de) gpu_nv=1 ;; esac
done
if have lspci; then lspci 2>/dev/null | grep -Ei 'vga|3d|display' | head -n 2 | sed 's/^/  info  /'; fi
if [ "$gpu_amd" = 1 ]; then
  if [ -e /dev/kfd ]; then ok "AMD GPU with /dev/kfd (ROCm compute interface)"; else note "AMD GPU but no /dev/kfd: the amdgpu driver's compute part isn't loaded"; fi
  if id -nG | grep -qw render; then ok "you are in the render group"
  elif id -nG "$(id -un)" | grep -qw render; then note "added to the render group, but this login predates it: log out and back in"
  else note "not in the render group: sudo usermod -aG render,video \$USER, then log out and in"; fi
  gfx=""
  for p in /sys/class/kfd/kfd/topology/nodes/*/properties; do
    [ -r "$p" ] || continue
    t=$(awk '$1 == "gfx_target_version" {print $2}' "$p")
    case "$t" in ''|0|*[!0-9]*) continue ;; esac
    gfx="$gfx $(printf 'gfx%d%x%x' $((t / 10000)) $((t / 100 % 100)) $((t % 100)))"
  done
  [ -n "$gfx" ] && printf '  info  ROCm target(s):%s (two targets usually means a CPU iGPU plus your card; see START_HERE.md §9)\n' "$gfx"
  if grep -qE '^[[:space:]]*"torch' pyproject.toml 2>/dev/null; then ok "PyTorch is in the project (GPU jobs: tools/gpu-run <name> uv run python ...)"
  else note "PyTorch isn't in the project yet: bash run.sh adds it (approved; START_HERE.md §9)"; fi
elif [ "$gpu_nv" = 1 ]; then
  if have nvidia-smi; then ok "$(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader 2>/dev/null | head -n1)"; else note "NVIDIA GPU but no nvidia-smi: install the NVIDIA driver"; fi
else note "no AMD or NVIDIA GPU detected (the agents' GPU jobs, the predictor first, need one)"; fi

echo "== memory and context tools"
if have bd; then ok "$(bd --version 2>/dev/null | head -n1)"; else bad "beads (bd) missing (START_HERE.md §2.2)"; fi
if [ -d .beads ]; then ok "beads initialised"; else note "beads not initialised: bd init"; fi
if have graphify; then ok "graphify"; else bad "graphify missing (uv tool install graphifyy)"; fi
if [ -f graphify-out/graph.json ]; then ok "code graph built"; else note "no code graph yet: graphify update ."; fi
if grep -qs graphify .git/hooks/post-commit; then ok "graphify git hook"; else note "graphify git hook missing: graphify hook install"; fi
if [ -f docs/INDEX.md ]; then ok "docs/INDEX.md"; else note "docs/INDEX.md missing: make index"; fi

echo "== wiring"
for f in .claude/settings.json .claude/hooks/ownership.json; do
  if python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$f" 2>/dev/null; then ok "$f parses"; else bad "$f is not valid JSON"; fi
done
if grep -q "__ROOT__" .claude/settings.json; then bad "settings.json still contains __ROOT__"; fi
mkdir -p runs/tmp
seq 1 2000 > runs/tmp/doctor_big.txt
echo "{\"tool_name\":\"Read\",\"tool_input\":{\"file_path\":\"$ROOT/runs/tmp/doctor_big.txt\"}}" \
  | CLAUDE_PROJECT_DIR="$ROOT" python3 .claude/hooks/guard.py 2>/dev/null
if [ $? -eq 2 ]; then ok "read guard blocks a 2000-line whole-file read"; else bad "read guard did not block"; fi
echo "{\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$ROOT/eval/x.py\"}}" \
  | PCB_ROLE=builder CLAUDE_PROJECT_DIR="$ROOT" python3 .claude/hooks/guard.py 2>/dev/null
if [ $? -eq 2 ]; then ok "ownership guard blocks builder writing eval/"; else bad "ownership guard did not block"; fi
qout=$(echo '{"tool_name":"Bash","tool_input":{"command":"pytest -q"}}' | CLAUDE_PROJECT_DIR="$ROOT" python3 .claude/hooks/quiet_bash.py)
if [[ "$qout" == *tools/q* ]]; then ok "quiet hook routes pytest through tools/q"; else bad "quiet hook did not wrap pytest"; fi
rm -f runs/tmp/doctor_big.txt
if python3 tools/pb.py lint >/dev/null; then ok "playbooks lint"; else note "playbook lint issues: tools/pb.py lint"; fi

echo
echo "doctor: $fail failure(s), $warn warning(s)"
[ "$fail" -eq 0 ]
