p="router/e555_launch.py"
s=open(p).read()
s=s.replace('''    for k in a.boards.split(","):
        with Pool(2)''','''    for k in a.boards.split(","):
        print(k, "input from", src_of(SHORT[k]), flush=True)
    for k in a.boards.split(","):
        with Pool(2)''')
open(p,"w").write(s)
