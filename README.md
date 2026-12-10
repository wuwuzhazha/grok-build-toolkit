# Grok Build IDE 一键中文化工具（zh-hans）

一键把 **Grok Build IDE（Cursor 内核）3.33.x** 界面完整汉化：不仅覆盖 VS Code 内核语言包，还处理 Cursor 私有玻璃（glass/desktop）硬编码 UI 与设置页标题，并同步更新完整性校验，避免“安装疑似已损坏”警告。

> 与语言包仓库 [`wuwuzhazha/grok-build-ide-zh-hans`](https://github.com/wuwuzhazha/grok-build-ide-zh-hans) 独立：那边提供基础语言包与 Open VSX 扩展；本仓库负责 IDE 特有文案的落地补丁。

## 覆盖内容
- `agent=智能体`、`Subagent=子智能体`、`Cloud agents=云端智能体`、`chat=对话`、`repository=仓库`、`tab=标签页`、`workspace=工作区`、`worker=工作进程`、`credits=额度`、`badge=徽章`
- Cursor 专名保留英文（Cursor/Cursor Automation/Cursor Tab 不再误译为“光标”）；仅编辑器光标译“光标”；网络代理语境保留“代理”
- 机翻错译修复：客服人员→智能体、水合→填充、药丸→胶囊、锁屏提醒→计数徽章、分叉→派生、选项卡→标签页
- 设置页标题：`Grok Build Settings` → `Grok Build 设置`

## 使用方法
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File install.ps1
```
可选参数：
- `-GrokBuildApp "D:\Grok Build\resources\app"`  指定安装目录（默认如上）
- `-NoRestart`  不自动重启 Cursor
- `-DryRun`     只演练不写文件

卸载回滚：
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File uninstall.ps1
```
回滚通过备份恢复：`* .bak-grokzh / *.orig-grokzh / product.json.bak-grokzh / languagepacks.json.bak-grokzh`。

## 前置要求
- Windows + Grok Build 3.33.x（已在 3.33.23 验证）
- `python` 3.8+ 与 `node`（用于补丁后语法校验）在 PATH

## 原理
1. 读取安装目录 `out/nls.keys.json` + `nls.messages.json`，把 `src/translated6.json` + `src/pack-todo2.json` 的译文按版本对齐合并进系统 zh-hans 语言包，刷新 `languagepacks.json` 哈希并清空 NLS 缓存。
2. 用 `src/glass-merged4.json` 对 `workbench.desktop.main.js` / `workbench.glass.main.js` 做受控字符串替换（仅命中完整字面量，不碰代码标识符），并把 `${vi(xi)} Settings` 改为 `${vi(xi)} 设置`。
3. 按 VS Code 运行时格式更新 `product.json` 的 `checksums`（SHA256 base64、去掉末尾 `=` 填充），保持完整性校验通过。

## 许可与版权
- 脚本与数据文件以 MIT License 发布。
- 微软 zh-hans 语言包内容遵循其上游 MIT License（Copyright (c) Microsoft Corporation）。
- 本工具只在本机修改你自己的安装，不包含 Grok Build 的任何二进制；`src/` 中的翻译映射含对应用内英文 UI 文案的引用（用于定位替换），仅供本地化用途。
- Grok Build 升级后请重跑 `install.ps1`（译键按安装版本的 nls 数据对齐，字符串映射本身不依赖版本号）。
