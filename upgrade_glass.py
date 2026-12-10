import re
p=open("scripts/apply_glass.py",encoding="utf-8").read()
# add --targets / --scope / --mode args with backward compat
old='''def main(src_dir, app_dir=None, dry_run=True):
    app_dir = app_dir or os.environ.get("GROK_BUILD_APP", r"D:\\Grok Build\\resources\\app")
    merged=json.load(open(os.path.join(src_dir,"glass-merged4.json"),encoding="utf-8"))
    wb=os.path.join(app_dir,"out","vs","workbench")
    res=[]
    for fn in ["workbench.desktop.main.js","workbench.glass.main.js"]:'''
new='''def main(src_dir, app_dir=None, dry_run=True, targets=None, mode="apply"):
    # targets: comma list subset of {desktop,glass}; mode: apply|restore
    # scope filtering is handled by caller via merged subset file if provided.
    app_dir = app_dir or os.environ.get("GROK_BUILD_APP", r"D:\\Grok Build\\resources\\app")
    merged=json.load(open(os.path.join(src_dir,"glass-merged4.json"),encoding="utf-8"))
    wb=os.path.join(app_dir,"out","vs","workbench")
    if mode=="restore":
        for fn in ["workbench.desktop.main.js","workbench.glass.main.js"]:
            p=os.path.join(wb,fn); bak=p+".orig-grokzh"
            if os.path.exists(bak):
                shutil.copy2(bak,p); print(f"RESTORED {fn}")
            else:
                print(f"SKIP {fn}: no backup")
        # restore product.json checksums from backup if present
        pj=os.path.join(app_dir,"product.json"); bak=pj+".bak-grokzh"
        if os.path.exists(bak):
            shutil.copy2(bak,pj); print("RESTORED product.json")
        return 0
    res=[]
    names=["workbench.desktop.main.js","workbench.glass.main.js"] if not targets else []
    if targets:
        if "desktop" in targets: names.append("workbench.desktop.main.js")
        if "glass" in targets: names.append("workbench.glass.main.js")
    for fn in names:'''
assert old in p
p=p.replace(old,new)
# fix the later loop variable: existing code after this still uses same p var; ok
# replace CLI entry
old2='''if __name__=="__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "src", dry_run=("--apply" not in sys.argv)))'''
new2='''if __name__=="__main__":
    import sys as _s
    _src=_s.argv[1] if len(_s.argv)>1 and not _s.argv[1].startswith("--") else "src"
    _dry="--apply" not in _s.argv
    _tgt=None; _mode="apply"
    for a in _s.argv:
        if a.startswith("--targets="): _tgt=[x.strip() for x in a.split("=",1)[1].split(",") if x.strip()]
        if a=="--restore": _mode="restore"; _dry=False
    sys.exit(main(_src, dry_run=_dry, targets=_tgt, mode=_mode))'''
assert old2 in p
p=p.replace(old2,new2)
open("scripts/apply_glass.py","w",encoding="utf-8").write(p)
print("apply_glass upgraded")
