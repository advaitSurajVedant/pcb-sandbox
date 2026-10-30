p = "router/core/spine.py"
s = open(p).read()
old = "DE_LE = (4.0, 5.0, 6.5, 8.0, 10.0)"
new = "DE_LE = tuple(float(x) for x in os.environ.get('E241_DE_LE', '4,5,6.5,8,10').split(','))"
assert old in s
s = s.replace(old, new)
if "\nimport os" not in s:
    s = s.replace("\nimport json", "\nimport os\nimport json", 1)
open(p, "w").write(s)
