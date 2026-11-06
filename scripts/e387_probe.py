import pcbnew, sys, os
for f in sys.argv[1:]:
    b = pcbnew.LoadBoard(f)
    print(os.path.getsize(f), type(b), hasattr(b, 'Zones'))
