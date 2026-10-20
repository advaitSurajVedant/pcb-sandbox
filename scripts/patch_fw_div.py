import re,pathlib
p=pathlib.Path("router/fr_keepout/staged.py"); s=p.read_text()
old=s[s.index("def fixed_wiring"):s.index("def with_wiring")]
new='''def fixed_wiring(ses: str, to_dsn: bool = False) -> str:
    """DSN wire/via entries (type fix) for every wire and via in the SES network_out.
    to_dsn: SES coordinates are 'resolution um N' (N units per um) but DSN values are um, so divide by N
    (pcb-nq02: without it the wires land 10x off the board and Freerouting drops them)."""
    div = 1
    if to_dsn:
        m = re.search(r"\\(resolution\\s+um\\s+(\\d+)\\)", ses[ses.find("(routes"):] if "(routes" in ses else ses)
        div = int(m.group(1)) if m else 1
    f = lambda v: str(int(round(int(v) / div))) if div != 1 else str(v)
    out = []
    for nm, body in _nets_out(ses)[0]:
        for m in re.finditer(r'\\(wire\\s*\\(path\\s+(\\S+)\\s+(\\d+)([^)]*)\\)', body):
            pts = " ".join(f(v) for v in m.group(3).split())
            out.append(f'    (wire (path {m.group(1)} {f(m.group(2))} {pts}) (net {_q(nm)}) (type fix))')
        for m in re.finditer(r'\\(via\\s+("[^"]*"|\\S+)\\s+(-?\\d+)\\s+(-?\\d+)', body):
            out.append(f'    (via {m.group(1)} {f(m.group(2))} {f(m.group(3))} (net {_q(nm)}) (type fix))')
    return "\\n".join(out)


'''
p.write_text(s.replace(old,new))
m=pathlib.Path("router/fr_keepout/__main__.py"); t=m.read_text()
a="                wiring = staged.fixed_wiring(ses1_text)\n                info[\"regions\"]"
assert a in t
m.write_text(t.replace(a,"                wiring = staged.fixed_wiring(ses1_text, to_dsn=True)\n                info[\"regions\"]"))
