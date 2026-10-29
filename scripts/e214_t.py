import pcbnew, sys
a = pcbnew.LoadBoard(sys.argv[1])
b = pcbnew.LoadBoard(sys.argv[1])
print('TYPES', type(a), type(b), hasattr(a, 'GetTracks'), hasattr(b, 'GetTracks'))
