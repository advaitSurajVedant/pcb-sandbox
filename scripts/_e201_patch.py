p="router/fr_keepout/__main__.py"
s=open(p).read()
old="    dsn.write_text(text)\n    info[\"minima\"] = minima\n"
new="""    if os.environ.get("E201_NETS_FILE"):  # E201 (default off): only the nets listed in this file stay in the network; the rest are plain obstacles
        from router.fr_keepout import staged as _st201
        text = _st201.only_nets(text, set(Path(os.environ["E201_NETS_FILE"]).read_text().split("\\n")) - {""})
    dsn.write_text(text)
    info["minima"] = minima
"""
assert s.count(old)==1
open(p,"w").write(s.replace(old,new))
