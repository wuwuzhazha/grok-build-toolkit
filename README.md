# Grok Build IDE 中文套件（zh suite）

一套面向 **Grok Build IDE（Cursor 内核）3.33.x** 的本地中文化与界面定制工具。核心交付是一个**不会自动退出的终端菜单**：执行完任何功能后回到菜单，直到你明确选择 `q` 退出。

> 与 [`wuwuzhazha/grok-build-ide-zh-hans`](https://github.com/wuwuzhazha/grok-build-ide-zh-hans) 独立：那边是 fork 的微软语言包与 Open VSX 扩展；本仓库负责落地补丁、界面行为与回滚。

## 一键启动
```powershell
python grok-zh-tui.py
```
或双击 `grok-zh-tui.cmd` / `grok-zh-tui.bat`。

## 菜单功能
| 键 | 功能 |
|---|---|
| 1 | 汉化设置界面（不经 molten） |
| 2 | 汉化 Agent Window 界面（不经 molten 自带中文） |
| 3 | 汉化 IDE Window 全部硬编码界面 |
| 4 | 合并/写入语言包（Cursor 专有词条） |
| 5 | 去除 molten（启动不再进 molten，改走内置界面） |
| 6 | 恢复 molten（还原 main.js） |
| 7 | 切换标题栏 Agents Window 按钮显隐 |
| 8 | 一键回退（恢复原版，清理缓存） |
| 9 | 重启 Cursor |
| s | 查看当前状态 |
| q | 退出 |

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
