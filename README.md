# GitHub 中文化插件 · 离线版

![效果图](screenshot.png)

中文化 GitHub 界面的油猴（Tampermonkey）用户脚本 **离线内化版**：词库已完整内置到脚本里，安装后**无需再联网加载远程词库**。

- 原作者：楼教主（http://www.52cik.com/）、沙漠之子（https://maboloshi.github.io/Blog）
- 本版本：2026 离线内化改造
- 许可证：**GPL-3.0**（与原版一致，见 [LICENSE](LICENSE)）

## 特性

- **离线内化**：原脚本的 `@require` 远程词库已改为完整内联，彻底摆脱 greasyfork.org 依赖，无网也能正常翻译。
- **词库扩充**：v1.3.0 起从 setube/github-chinese（MIT）提取 21443 条简体中文译文，页面覆盖 228 → 230。
- **零外发**：v1.3.2 起脚本不含任何网络请求——没有 `GM_xmlhttpRequest`，也没有 `@connect` 域名授权，「离线」从约定变成结构保证。
- **自动加载**：「加载更多」按钮接近视口时自动点击（默认关闭，需要时在菜单开启）。
- **关闭自动更新**：已移除 `@updateURL` / `@downloadURL`，避免油猴自动更新把内化改造覆盖回远程版。
- 版权声明与 GPL-3.0 许可证依原样保留。

**English**: An offline-localized Tampermonkey userscript that translates the GitHub interface into Chinese — the full dictionary is inlined in the script, so it works completely without network access. Based on the original by 沙漠之子 (maboloshi) & 楼教主 (52cik), GPL-3.0.

## 安装

**一键安装**：安装 [Tampermonkey](https://www.tampermonkey.net/) 扩展后，点开 [`GitHub中文化-离线版.user.js`](https://raw.githubusercontent.com/Eruditi/github-chinese-offline/main/GitHub%E4%B8%AD%E6%96%87%E5%8C%96-%E7%A6%BB%E7%BA%BF%E7%89%88.user.js)，Tampermonkey 会自动弹出安装页，确认即可。

**手动安装**：下载本仓库的 [`GitHub中文化-离线版.user.js`](https://raw.githubusercontent.com/Eruditi/github-chinese-offline/main/GitHub%E4%B8%AD%E6%96%87%E5%8C%96-%E7%A6%BB%E7%BA%BF%E7%89%88.user.js)，打开 Tampermonkey 面板 → 「添加新脚本」→ 粘贴整段内容 → 保存。

安装后访问 GitHub，界面即中文化。

## 菜单开关

油猴菜单（Tampermonkey 图标 → 本脚本）里有两项：

- **开启/关闭正则功能**：关掉后只做静态词条替换，不跑正则规则（排错用）。
- **开启/关闭自动加载**：默认关闭。「加载更多」按钮接近视口时自动点击。

## 隐私

本脚本不发起任何外部网络请求，不上报任何数据。

v1.3.2 已删除原先唯一的外发路径（第三方在线翻译按钮），并移除对应的网络请求与域名授权——现在就算想外发也没有这个能力。

## 版本

- `v1.3.2-2026-12-22`：删除第三方在线翻译（仓库简介「翻译」按钮）。该功能会把简介发往讯飞，与离线定位冲突，实用性也有限；连带移除 `GM_xmlhttpRequest` 与 `@connect` 授权，脚本已无任何网络请求。
- `v1.3.1-2026-12-22`：精简增强功能——实测新标签页打开与图片预览对中文化定位无增益（前者误开标签页、后者预览层遮挡），且额外代码带来 bug 面（v1.3.0 曾因变量作用域写崩 init 导致翻译全失效）。两项已删除，只保留自动加载，并改为默认关闭。
- `v1.3.0-2026-12-21`：词库从 setube/github-chinese（MIT）扩充 21443 条、2 个新页面；新增新标签页打开、自动加载、图片预览三项增强功能（默认开启，菜单可关）。
- `v1.2.1-2026-12-16`：词库同步上游最新版（gh-pages 2026-12-15），新增 **3662 条词条、9 个页面**（仓库设置、组织设置、举报内容、issue 类型/字段等），补上此前漏翻的界面文案；同时保留本改造自带的页标题翻译。
- `v1.2.0-2026-12-16`：第三方在线翻译改为默认关闭（菜单可开）；清理词库中 191 条被后写覆盖的死条目（零行为变更）；新增自检脚本与 CI。
- `v1.1.1-2026-12-04`：移除抢设 `lang` / `translate=no` 屏蔽浏览器翻译弹窗的行为。
- `v1.1.0`：修复登录态判页失败导致仓库专属词条全漏（URL 路径兜底 + 全库静态索引）。

完整变更见 [CHANGELOG.md](CHANGELOG.md)。

## 开发自检

改完脚本本地跑一遍：

```bash
python scripts/check_userscript.py          # 只报告
python scripts/check_userscript.py --strict # 有问题即退出码 1（CI 用）
```

检查项：`node --check` 语法、`@grant` 与代码里实际用到的 `GM_*` 是否对应、`@connect` 与实际请求域名是否一致、`@version` 与 README 版本号是否一致、词库同层重复 key（标量：值相同=冗余 / 值不同=后写覆盖前写，前者失效；值是对象或数组：若确属同层，后一块整块覆盖前一块，只提示人工核对、不建议删除）。

脚本自身有回归测试：`python -m unittest discover -s tests`。

## 版权与许可

本项目基于沙漠之子、楼教主的 GitHub 中文化脚本改造，遵循 **GPL-3.0** 许可证开源。原作者版权声明依原样保留。
