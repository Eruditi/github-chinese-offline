# GitHub 中文化插件 · 离线版

![效果图](screenshot.png)

中文化 GitHub 界面的油猴（Tampermonkey）用户脚本 **离线内化版**：词库已完整内置到脚本里，安装后**无需再联网加载远程词库**。

- 原作者：楼教主（http://www.52cik.com/）、沙漠之子（https://maboloshi.github.io/Blog）
- 本版本：2026 离线内化改造
- 许可证：**GPL-3.0**（与原版一致，见 [LICENSE](LICENSE)）

## 特性

- **离线内化**：原脚本的 `@require` 远程词库已改为完整内联，彻底摆脱 greasyfork.org 依赖，无网也能正常翻译。
- **关闭自动更新**：已移除 `@updateURL` / `@downloadURL`，避免油猴自动更新把内化改造覆盖回远程版。
- 版权声明与 GPL-3.0 许可证依原样保留。

**English**: An offline-localized Tampermonkey userscript that translates the GitHub interface into Chinese — the full dictionary is inlined in the script, so it works completely without network access. Based on the original by 沙漠之子 (maboloshi) & 楼教主 (52cik), GPL-3.0.

## 安装

**一键安装**：安装 [Tampermonkey](https://www.tampermonkey.net/) 扩展后，点开 [`GitHub中文化-离线版.user.js`](GitHub中文化-离线版.user.js)，Tampermonkey 会自动弹出安装页，确认即可。

**手动安装**：下载本仓库的 [`GitHub中文化-离线版.user.js`](GitHub中文化-离线版.user.js)，打开 Tampermonkey 面板 → 「添加新脚本」→ 粘贴整段内容 → 保存。

安装后访问 GitHub，界面即中文化。

## 版本

- `v1.1.1-2026-12-04`：离线内化版当前版本。
- `v1.1.0`：修复登录态判页失败导致仓库专属词条全漏（URL 路径兜底 + 全库静态索引）。

## 版权与许可

本项目基于沙漠之子、楼教主的 GitHub 中文化脚本改造，遵循 **GPL-3.0** 许可证开源。原作者版权声明依原样保留。
