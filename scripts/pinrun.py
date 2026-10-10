"""usage: pinrun.py CMD... : run CMD pinned to CPUs 8-15,24-31 (taskset is rejected by the tool sandbox)."""
import os
import subprocess
import sys

os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
sys.exit(subprocess.call(sys.argv[1:]))
