import faulthandler, sys, runpy
faulthandler.dump_traceback_later(150, repeat=True, file=sys.stderr)
sys.argv = ["lane_ribbon_lay"] + sys.argv[1:]
runpy.run_module("router.fr_keepout.lane_ribbon_lay", run_name="__main__")
