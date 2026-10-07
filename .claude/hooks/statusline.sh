#!/usr/bin/env bash
# Status line: model · context used · 5-hour plan usage · prompt-cache hit rate.
# Fields per the Claude Code status line docs (context_window, rate_limits, prompt_cache).
jq -r '
  def pct(x): if x == null then null elif x <= 1 then (x * 100 | floor) else (x | floor) end;
  "[\(.model.display_name // "?")] ctx \((.context_window.used_percentage // 0) | floor)%"
  + (if .rate_limits.five_hour.used_percentage != null
       then " · 5h \(.rate_limits.five_hour.used_percentage | floor)%" else "" end)
  + (if .rate_limits.seven_day.used_percentage != null
       then " · 7d \(.rate_limits.seven_day.used_percentage | floor)%" else "" end)
  + (if .prompt_cache.hit_ratio != null then " · cache \(pct(.prompt_cache.hit_ratio))%" else "" end)
'
