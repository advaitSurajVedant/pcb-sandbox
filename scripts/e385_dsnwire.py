import re, sys
t = open(sys.argv[1]).read()
print(len(t), "wire", t.count("(wire"), "via", t.count("(via "), "quoted_names", len(re.findall(r'"[^"\n()]*"[A-Za-z]\w*""', t)))
print(re.findall(r'\(string_quote (.)\)', t), re.findall(r'\(space_in_quoted_tokens \w+\)', t))
i = t.index("(wiring")
print(t[i:i + 500].replace("\n", " "))
w = t[i:]
print("wire nets", len(set(re.findall(r'\(net ("[^"]*"|\S+)', w))), "types", {k: w.count(k) for k in ("(type protect)", "(type route)", "(type fix)")})
