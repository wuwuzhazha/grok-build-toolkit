import subprocess,sys
p=subprocess.run([sys.executable,"grok-zh-tui.py"],input="s\nq\n",capture_output=True,text=True,timeout=60)
print("rc:",p.returncode)
print(p.stdout[-2500:])
print("stderr:",p.stderr[-300:] if p.stderr else "")
