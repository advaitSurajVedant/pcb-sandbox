import re
p='router/fr_keepout/e143_settings.py'
s=open(p).read()
s=s.replace('''    return [i for i, n in enumerate(names) if 0 < i < len(names) - 1 and cover.get(n, 0.0) / box > 0.33]
''','''    inner = [i for i, n in enumerate(names) if 0 < i < len(names) - 1]
    zone_pl = [i for i in inner if cover.get(names[i], 0.0) / box > 0.33]
    if zone_pl:
        plane_positions.rule = "zones"
        return zone_pl
    types = {}
    for c in (lay[1:] if lay else []):
        if isinstance(c, list) and len(c) > 2 and str(c[1]).endswith(".Cu"):
            types[str(c[1])] = str(c[2])
    typed = [i for i in inner if types.get(names[i]) in ("power", "mixed")]
    if typed:
        plane_positions.rule = "layer_type"
        return typed
    plane_positions.rule = "none"
    return []


plane_positions.rule = ""
''')
s=s.replace('args.info["planes_closed"] = [layers[i] for i in pos]','args.info["planes_closed"] = [layers[i] for i in pos]\n        args.info["planes_rule"] = plane_positions.rule')
open(p,'w').write(s)
