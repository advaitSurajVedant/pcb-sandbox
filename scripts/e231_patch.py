p = 'router/fr_keepout/neck_walled.py'
s = open(p).read()
i = s.index('\n\ndef neck_ses')
s = s[:i] + '\n'
s = s.replace("SES import: `neck_ses` keeps those nets' wires at their DSN width (no widening to the Power width).",
              "SES import: widen_ses_to_class reads the final DSN, so these nets widen only to the narrow width, never back to Power.")
open(p, 'w').write(s)
p = 'router/fr_keepout/__main__.py'
s = open(p).read()
a = '    if os.environ.get("PCB_E177") in ("model", "plain"):'
assert a in s
s = s.replace(a, '''    if os.environ.get("PCB_NECK_WALLED") == "1":  # E231 (default off): Power-class nets walled in at a fine-pitch pad get the board's narrowest class width
        from router.fr_keepout import neck_walled
        text, info["neck_walled"] = neck_walled.apply(text, sexpr.parse_file(inp), minima.get("min_track_width", 0.0))
''' + a, 1)
open(p, 'w').write(s)
