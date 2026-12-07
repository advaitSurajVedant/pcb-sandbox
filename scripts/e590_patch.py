p="router/e590_rerun.py"
s=open(p).read()
s=s.replace('''    os.environ["TMPDIR"] = str(tmp)   # the router's mkdtemp lands here, where the watcher sees it
''','''    import tempfile
    old_env, old_td = os.environ.get("TMPDIR"), tempfile.tempdir
    os.environ["TMPDIR"] = str(tmp)   # the router's mkdtemp lands here, where the watcher sees it
    tempfile.tempdir = str(tmp)       # tempfile caches its dir: set it too
''')
s=s.replace('''        th.join(10)
        shutil.rmtree(tmp, ignore_errors=True)
''','''        th.join(10)
        shutil.rmtree(tmp, ignore_errors=True)
        tempfile.tempdir = old_td
        if old_env is None:
            os.environ.pop("TMPDIR", None)
        else:
            os.environ["TMPDIR"] = old_env
''')
open(p,"w").write(s)
