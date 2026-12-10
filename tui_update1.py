import re
p=open("grok-zh-tui.py",encoding="utf-8").read()
# add experimental window-disable shortcut toggle after kill_main_patch
anchor='def restore_main_patch():'
insert='''def toggle_window_shortcut():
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

def restore_main_patch():'''
assert anchor in p
p=p.replace(anchor,insert,1)
# insert menu item after key 5/6
p=p.replace(' ("6","恢复 molten（还原 main.js）",restore_main_patch),',' ("6","恢复 molten（还原 main.js）",restore_main_patch),\n ("6b","实验：禁止内置 Agents Window 自动打开/恢复",toggle_window_shortcut),')
open("grok-zh-tui.py","w",encoding="utf-8").write(p)
print("tui updated")
