import faulthandler, runpy, sys
faulthandler.dump_traceback_later(int(sys.argv[2]), exit=True)
runpy.run_path(sys.argv[1], run_name='__main__')
