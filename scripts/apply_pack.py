import json,os,hashlib,sys
def main(src_dir, app_dir=None, user_data=None, dry_run=True, mode="apply"):
    """
    Merge Cursor-proprietary zh translations into the installed ms zh-hans language pack.
    Keys are aligned to the INSTALLED Grok Build version via out/nls.keys.json + nls.messages.json.
    """
    app_dir = app_dir or os.environ.get("GROK_BUILD_APP", r"D:\Grok Build\resources\app")
    # restore mode: restore pack file + languagepacks.json from .bak-grokzh, clear caches
    if mode=="restore":
        import shutil as _sh
        _ud = user_data or os.environ.get("CURSOR_USER_DATA", os.path.expandvars(r"%APPDATA%\Cursor"))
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

    user_data = user_data or os.environ.get("CURSOR_USER_DATA", os.path.expandvars(r"%APPDATA%\Cursor"))
    out_dir=os.path.join(app_dir,"out")
    groups=json.load(open(os.path.join(out_dir,"nls.keys.json"),encoding="utf-8"))
    msgs=json.load(open(os.path.join(out_dir,"nls.messages.json"),encoding="utf-8"))
    tr=json.load(open(os.path.join(src_dir,"translated6.json"),encoding="utf-8"))
    reuse=json.load(open(os.path.join(src_dir,"pack-todo2.json"),encoding="utf-8"))["reuse"]
    # find installed zh-hans pack dir
    ext_root=os.path.join(os.path.expanduser("~"),".cursor","extensions")
    packs=[d for d in os.listdir(ext_root) if os.path.isdir(os.path.join(ext_root,d)) and "language-pack-zh-hans" in d]
    if not packs:
        print("ERROR: no zh-hans language pack found in",ext_root); return 2
    packs.sort()
    pack_dir=os.path.join(ext_root,packs[-1])
    pack_file=os.path.join(pack_dir,"translations","main.i18n.json")
    bak=pack_file+".bak-grokzh"
    if not os.path.exists(bak):
        import shutil; shutil.copy2(pack_file,bak)
    base=json.load(open(bak,encoding="utf-8"))
    contents=base["contents"]
    i=0; covered=0; still=0
    for mod,kl in groups:
        m=contents.setdefault(mod,{})
        for key in kl:
            en=msgs[i]; i+=1
            zh=tr.get(en) or reuse.get(en)
            if zh: covered+=1; m[key]=zh
            else: still+=1
    merged={"version":base.get("version","1.0.0"),"contents":contents}
    h=hashlib.md5(json.dumps(merged,ensure_ascii=False,separators=(",",":")).encode("utf-8")).hexdigest()
    if dry_run:
        print(f"DRY-RUN pack={packs[-1]} indexed={i} covered={covered} stillEN={still} newHash={h}")
        return 0
    json.dump(merged,open(pack_file,"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
    # update languagepacks.json hash (lower-case path like vscode does)
    lp_path=os.path.join(user_data,"languagepacks.json")
    if os.path.exists(lp_path):
        import shutil
        lp=lp_path+".bak-grokzh"
        if not os.path.exists(lp): shutil.copy2(lp_path,lp)
        lpd=json.load(open(lp_path,encoding="utf-8"))
        if "zh-cn" in lpd:
            lpd["zh-cn"]["hash"]=h
            lpd["zh-cn"]["translations"]["vscode"]=pack_file.lower().replace("\\","\\")
        json.dump(lpd,open(lp_path,"w",encoding="utf-8"),ensure_ascii=False)
    # clear clp caches so NLS regenerates
    clp=os.path.join(user_data,"clp")
    if os.path.isdir(clp):
        import shutil
        for d in os.listdir(clp):
            if d.endswith(".zh-cn"):
                shutil.rmtree(os.path.join(clp,d),ignore_errors=True)
    print(f"OK pack merged: covered={covered} stillEN={still} hash={h}")
    return 0
if __name__=="__main__":
    import sys as _s
    _src=_s.argv[1] if len(_s.argv)>1 and not _s.argv[1].startswith("--") else "src"
    _dry="--apply" not in _s.argv
    _mode="restore" if "--restore" in _s.argv else "apply"
    if _mode=="restore": _dry=False
    sys.exit(main(_src, dry_run=_dry, mode=_mode))
