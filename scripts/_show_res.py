import json
d='runs/builder/pcb-fpxu/step5b/4_digit_hex_display_4_digit_display/'
r=json.load(open(d+'result_A.json'))['A']
print('A fr_final',r.get('fr_final'),'legal',str(r.get('legalize'))[:40],'reroute',str(r.get('reroute'))[-110:],'fb',str(r.get('fallback'))[:160])
for k in 'CBD':
    r=json.load(open(d+'result_%s.json'%k))[k]
    print(k,'fb',str(r.get('fallback'))[:300])
