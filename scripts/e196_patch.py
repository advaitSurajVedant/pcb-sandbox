p='router/fr_keepout/e182_both.py'
s=open(p).read()
old='''    info = {"router": "fr-keepout-e182"'''
new='''    if best:  # E196: the pick goes to the output path, with the files the plain router leaves beside it
        wb = work / best
        for f in wb.iterdir():
            if f.is_file() and f.name.startswith("routed"):
                shutil.copyfile(f, out.parent / (out.stem + f.name[len("routed"):]))
        if (wb / "stages").is_dir():
            shutil.copytree(wb / "stages", out.parent / "stages", dirs_exist_ok=True)
    info = {"router": "fr-keepout-e182"'''
assert old in s
open(p,'w').write(s.replace(old,new,1))
