import json,os
def jsesc(s):
    out=[]
    for ch in s:
        o=ord(ch)
        if ch=='"': out.append('\\"')
        elif ch=='\\': out.append('\\\\')
        elif o<0x20 or o>0x7e: out.append('\\u%04x'%o)
        else: out.append(ch)
    return ''.join(out)
wb=r"D:\Grok Build\resources\app\out\vs\workbench"
merged=json.load(open("src/glass-merged4.json",encoding="utf-8"))
for fn in ["workbench.glass.main.js"]:
    orig=os.path.join(wb,fn)+".orig-grokzh"
    print("glass orig exists:",os.path.exists(orig), os.path.getsize(orig) if os.path.exists(orig) else 0)
    for path in [orig, os.path.join(wb,fn)]:
        if not os.path.exists(path): continue
        src=open(path,encoding="utf-8").read()
        print(os.path.basename(path),"len:",len(src),"New chat:",src.count('"'+jsesc("New chat")+'"'),"Recents:",src.count('"'+jsesc("Recents")+'"'),"Manage:",src.count('"'+jsesc("Manage your account and billing")+'"'))
        print("  has zh already:", src.count(jsesc("智能体"))>0)
# true original counts for reference
t=open(r"C:\Users\wht01\Documents\Codex\2026-12-08\new-chat-2\work\backup\workbench.glass.main.js.orig",encoding="utf-8").read()
print("TRUE orig len:",len(t),"New chat:",t.count('"'+jsesc("New chat")+'"'),"Manage:",t.count('"'+jsesc("Manage your account and billing")+'"'))
