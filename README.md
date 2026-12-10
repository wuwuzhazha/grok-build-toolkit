# Grok Build IDE 中文套件（zh suite）

一套面向 **Grok Build IDE（Cursor 内核）3.33.x** 的本地中文化与界面定制工具。核心交付是一个**不会自动退出的终端菜单**：执行完任何功能后回到菜单，直到你明确选择 `q` 退出。

> 与 [`wuwuzhazha/grok-build-ide-zh-hans`](https://github.com/wuwuzhazha/grok-build-ide-zh-hans) 独立：那边是 fork 的微软语言包与 Open VSX 扩展；本仓库负责落地补丁、界面行为与回滚。

## 一键启动
```powershell
python grok-zh-tui.py
```
或双击 `grok-zh-tui.cmd` / `grok-zh-tui.bat`。

## 菜单功能
### 功能一览
| 键 | 功能 |
|---|---|
| 1 | 汉化 IDE Window（安装语言包 + 执行 IDE 界面汉化脚本） |
| 2 | 取消 IDE Window 汉化 |
| 3 | 汉化 Agent Window（不经 molten） |
| 4 | 取消 Agent Window 汉化 |
| 5 | 关闭 Agent Window 功能 |
| 6 | 恢复 Agent Window 功能 |
| 7 | 检查当前状态 |
| 8 | 退出 |

菜单 1 对应的语言包即 Open VSX `wuwuzhazha.vscode-language-pack-zh-hans@1.148.1`（源自 `grok-build-ide-zh-hans`，MIT/EPL-ui-1.0），安装后由脚本合并 Grok 专有词条并执行 IDE 界面汉化；同理菜单 2 一并去除。
菜单 3/4 通过内置玻璃界面硬编码补丁实现，未使用 molten 自带 zh bundle，去 molten 后 Agent 走经典本地回路，BYOK 可用。菜单 5 组合禁用 molten 托管、内置 Agents Window 自动打开与标题栏按钮；菜单 6 一键还原。

## 说明
- “不经 molten”：Agent Window 中文全部来自对 `workbench.desktop.main.js` / `workbench.glass.main.js` 的受控硬编码替换，不使用 `molten/dist/renderer/assets/zh-CN.gen-*.js`。molten 的 agent 后端与 BYOK 链路不同；去除 molten 后 Agent 走经典本地 agent loop，BYOK 模型可正常使用。
- “去除 molten”（菜单 5）通过 `main.js` 把 Agents Window 模式固定为内置界面。molten 不再启动。`main.js` 不参与完整性校验，不触发“安装损坏”警告；但升级 Grok Build 后要重新执行。
- 完整性校验：补丁会用 VS Code 运行时格式更新 `product.json` 的 `checksums`（SHA256 base64、去掉末尾 `=` 填充），不弹“安装疑似已损坏”。
- 当前限制：把“启动即经典 IDE 空窗”作为严格意义的“彻底删除 Agents Window”仍在实验；现状是 molten 关闭后默认进入内置 glass 界面（Agent UX 可被按钮关闭）。需要更彻底的去除欢迎随时提 issue。

## 前置要求
- Windows + Grok Build 3.33.x（已在 3.33.23 验证）
- `python` 3.8+ 与 `node` 在 PATH

## 许可
MIT。微软 zh-hans 语言包内容遵循上游 MIT License（Copyright (c) Microsoft Corporation）。本仓库的翻译映射仅供本地化用途。

