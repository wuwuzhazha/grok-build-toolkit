import json,re
def dec(x): return re.sub(r"\\u([0-9a-fA-F]{4})",lambda m: chr(int(m.group(1),16)),x)
for path in [r"D:\Grok Build\resources\app\out\vs\workbench\workbench.desktop.main.js",r"D:\Grok Build\resources\app\out\vs\workbench\workbench.glass.main.js"]:
    s=open(path,encoding="utf-8").read(); d=dec(s)
    for probe in ["重置\u201c不再提示\u201d对话框","搜索设置","Grok Build 设置"]:
        print(path.split("\\")[-1],probe,d.count(probe))
