import json,re,os,sys,hashlib,shutil
cn=re.compile(r"[\u4e00-\u9fff]")
BAD={"Tab","Rules","Skills","Subagent","Subagents","Appearance","Fun"}
def jsesc(s):
    out=[]
    for ch in s:
        o=ord(ch)
        if ch=='"': out.append('\\"')
        elif ch=='\\': out.append('\\\\')
        elif ch=='\n': out.append('\\n')
        elif ch=='\r': out.append('\\r')
        elif ch=='\t': out.append('\\t')
        elif o<0x20 or o>0x7e: out.append('\\u%04x'%o)
        else: out.append(ch)
    return ''.join(out)
def lit(s): return '"'+jsesc(s)+'"'
EXTRAS=[
    ("`${vi(xi)} Settings`","`${vi(xi)} 设置`"),
    ('"Search settings Ctrl+F"','"\\u641c\\u7d22\\u8bbe\\u7f6e Ctrl+F"'),
    ('"Search settings"','"\\u641c\\u7d22\\u8bbe\\u7f6e"'),
    ('"Weekly usage limit"','"\\u5468\\u7528\\u91cf\\u4e0a\\u9650"'),
    ('"Monthly usage limit"','"\\u6708\\u7528\\u91cf\\u4e0a\\u9650"'),
    ('"Weekly usage limit reached. It resets in 4 days."','"\\u5df2\\u8fbe\\u5230\\u6bcf\\u5468\\u7528\\u91cf\\u4e0a\\u9650\\u3002\\u5c06\\u5728 4 \\u5929\\u540e\\u91cd\\u7f6e\\u3002"'),
    ('"Included in Free"','"\\u5305\\u542b\\u5728 Free \\u4e2d"'),
    ('"Get Premium"','"\\u83b7\\u53d6 Premium"'),
    ('"Upgrade"','"\\u5347\\u7ea7"'),
    ('`Search settings ${o}`','`\\u641c\\u7d22\\u8bbe\\u7f6e ${o}`'),
    ('`Weekly usage resets on ${l5r(n)} (${ANc(n,t)})`','`\\u6bcf\\u5468\\u7528\\u91cf\\u5728 ${l5r(n)} \\u91cd\\u7f6e\\u02c8${ANc(n,t)}\\u02c9`'),
]
CJK_MARKER="\\u667a\\u80fd"  # escaped \\\\u667a\\u80fd (智) presence implies patched
def looks_original(text):
    # original files contain no \\\\u667a\\u80fd\\u4f53 (智能体) escapes
    return "\\u667a\\u80fd\\u4f53" not in text and "\\u65b0\\u5efa\\u804a\\u5929" not in text
def patch_file(path, merged):
    orig=path+".orig-grokzh"
    cur=open(path,encoding="utf-8").read()
    if os.path.exists(orig):
        backup_text=open(orig,encoding="utf-8").read()
    else:
        backup_text=None
    if backup_text is not None and looks_original(backup_text):
        src=backup_text
    elif looks_original(cur):
        src=cur
        shutil.copy2(path,orig)
    else:
        raise SystemExit(f"ERROR: {path} 看起来已被补丁过，且没有可用的原始备份。请先运行 uninstall.ps1 或手动恢复原版后再试。")
    eff={k:v for k,v in merged.items() if v!=k and cn.search(v) and k not in BAD}
    out=src; total=0; hits=0
    for k in sorted(eff,key=lambda k:-len(k)):
        pat=lit(k); n=out.count(pat)
        if n: out=out.replace(pat,lit(eff[k])); total+=n; hits+=1
    for old,new in EXTRAS:
        n=out.count(old)
        if n: out=out.replace(old,new); total+=n
    old="label:'Reset \"Don\\u2019t Ask Again\" Dialogs'"
    new="label:'\\u91cd\\u7f6e\\u201c\\u4e0d\\u518d\\u63d0\\u793a\\u201d\\u5bf9\\u8bdd\\u6846'"
    n=out.count(old)
    if n: out=out.replace(old,new); total+=n
    frag="We've introduced a new home for all the ways to customize "
    n=out.count(frag)
    if n: out=out.replace(frag,"我们已为自定义 ")
    return out,total,hits
def main(src_dir, app_dir=None, dry_run=True, targets=None, mode="apply"):
    # targets: comma list subset of {desktop,glass}; mode: apply|restore
    # scope filtering is handled by caller via merged subset file if provided.
    app_dir = app_dir or os.environ.get("GROK_BUILD_APP", r"D:\Grok Build\resources\app")
    merged=json.load(open(os.path.join(src_dir,"glass-merged4.json"),encoding="utf-8"))
    wb=os.path.join(app_dir,"out","vs","workbench")
    if mode=="restore":
        _want=os.environ.get("GZ_TARGETS","")
        _names=["workbench.desktop.main.js","workbench.glass.main.js"]
        if _want:
            _names=[]
            if "desktop" in _want: _names.append("workbench.desktop.main.js")
            if "glass" in _want: _names.append("workbench.glass.main.js")
        for fn in _names:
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
    for fn in names:
        p=os.path.join(wb,fn)
        if not os.path.exists(p): continue
        out,total,hits=patch_file(p,merged)
        res.append((fn,total,hits,out,p))
    import subprocess
    for fn,total,hits,out,p in res:
        if dry_run:
            print(f"DRY-RUN {fn}: replacements={total} distinct={hits} len={len(out)}")
        else:
            tmp=p+".grokzh-check.js"
            open(tmp,"w",encoding="utf-8",newline="").write(out)
            try:
                r=subprocess.run(["node","--check",tmp],capture_output=True)
            finally:
                if os.path.exists(tmp): os.remove(tmp)
            if r.returncode!=0:
                print(f"ERROR syntax check failed for {fn}; NOT installed")
                print(r.stderr.decode("utf-8","replace")[:500])
                return 2
            open(p,"w",encoding="utf-8",newline="").write(out)
            print(f"OK {fn}: replacements={total}")
    if dry_run: return 0
    # integrity checksums update in product.json (sha256 base64 without trailing padding)
    import base64
    pj=os.path.join(app_dir,"product.json")
    p=json.load(open(pj,encoding="utf-8"))
    bak=pj+".bak-grokzh"
    if not os.path.exists(bak): shutil.copy2(pj,bak)
    def b64sha(fp):
        return base64.b64encode(hashlib.sha256(open(fp,"rb").read()).digest()).decode().rstrip("=")
    for fn in ["workbench.desktop.main.js","workbench.glass.main.js"]:
        rel="vs/workbench/"+fn
        fp=os.path.join(wb,fn)
        if os.path.exists(fp): p["checksums"][rel]=b64sha(fp)
    json.dump(p,open(pj,"w",encoding="utf-8"),ensure_ascii=False,indent="\t",separators=(",", ": "))
    print("product.json checksums updated")
    return 0
if __name__=="__main__":
    import sys as _s
    _src=_s.argv[1] if len(_s.argv)>1 and not _s.argv[1].startswith("--") else "src"
    _dry="--apply" not in _s.argv
    _tgt=None; _mode="apply"
    for a in _s.argv:
        if a.startswith("--targets="): _tgt=[x.strip() for x in a.split("=",1)[1].split(",") if x.strip()]
        if a=="--restore": _mode="restore"; _dry=False
    sys.exit(main(_src, dry_run=_dry, targets=_tgt, mode=_mode))
