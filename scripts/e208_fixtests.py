import re
p = "tests/test_widen_gap.py"
s = open(p).read()
s = re.sub(r"(widen_ses_to_class\(ses\(\d+, \d+\), DSN)\)", r"\1, legacy=False)", s)
open(p, "w").write(s)
