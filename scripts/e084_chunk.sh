for a in "$@"; do timeout 250 uv run python scripts/e084_real.py ${a%:*} ${a#*:} 2>&1 | grep -c "^done"; done
