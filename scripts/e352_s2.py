import subprocess, os
os.chdir('/home/advait/pcb-sandbox')
for a in ('SR', 'SF'):
    with open('runs/builder/e352/s2_%s.log' % a, 'w') as f:
        subprocess.run(['uv', 'run', 'python', 'router/e346_run.py', '--arms', a, '--procs', '16'], stdout=f, stderr=subprocess.STDOUT)
