p='scripts/e448_s4.py'
s=open(p).read()
s=s.replace("secs=round(time.time() - T0))","secs=round(time.time() - T0), why=st.get('e448_why'), lead=os.environ.get('PCB_E448_LEAD', '1'))")
s=s.replace("'runs/builder/e448/s4_%s_f%s.json' % (board, rep['flag'])","'runs/builder/e448/s4_%s_f%s%s.json' % (board, rep['flag'], '' if rep['lead'] == '1' else '_L' + rep['lead'])")
open(p,'w').write(s)
