p = "router/e077_ceiling.py"
s = open(p).read()
i = s.index("    if 3 in ARMS:\n        p3 =")
j = s.index("    if 1 not in ARMS:\n        return rows")
blk = s[i:j]
s = s[:i] + s[j:]
blk = blk.replace("        if skip_route:\n            rows.append(dict(board=row[\"board\"], arm=3, dry=True, **i3))\n            return rows\n",
                  "        if skip_route:\n            rows.append(dict(board=row[\"board\"], arm=3, dry=True, **i3))\n            return rows\n")
k = s.index("    if skip_route:\n        info2")
s = s[:k] + blk.replace("            return rows\n", "            return rows\n") + s[k:]
s = s.replace('(arg("--arms") or "0,1,2")', '(arg("--arms") or "0,1,2")')
open(p, "w").write(s)
