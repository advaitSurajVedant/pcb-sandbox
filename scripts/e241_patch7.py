p = "router/core/spine.py"
s = open(p).read()
s = s.replace("                                        if lg_ is not None:\n                                            got", "                                        if os.environ.get('E241_DBG') and lg_ is None:\n                                            print('  try', nm_, Le, sh, li_, sl_, flush=True)\n                                        if lg_ is not None:\n                                            got")
open(p, "w").write(s)
