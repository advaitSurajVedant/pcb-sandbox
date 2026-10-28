import json, glob, subprocess

D = 'runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/'
out = {}
for k in ['kitspace_120-channel', 'OpenHardwareExG', 'karabas-nano', 'kitspace_PSLab']:
    d = glob.glob(D + '*' + k + '*/s0')[0]
    L = [l for l in open(d + '/candidate.log') if l.startswith('{')][-1]
    j = json.loads(L)
    fb = j.get('fallback', {})
    rr = j.get('reroute', {})
    r = dict(budget=j.get('budget_s'), total=j.get('total_s'), fr_cap=j.get('freerouting_cap_s'),
             fr_exit=j.get('freerouting_exit'), fr_final=j.get('fr_final'),
             reroute_rounds=len(rr.get('rounds', [])), reroute_s=rr.get('s'),
             reroute_before=rr.get('before'), reroute_after=rr.get('after'),
             fb_start=j.get('fallback_start_s'), fb_tried=fb.get('tried'), fb_added=fb.get('added'),
             fb_fail=fb.get('routed_fail'), fb_before=fb.get('before'), fb_after=fb.get('after'),
             fb_batches=len(fb.get('batches', [])), end_left=fb.get('end_left_s'),
             retry=j.get('retry'), retry_final=j.get('retry_final'))
    a = subprocess.run(['uv', 'run', 'python', 'tools/autopsy.py', 'board', d + '/routed.kicad_pcb',
                        '--input', d + '/input.kicad_pcb'], capture_output=True, text=True).stdout
    try:
        aj = json.loads(a)
        r['autopsy'] = aj
    except Exception:
        r['autopsy'] = a[-400:]
    out[k] = r
json.dump(out, open('runs/e186/table.json', 'w'), indent=1)
for k, r in out.items():
    print(k, {x: r[x] for x in ('budget', 'total', 'end_left', 'fb_start', 'fb_before', 'fb_after', 'fb_fail', 'retry')})
    print('  ', str(r['autopsy'])[:220])
