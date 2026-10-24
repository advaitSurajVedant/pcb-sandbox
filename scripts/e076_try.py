import sys, time
sys.path.insert(0, 'scripts')
import e076_corpus as c
sp = c.splits()
print({k: len(v) for k, v in sp.items() if k != 'author_of'})
b = sp['train'][0]
t = time.time(); print(c.work(b), time.time() - t)
print(open(c.OUT / 'done' / (b + '.json')).read())
