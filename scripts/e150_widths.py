import re,collections,json
W="runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield/s0/fr-work/"
ses=open(W+"board.ses").read(); dsn=open(W+"board.dsn").read()
c=collections.Counter(int(m.group(1)) for m in re.finditer(r'\(path \S+ (\d+)',ses))
print("ses path widths (um*10):",dict(c))
print("dsn classes:")
for m in re.finditer(r'\(class (\S+)[^()]*((?:\([^()]*\)\s*)*?)\(rule((?:\s*\((?:width|clearance)[^()]*\))*)',dsn): print(m.group(1),re.findall(r'\((width|clearance) ([\d.]+)',m.group(3)))
print("dsn pathwidth decls:",collections.Counter(re.findall(r'\(width (\d+)\)',dsn)))
