import re
p=open("scripts/apply_pack.py",encoding="utf-8").read()
old='''def main(src_dir, app_dir=None, user_data=None, dry_run=True):'''
new='''def main(src_dir, app_dir=None, user_data=None, dry_run=True, mode="apply"):'''
assert old in p; p=p.replace(old,new)
# insert restore branch right after opening lines (after packs lookup guard is messy; instead insert at very top after docstring)
anchor='    app_dir = app_dir or os.environ.get("GROK_BUILD_APP", r"D:\\Grok Build\\resources\\app")'
insert='''    # restore mode: restore pack file + languagepacks.json from .bak-grokzh, clear caches
    if mode=="restore":
        import shutil as _sh
        _ud = user_data or os.environ.get("CURSOR_USER_DATA", os.path.expandvars(r"%APPDATA%\\Cursor"))
        _ext = os.path.join(os.path.expanduser("~"),".cursor","extensions")
        try:
            _packs=[d for d in os.listdir(_ext) if os.path.isdir(os.path.join(_ext,d)) and "language-pack-zh-hans" in d]
        except Exception:
            _packs=[]
        for _pk in _packs:
            _f=os.path.join(_ext,_pk,"translations","main.i18n.json")
            _bak=_f+".bak-grokzh"
            if os.path.exists(_bak):
                _sh.copy2(_bak,_f); print("RESTORED pack",_pk)
        _lp=os.path.join(_ud,"languagepacks.json"); _lpb=_lp+".bak-grokzh"
        if os.path.exists(_lpb):
            _sh.copy2(_lpb,_lp); print("RESTORED languagepacks.json")
        _clp=os.path.join(_ud,"clp")
        if os.path.isdir(_clp):
            for _d in os.listdir(_clp):
                if _d.endswith(".zh-cn"):
                    _sh.rmtree(os.path.join(_clp,_d),ignore_errors=True)
                    print("CLEARED cache",_d)
        return 0
'''
assert anchor in p; p=p.replace(anchor,anchor+"\n"+insert)
old2='''if __name__=="__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "src", dry_run=("--apply" not in sys.argv)))'''
new2='''if __name__=="__main__":
    import sys as _s
    _src=_s.argv[1] if len(_s.argv)>1 and not _s.argv[1].startswith("--") else "src"
    _dry="--apply" not in _s.argv
    _mode="restore" if "--restore" in _s.argv else "apply"
    if _mode=="restore": _dry=False
    sys.exit(main(_src, dry_run=_dry, mode=_mode))'''
assert old2 in p; p=p.replace(old2,new2)
open("scripts/apply_pack.py","w",encoding="utf-8").write(p)
print("apply_pack upgraded")
