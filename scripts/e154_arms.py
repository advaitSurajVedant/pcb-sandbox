import glob, json, os, time
for f in sorted(glob.glob('runs/e143/e148/*/e148.json')):
    print(f.split('/')[3][-26:], time.strftime('%H:%M', time.gmtime(os.path.getmtime(f))))
    print('  ', open(f).read()[:600].replace('\n', ' '))
