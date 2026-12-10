import json,re,os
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
merged=json.load(open("src/glass-merged4.json",encoding="utf-8"))
wb=r"D:\Grok Build\resources\app\out\vs\workbench"
for fn in ["workbench.desktop.main.js"]:
    orig=os.path.join(wb,fn)+".orig-grokzh"
    print("orig exists:",os.path.exists(orig), os.path.getsize(orig) if os.path.exists(orig) else 0)
    if os.path.exists(orig):
        src=open(orig,encoding="utf-8").read()
    else:
        src=open(os.path.join(wb,fn),encoding="utf-8").read()
    for k in ["New chat","Recents","Manage your account and billing","Plan & Usage"]:
        pat='"'+jsesc(k)+'"'
        print(k,"count:",src.count(pat),"esc:",repr(jsesc(k))[:60])
# verify orig is really original (should have NO chinese escapes)
if os.path.exists(orig):
    head=src[:400]
    print("orig len:",len(src),"cjk-esc count:",src.count("\\u4e"),"New chat count:",src.count('"New chat"'))
