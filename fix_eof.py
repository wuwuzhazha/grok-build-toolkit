p=open("grok-zh-tui.py",encoding="utf-8").read()
p=p.replace('        c=input("选择: ").strip().lower()','        try:\n            c=input("选择: ").strip().lower()\n        except (EOFError,KeyboardInterrupt):\n            print("\\n退出")\n            break')
open("grok-zh-tui.py","w",encoding="utf-8").write(p)
print("eof fixed")
