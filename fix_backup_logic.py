import re
p=open("scripts/apply_glass.py",encoding="utf-8").read()
old='''def patch_file(path, merged):
    orig=path+".orig-grokzh"
    if os.path.exists(orig):
        src=open(orig,encoding="utf-8").read()
    else:
        src=open(path,encoding="utf-8").read()
        shutil.copy2(path,orig)'''
new='''CJK_MARKER="\\\\u667a\\\\u80fd"  # escaped \\\\\\\\u667a\\\\u80fd (智) presence implies patched
def looks_original(text):
    # original files contain no \\\\\\\\u667a\\\\u80fd\\\\u4f53 (智能体) escapes
    return "\\\\u667a\\\\u80fd\\\\u4f53" not in text and "\\\\u65b0\\\\u5efa\\\\u804a\\\\u5929" not in text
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
        raise SystemExit(f"ERROR: {path} 看起来已被补丁过，且没有可用的原始备份。请先运行 uninstall.ps1 或手动恢复原版后再试。")'''
assert old in p, "patch_file anchor not found"
p=p.replace(old,new)
open("scripts/apply_glass.py","w",encoding="utf-8").write(p)
print("apply_glass.py updated")
