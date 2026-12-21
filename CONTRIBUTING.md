# 贡献指南

欢迎参与 GitHub 中文化插件（离线版）！修 bug、调词库、改 UI，都欢迎。错字和文档修正直接提 PR，不用先开 issue。

## 本地跑起来

- 安装 Tampermonkey 扩展：https://www.tampermonkey.net/
- 点开 GitHub中文化-离线版.user.js（Tampermonkey 会自动弹出安装页）
- 访问 GitHub，界面即中文化

## 改代码的规矩

- 整个项目就是一个 .user.js 文件，改动直接在文件里做
- 词库（DICT 数组）在文件顶部，改词条只动这个数组
- UI 文案在文件底部的 GM_registerMenuCommand 区域
- 不要动 @grant / @match / @version 等元数据行，除非确实需要
- 保持 GPL-3.0 声明与原作者版权声明不变

## 提 PR 前自检

- PR 描述说清楚改了什么、为什么改
- 本地装一次确认脚本能正常加载、菜单开关可用
- 如果改了词库，确认没有引入重复 key
- 中文或英文均可

## 报 bug

提 issue 时附上：Tampermonkey 版本、浏览器版本、GitHub 页面截图或 console 报错。
