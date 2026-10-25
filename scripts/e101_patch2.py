p="scripts/e100_d003.py"
s=open(p).read()
s=s.replace('O = ROOT + "/runs/builder/e100/d003/"','O = ROOT + ("/runs/builder/e101/" + os.environ.get("E101_TAG", "base") + "/" if os.environ.get("E101_TAG") else "/runs/builder/e100/d003/")')
s=s.replace('float(budget), ev.append)','float(budget), ev.append, window=bool(os.environ.get("E101_WINDOW")))\n    json.dump(ev, open(O + short + ".events.json", "w"))')
open(p,"w").write(s)
