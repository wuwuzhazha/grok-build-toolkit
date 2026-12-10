#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Grok Build zh suite — interactive terminal launcher (does not exit until user chooses quit)."""
import os,sys,subprocess,shutil,json,hashlib,base64,time

HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE) if os.path.basename(HERE)=="scripts" else HERE
SRC=os.path.join(ROOT,"src")
APP=os.environ.get("GROK_BUILD_APP", r"D:\Grok Build\resources\app")
USER_DATA=os.environ.get("CURSOR_USER_DATA", os.path.expandvars(r"%APPDATA%\Cursor"))
SETTINGS=os.path.join(USER_DATA,"User","settings.json")

def pause():
    input("\n按回车返回主菜单...")

def sh(args):
    print("+"," ".join(args))
    return subprocess.call(args)

def status():
    print("\n--- 状态 ---")
    import sqlite3
    wb=os.path.join(APP,"out","vs","workbench")
    for fn in ["workbench.desktop.main.js","workbench.glass.main.js","main.js"]:
        p=os.path.join(APP,"out",fn) if fn=="main.js" else os.path.join(wb,fn)
        if os.path.exists(p):
            data=open(p,"rb").read()
            patched = data.count("智能体".encode("utf-8"))>0 or data.count("\\u667a\\u80fd".encode())>0 or "toolkit" in open(p,encoding="utf-8",errors="ignore").read()[:200000]
            print(f" {fn}: exists size={len(data)}")
    try:
        d=json.load(open(SETTINGS,encoding="utf-8"))
        print(" settings keys:",sorted(d.keys()))
        print(" agentsWindowButton.enabled:",d.get("workbench.agentsWindowButton.enabled"))
        print(" update.mode:",d.get("update.mode"))
    except Exception as e:
        print(" settings unreadable:",e)
    ms=os.path.join(os.path.expanduser("~"),".cursor","extensions")
    try:
        packs=[x for x in os.listdir(ms) if "language-pack-zh-hans" in x]
        print(" zh-hans packs:",packs)
    except Exception as e:
        print(" extensions unreadable:",e)
    pause()

def apply_pack():
    print("\n>>> 合并/写入语言包（Cursor 专有词条 + 术语统一）")
    if sh([sys.executable,os.path.join(ROOT,"scripts","apply_pack.py"),SRC,"--apply"])==0:
        print("语言包合并完成")
    pause()

def apply_glass():
    print("\n>>> 汉化 IDE Window 硬编码界面（设置页、侧栏等，不经 molten）")
    if sh([sys.executable,os.path.join(ROOT,"scripts","apply_glass.py"),SRC,"--apply"])==0:
        print("glass/desktop 补丁完成，完整性校验已同步")
    pause()

def localize_settings_ui():
    print("\n>>> 汉化设置界面（标题/侧栏/搜索框/账户等，不经 molten）")
    apply_glass()

def localize_agent_window():
    print("\n>>> 汉化 Agent Window 界面（molten 不走 molten 自带中文：本项作用于内置 glass/agent 界面）")
    apply_glass()

