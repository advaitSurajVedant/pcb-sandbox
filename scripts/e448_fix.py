p = 'scripts/e448_search.py'
s = open(p).read()
s = s.replace("tag = sys.argv[1].replace('-', '_') if len(sys.argv) > 1 else 'all'",
              "tag = (sys.argv[1].replace('-', '_') if len(sys.argv) > 1 else 'all') + '_f' + os.environ.get('PCB_E448', '0')")
s = s.replace("    for c in ('A', 'B1', 'B2', 'C'):",
              "    npool = sum(1 for pl in r['placed'] if any(grid.capacity(*k) < pl['lanes'] for k in pl['sides']))\n"
              "    out.append('  placed decisions relying on pooled sides: %d of %d' % (npool, len(r['placed'])))\n"
              "    for c in ('A', 'B1', 'B2', 'C'):")
open(p, 'w').write(s)
q = 'scripts/e448_run.sh'
s = open(q).read().replace('timeout 280', 'timeout 500').replace('grep -E "^##|Error|error"', 'grep -E "^##|pooled|Error|error"')
open(q, 'w').write(s)
