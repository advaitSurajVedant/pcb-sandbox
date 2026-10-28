import json, sys
p = sys.argv[1]
s = json.load(open(p))
for st in s:
    pr = st.get('params', {})
    if 'env_v40' in pr:
        pr['env_v40'] = '(none: plain v40, no PCB_WITH_RULES)'
    if 'reserve_frac' in pr:
        pr['reserve_max_s'] = 240
    if st['id'] == 'split':
        st['does'] = st['does'].replace('3% scoring reserve (30-120 s)', '3% scoring reserve (30-240 s)')
        pr['hard_stop'] = 'killpg at arm budget'
    if 'pick' in st['id'] or 'keep' in st['id']:
        pr['pick_key'] = '(shorts, -T2, T3) from eval.metrics.tiers with suite rule files; ties to v40'
    print(st['id'], '|', st['does'][:160])
json.dump(s, open(p, 'w'), indent=1)
