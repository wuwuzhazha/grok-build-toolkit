p=open("scripts/apply_glass.py",encoding="utf-8").read()
old='''            tmp=p+".tmp-grokzh"
            open(tmp,"w",encoding="utf-8",newline="").write(out)
            r=subprocess.run(["node","--check",tmp],capture_output=True)
            if r.returncode!=0:
                print(f"ERROR syntax check failed for {fn}; NOT installed"); return 2
            os.replace(tmp,p)
            print(f"OK {fn}: replacements={total}")'''
new='''            tmp=p+".grokzh-check.js"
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
            print(f"OK {fn}: replacements={total}")'''
assert old in p, "anchor missing"
p=p.replace(old,new)
open("scripts/apply_glass.py","w",encoding="utf-8").write(p)
print("fixed")
