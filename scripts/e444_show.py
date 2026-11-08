import json
for r in json.load(open('runs/builder/e444/rows.json')):
    out = []
    for an in ('ribbon', 'ribbon10'):
        a = r['arms'][an]
        if a['lays']:
            why = sorted({f['why'].split(' (')[0].split(',')[0] for f in a['runs'] if not f['ok']})
            out.append((an, a['row_fits_n'], a['vias_in_path'], a['path_mm'], why))
    print(r['net'], r['len_mm'], out)
