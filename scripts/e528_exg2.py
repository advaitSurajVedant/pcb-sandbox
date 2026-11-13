import json
for s in (0,):
    p='runs/builder/e524/s3/work/s%d-base-OpenHardwareExG_Shield_OpenHardwareExG_Shield/log.txt'%s
    d=json.loads(open(p).read().splitlines()[-1])
    for k in ('stub','stitch','fallback_start_s','fallback','fallback_s','fr_ripup','total_s','retry','retry_final','e190'):
        print(k,json.dumps(d.get(k))[:300])
