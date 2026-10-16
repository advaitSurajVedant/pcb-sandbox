import json
p = 'router/candidates/fr-keepout.json'
d = json.load(open(p))
print(list(d))
d['command'] = ['uv', 'run', 'python', '-m', 'router.fr_keepout', '{input}', '{output}', '{budget_s}', '{seed}',
                '--grid-net-width', '--reroute-net-width', '--mask-clearance', '--grid-rules']
for k in d:
    if k in ('notes', 'note', 'description'):
        d[k] = ('v31 (pcb-uyax): v25 command plus v23 switches --mask-clearance --grid-rules (v30 switches '
                '--fr-ripup --grid-legal dropped; code kept). Fast loop 2x300s: NRC2016, srambo_1, mearm-base, '
                '4_digit clean 2/2; 9 must-not-break clean 2/2; dropbot open 17/18. ') + d[k]
        print('noted', k)
d['version'] = 31
json.dump(d, open(p, 'w'), indent=1)
