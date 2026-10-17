p='runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs/pcbench__mppt-2420-hc_mppt-2420-hc/s0/fr-work/board.dsn'
t=open(p).read()
i=t.index('(network');print(t[i:i+600]);print('...')
j=t.index('(class');print(t[j-200:j+300])
