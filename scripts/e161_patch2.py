p='router/e143_launch.py'
s=open(p).read()
s=s.replace('w = root / "runs/e143" / arm / bid\n','w = root / "runs/e143" / os.environ.get("E161_OUT", arm) / bid\n')
s=s.replace('''    if arm == "v40x2":
        b = 2 * b
    if arm == "e161":
        env["PCB_E161_TOTAL_S"] = str(int(2 * b))''','''    tot = 2 * b
    if os.environ.get("E161_RATE6"):   # E161 step 4: total = the e14 budget (6 s per connection, 600..14400 s), v40 part keeps the e13 budget
        n = budget.for_board("dev-v2-rs2", bid)["required"]
        tot = min(14400.0, max(600.0, 6.0 * n))
    if arm == "v40x2":
        b = tot
    if arm == "e161":
        env["PCB_E161_TOTAL_S"] = str(int(tot))''')
open(p,'w').write(s)
