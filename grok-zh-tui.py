"""Grok Build zh suite -- interactive TUI.

Menu (8 items). Behaviour descriptions stay in code only (not shown in menu).
Loop does not exit until user explicitly chooses quit.
"""
import os,sys,subprocess,shutil,json,time,re,importlib.util

HERE=os.path.dirname(os.path.abspath(__file__))
FROZEN=getattr(sys,"frozen",False)
BASE_DIR=os.path.dirname(sys.executable) if FROZEN else HERE
ROOT=BASE_DIR
def _resolve_src():
    if FROZEN:
        bundled=os.path.join(getattr(sys,"_MEIPASS",BASE_DIR),"src")
        if os.path.isdir(bundled): return bundled
        return os.path.join(BASE_DIR,"src")
    return os.path.join(HERE,"src")
SRC=_resolve_src()
APP=os.environ.get("GROK_BUILD_APP", r"D:\Grok Build\resources\app")
USER_DATA=os.environ.get("CURSOR_USER_DATA", os.path.expandvars(r"%APPDATA%\Cursor"))
SETTINGS=os.path.join(USER_DATA,"User","settings.json")
MAIN_JS=os.path.join(APP,"out","main.js")
WB=os.path.join(APP,"out","vs","workbench")

# mode resolution (internal only)
KILL_ORIG='const r=t==="molten";return e.openBeta&&r?{requestedMode:"molten",decidedBy:e.gate?"gate":"override",setting:e.gate?null:{kind:"beta",beta:r}}:{requestedMode:n,decidedBy:"gate",setting:e.openBeta&&!e.gate?{kind:"beta",beta:!1}:null}'
KILL_MARKER='const r=t==="molten";return{requestedMode:"glass",decidedBy:"override",setting:null}'
OPEN_FULL='openOrFocusAgentsWindow(e){return _Et(e,this.environmentMainService.args,{open:this.openAgentsWindow},this.hostedAgentsWindowMainService)}'
OPEN_OFF='openOrFocusAgentsWindow(e){return void 0}'

def pause():
    try: input("\n按回车返回主菜单...")
    except (EOFError,KeyboardInterrupt): pass

