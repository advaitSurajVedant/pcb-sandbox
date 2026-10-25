import re, sys
for f in sys.argv[1:]:
    t = open(f).read()
    print(f[-60:], len(set(re.findall(r"\(segment[^\n]*\n(?:[^\n]*\n){0,6}?\s*\(net (\d+)\)", t))), t.count("(segment"))
