import json
rows=[json.loads(l) for l in open('runs/builder/fr-keepout-v35/stage_rows.jsonl')]
names=("mppt","rpi-rtc","pwm-2420","NRC2016_usb","srambo_1","mearm")
for r in rows:
    if (r['tag']=='v34r1' and r['open']>0) or (r['tag']!='v34r1' and r['open']>0 and any(n in r['board'] for n in names)) or (r['tag']=='v34r1' and any(n in r['board'] for n in names)):
        print(r['tag'],r['board'][:22],'o',r['open'],'e',r['errs'],'run',r['run_s'],'rr',r['rr_before'],r['rr_after'],r['rr_s'],'fb',r['fb_tried'],r['fb_added'],r['fb_fail'],r['fb_after'],'left',r['fb_left'],'rp',r['rp_att'],r['rp_kept'])