def _load_script(name):
    # frozen: scripts are bundled as data files under _MEIPASS; source: ROOT/scripts
    candidates=[]
    try: candidates.append(os.path.join(sys._MEIPASS,"scripts",name))
    except Exception: pass
    candidates.append(os.path.join(ROOT,"scripts",name))
    candidates.append(os.path.join(ROOT,"scripts",name))
    path=next((c for c in candidates if os.path.exists(c)),candidates[-1])
    spec=importlib.util.spec_from_file_location("_grokzh_"+name.replace(".py",""),path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def run_pack(mode="apply"):
    mod=_load_script("apply_pack.py")
    return mod.main(SRC, mode=mode, dry_run=(mode!="apply"))

def run_glass(mode="apply", targets=None):
    mod=_load_script("apply_glass.py")
    if mode=="restore":
        return mod.main(SRC, dry_run=False, targets=targets, mode="restore")
    return mod.main(SRC, dry_run=False, targets=targets, mode="apply")

def close_cursor():
    ps=subprocess.run(["tasklist","/FI","IMAGENAME eq Cursor.exe"],capture_output=True,text=True)
    if "Cursor.exe" in (ps.stdout or ""):
        print("正在关闭 Cursor ...")
        subprocess.call(["taskkill","/IM","Cursor.exe"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        time.sleep(5)
        subprocess.call(["taskkill","/IM","Cursor.exe","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        time.sleep(2)

def current_state():
    s={}
    try: t=open(MAIN_JS,encoding="utf-8").read()
    except Exception: t=""
    s["glass_mode"]="killed" if KILL_MARKER in t else ("original" if KILL_ORIG in t else "unknown")
    s["open_shortcut"]="off" if OPEN_OFF in t else ("on" if OPEN_FULL in t else "unknown")
    ext_root=os.path.join(os.path.expanduser("~"),".cursor","extensions")
    merged="none"
    try:
        packs=[d for d in os.listdir(ext_root) if "language-pack-zh-hans" in d]
        for pk in packs:
            f=os.path.join(ext_root,pk,"translations","main.i18n.json")
            if os.path.exists(f):
                txt=open(f,encoding="utf-8").read()
                merged="merged" if "\\u667a\\u80fd\\u4f53" in txt or "智能体" in txt else "original"
    except Exception: pass
    s["langpack"]=merged
    patched="unknown"
    try:
        txt=open(os.path.join(WB,"workbench.desktop.main.js"),encoding="utf-8").read()
        patched="patched" if "\\u667a\\u80fd\\u4f53" in txt or "智能体" in txt else "original"
    except Exception: pass
    s["glass"]=patched
    try: st=json.load(open(SETTINGS,encoding="utf-8"))
    except Exception: st={}
    s["button"]=st.get("workbench.agentsWindowButton.enabled","<unset>")
    return s

def show_status():
    print("\n--- 状态 ---")
    s=current_state()
    print(" 语言包:",s.get("langpack"))
    print(" IDE 汉化(glass/desktop):",s.get("glass"))
    print(" main.js molten 模式:",s.get("glass_mode"))
    print(" 内置 Agents Window 打开:",s.get("open_shortcut"))
    print(" 标题栏按钮 enabled:",s.get("button"))
    print(" 安装目录:",APP)
    pause()

# ---- 1: install/use our language pack + run IDE localization script ----
def f1():
    close_cursor()
    print("\n>>> 汉化 IDE Window")
    rc1=run_pack("apply")
    if rc1!=0: print("语言包步骤失败 rc=",rc1)
    rc2=run_glass("apply", targets=["desktop","glass"])
    if rc2!=0: print("IDE 界面步骤失败 rc=",rc2)
    if rc1==0 and rc2==0: print("完成。请重启 Cursor 生效。")
    pause()

# ---- 2: remove pack merge + undo IDE script ----
def f2():
    close_cursor()
    print("\n>>> 取消 IDE Window 汉化")
    run_pack("restore")
    run_glass("restore")
    print("已恢复语言包与 IDE 界面原版")
    pause()

# ---- 3: localize Agent Window without molten zh bundle ----
def f3():
    close_cursor()
    print("\n>>> 汉化 Agent Window")
    t=open(MAIN_JS,encoding="utf-8").read()
    bak=MAIN_JS+".orig-grokzh"
    changed=False
    if KILL_MARKER not in t and KILL_ORIG in t:
        if not os.path.exists(bak): shutil.copy2(MAIN_JS,bak)
        open(MAIN_JS,"w",encoding="utf-8").write(t.replace(KILL_ORIG,KILL_MARKER,1))
        changed=True
    rc=run_glass("apply", targets=["glass","desktop"])
    print("Agent Window 汉化完成" if rc==0 else "失败 rc="+str(rc), "(molten 已禁用)" if changed else "")
    pause()

# ---- 4: undo Agent Window localization ----
def f4():
    close_cursor()
    print("\n>>> 取消 Agent Window 汉化")
    run_glass("restore")
    print("已恢复原版界面字符串")
    pause()

# ---- 5: disable Agent Window feature ----
def f5():
    close_cursor()
    print("\n>>> 关闭 Agent Window 功能")
    t=open(MAIN_JS,encoding="utf-8").read()
    bak=MAIN_JS+".orig-grokzh"
    if not os.path.exists(bak): shutil.copy2(MAIN_JS,bak)
    changed=False
    if KILL_MARKER not in t and KILL_ORIG in t:
        t=t.replace(KILL_ORIG,KILL_MARKER,1); changed=True
    if OPEN_OFF not in t and OPEN_FULL in t:
        t=t.replace(OPEN_FULL,OPEN_OFF,1); changed=True
    if changed:
        open(MAIN_JS,"w",encoding="utf-8").write(t)
        print("已关闭：molten 不再启动，内置 Agents Window 不再自动打开")
    else:
        print("Agent Window 功能已处于关闭状态")
    try: d=json.load(open(SETTINGS,encoding="utf-8"))
    except Exception: d={}
    d["workbench.agentsWindowButton.enabled"]=False
    json.dump(d,open(SETTINGS,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    print("标题栏按钮已隐藏（workbench.agentsWindowButton.enabled=false）")
    pause()

# ---- 6: restore Agent Window feature ----
def f6():
    close_cursor()
    print("\n>>> 恢复 Agent Window 功能")
    bak=MAIN_JS+".orig-grokzh"
    if os.path.exists(bak):
        shutil.copy2(bak,MAIN_JS); print("main.js 已恢复原版")
    else:
        t=open(MAIN_JS,encoding="utf-8").read()
        if KILL_MARKER in t: t=t.replace(KILL_MARKER,KILL_ORIG,1)
        if OPEN_OFF in t: t=t.replace(OPEN_OFF,OPEN_FULL,1)
        open(MAIN_JS,"w",encoding="utf-8").write(t)
        print("已还原补丁")
    try: d=json.load(open(SETTINGS,encoding="utf-8"))
    except Exception: d={}
    d.pop("workbench.agentsWindowButton.enabled",None)
    json.dump(d,open(SETTINGS,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    print("标题栏按钮恢复默认")
    pause()

# ---- 7: status ----
def f7():
    show_status()

MENU=[
 ("1","汉化 IDE Window",f1),
 ("2","取消 IDE Window 汉化",f2),
 ("3","汉化 Agent Window",f3),
 ("4","取消 Agent Window 汉化",f4),
 ("5","关闭 Agent Window 功能",f5),
 ("6","恢复 Agent Window 功能",f6),
 ("7","检查当前状态",f7),
 ("8","退出",None),
]

def main():
    while True:
        print("\n====== Grok Build 中文工具箱 ======")
        for key,label,_ in MENU:
            print(f" {key}. {label}")
        try:
            c=input("选择: ").strip().lower()
        except (EOFError,KeyboardInterrupt):
            print("\n退出"); break
        if c=="8" or c=="q":
            print("退出"); break
        fn=None
        for key,label,f in MENU:
            if c==key: fn=f; break
        if fn is None:
            print("无效输入"); continue
        try:
            fn()
        except KeyboardInterrupt:
            print("已取消")
        except Exception as e:
            print("ERROR:",e); pause()
if __name__=="__main__":
    main()