def toggle_agents_button():
    try:
        d=json.load(open(SETTINGS,encoding="utf-8"))
    except Exception:
        d={}
    cur=d.get("workbench.agentsWindowButton.enabled",True)
    d["workbench.agentsWindowButton.enabled"]=not cur
    json.dump(d,open(SETTINGS,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    print(f"\n标题栏 Agents Window 按钮: {cur} -> {not cur}")
    print("提示：重启 Cursor 后生效")
    pause()

def kill_main_patch():
    p=os.path.join(APP,"out","main.js")
    s=open(p,encoding="utf-8").read()
    marker='const r=t==="molten";return{requestedMode:"glass",decidedBy:"override",setting:null}'
    orig='const r=t==="molten";return e.openBeta&&r?{requestedMode:"molten",decidedBy:e.gate?"gate":"override",setting:e.gate?null:{kind:"beta",beta:r}}:{requestedMode:n,decidedBy:"gate",setting:e.openBeta&&!e.gate?{kind:"beta",beta:!1}:null}'
    bak=p+".orig-grokzh"
    if marker in s:
        print("已是“禁 molten、启用内置界面”状态")
    elif orig in s:
        if not os.path.exists(bak): shutil.copy2(p,bak)
        s=s.replace(orig,marker,1)
        open(p,"w",encoding="utf-8").write(s)
        print("已禁用 molten：今后启动直接进入内置 glass/IDE 界面（不经 molten）")
        print("注意：这是 main.js 修改，不受完整性校验影响；Grok Build 升级后需重跑")
    else:
        print("未找到 molten 判定代码，可能已被修改；请先用回退恢复 main.js 再试")
    pause()

def toggle_window_shortcut():
    p=os.path.join(APP,"out","main.js")
    s=open(p,encoding="utf-8").read()
    full='openOrFocusAgentsWindow(e){return _Et(e,this.environmentMainService.args,{open:this.openAgentsWindow},this.hostedAgentsWindowMainService)}'
    off='openOrFocusAgentsWindow(e){return void 0}'
    bak=p+".orig-grokzh"
    if off in s:
        s=s.replace(off,full,1)
        open(p,"w",encoding="utf-8").write(s)
        print("已恢复内置 Agents Window 打开能力")
    elif full in s:
        if not os.path.exists(bak): shutil.copy2(p,bak)
        s=s.replace(full,off,1)
        open(p,"w",encoding="utf-8").write(s)
        print("已禁用内置 Agents Window 的自动打开（实验项）")
        print("注意：启动 UX 仍可能保留 Agents Window 窗口类型；这是实验功能，遇异常请执行 8 一键回退")
    else:
        print("未找到目标代码；先执行 8 一键回退再试")
    pause()

def restore_main_patch():
    p=os.path.join(APP,"out","main.js")
    bak=p+".orig-grokzh"
    if os.path.exists(bak):
        shutil.copy2(bak,p)
        print("main.js 已从备份恢复原版（molten 将恢复默认行为）")
    else:
        print("未找到备份，可能从未打过补丁")
    pause()

def rollback():
    print("\n>>> 一键回退（恢复原版的语言包/workbench/product.json/main.js，清理缓存）")
    ps=os.path.join(ROOT,"uninstall.ps1")
    sh(["powershell","-NoProfile","-ExecutionPolicy","Bypass","-File",ps,"-NoRestart"])
    pause()

def restart_cursor():
    exe=os.path.join(os.path.dirname(os.path.dirname(APP)),"Cursor.exe")
    if os.path.exists(exe):
        print("重启 Cursor...")
        subprocess.call(["taskkill","/IM","Cursor.exe"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        time.sleep(3)
        subprocess.Popen([exe],creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess,"CREATE_NO_WINDOW") else 0)
        print("已启动")
    else:
        print("未找到 Cursor.exe")
    pause()

MENU=[
 ("1","汉化设置界面（不经 molten）",localize_settings_ui),
 ("2","汉化 Agent Window 界面（不经 molten）",localize_agent_window),
 ("3","汉化 IDE Window 全部硬编码界面",apply_glass),
 ("4","合并/写入语言包（Cursor 专有词条）",apply_pack),
 ("5","去除 molten（启动不再进 molten，改走内置界面）",kill_main_patch),
 ("6","恢复 molten（还原 main.js）",restore_main_patch),
 ("6b","实验：禁止内置 Agents Window 自动打开/恢复",toggle_window_shortcut),
 ("7","切换标题栏 Agents Window 按钮显隐",toggle_agents_button),
 ("8","一键回退（恢复原版，清理缓存）",rollback),
 ("9","重启 Cursor",restart_cursor),
 ("s","查看当前状态",status),
 ("q","退出",None),
]

def main():
    while True:
        print("\n====== Grok Build 中文工具箱 ======")
        for key,label,_ in MENU:
            print(f" {key}. {label}")
        try:
            c=input("选择: ").strip().lower()
        except (EOFError,KeyboardInterrupt):
            print("\n退出")
            break
        if c=="q":
            print("退出")
            break
        for key,label,fn in MENU:
            if c==key and fn:
                try:
                    fn()
                except KeyboardInterrupt:
                    print("已取消")
                except Exception as e:
                    print("ERROR:",e)
                break
        else:
            print("无效输入")
if __name__=="__main__":
    main()
