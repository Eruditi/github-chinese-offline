# 更新日志

本项目的版本记录。版本号与脚本头 `@version` 保持一致，格式 `主版本.次版本.修订号-日期`。

## v1.3.2-2026-12-22

### 删除第三方在线翻译

仓库简介旁那个「翻译」按钮是把简介文本 POST 到讯飞听见取译文——跟「离线、零外发」的定位天生冲突，实际用处也有限（GitHub 仓库简介多数是英文专有名词，机翻反而看不懂）。整块删除：

- 删 `transDesc`（注入按钮 + 点击处理）与 `translateDescText`（发请求）两个函数
- 删 `enable_OnlineTranslate` 开关、菜单项、三处调用点（URL 变化回调、mutation 回调、init 兜底轮询）
- 删 `REPOSITORY_DESC_SELECTOR`（只服务上述按钮，删后无引用）
- 删 `@grant GM_xmlhttpRequest` 与 `@connect www.iflyrec.com`

**效果**：脚本已不含任何网络请求，「离线版」从「默认不外发」升级为「结构上无法外发」——就算想外发，也没有请求能力和授权。

## v1.3.1-2026-12-22

### 精简增强功能

v1.3.0 的三项增强功能实测下来对新标签页打开、图片预览都没用，反而干扰：

- **新标签页打开**：GitHub 站内导航本身是 SPA，强行开新标签页只会越点标签越多、误触还烦。
- **图片预览**：GitHub 图片点开就是原图，中键/新标签页看图是习惯，全屏 overlay 纯属画蛇添足。
- 这两项额外代码还带来 bug 面：v1.3.0 曾因 `enable_NewTab` 等变量声明在 `registerMenuCommand()` 内部、`init()` 访问不到，ReferenceError 直接写崩 init，导致整页翻译失效（PR #25 修复）。

**变更**：删除新标签页打开、图片预览两项（含 `GM_addStyle` 授权），只保留自动加载，并改为默认关闭、需要时在菜单开启。

## v1.3.0-2026-12-21

### 词库扩充（来源 setube/github-chinese，MIT）

从 `setube/github-chinese`（MIT 许可）提取简体中文词库的 `static` 键值对，合并进内联词库：

- 新增 **21443 条**译文，覆盖 12 个已有页面 + 2 个新建页面（`code`、`repository/public`）
- 页面覆盖从 228 扩展到 230 个页面类型
- 重复 key 643 条（值相同冗余 + 值不同后写覆盖），自检脚本 `--strict` 通过
- setube 的 `regexp` 正则规则和动态函数未搬运——自有脚本已有自己的正则层，搬运会冲突

### 新增增强功能（灵感来自 setube/github-chinese）

三项增强功能，默认开启，可在油猴菜单逐项关闭：

1. **新标签页打开**：站外链接（github.com 域名除外）改在新标签页打开
2. **自动加载**：「加载更多」按钮接近视口时自动点击（IntersectionObserver + MutationObserver）
3. **图片预览**：单击正文图片弹出全屏预览层，点击关闭

三项功能均通过 `GM_getValue`/`GM_setValue` 持久化开关状态，`GM_addStyle` 注入预览层 CSS。

### 开发

- 新增 `GM_addStyle` 到 `@grant` 列表
- 自检脚本 `--strict` 通过（exit 0）

## v1.2.1-2026-12-16

### 词库同步上游

内联词库此前是上游某个时点的快照，上游一直在加词条，所以界面文案存在系统性漏翻。本次把内联词库整块换成上游 `maboloshi/github-chinese` 最新版（`gh-pages` 分支，2026-12-15）：

- 叶子条目 **70405 → 74052 条**，补上上游有而我们没有的 **3662 条**译文
- 新增 **9 个页面**：`repository/settings`（1098 条）、`orgs/settings`（1127 条）、`repository/reported_content`（246 条）、`settings/issue-fields`（97 条）、`settings/issue-types`（81 条）、`repository/issues-sidebar`、`orgs-settings-insights`、`orgs/settings/actions/rules`（及 insights）、`account/enterprises/new`
- 保留本改造独有的 `zh-CN/title` 页标题翻译（147 条，上游没有这个对象）
- 两边 `conf` 键完全一致，主逻辑依赖不变；页面对象集合是旧集合的超集（旧集合有的页面一个不少）

同步后同样做了死条目清理：删掉 189 条被后写覆盖的重复 key（149 条值相同冗余 + 40 条值不同死条目），删除前后用 node 实跑对比词库对象，**74960 个节点完全一致**，零行为变更。

## v1.2.0-2026-12-16

### 变更

- **第三方在线翻译改为默认关闭**。这个功能（仓库简介旁的「翻译」按钮）会把简介文本 POST 到 `www.iflyrec.com`（讯飞听见）取译文，与「离线版」的定位冲突：装好即用的情况下脚本不该有任何外发请求。现在默认关闭，需要时在油猴菜单里手动开启，菜单文案直接写明「开启后仓库简介会发到讯飞」。
- README 补「隐私」与「菜单开关」两节，把这个唯一的外发路径写明。

### 清理

- 删除词库中 **191 条被后写覆盖的死条目**：同一对象层级内 key 重复时 JS 只保留后写的那条，先写的永远不生效。其中 151 条是值完全相同的纯冗余，40 条是值不同的真死条目。删除前后用 node 实跑对比词库对象，**71262 个节点完全一致**，零行为变更。
- 剩下 3 组多行 `title` 重复项值相同、无影响，暂未动。

### 新增

- `scripts/check_userscript.py`：本地与 CI 共用的自检脚本，检查 `node --check` 语法、`@grant` 与代码实际用到的 `GM_*` 是否对应、`@connect` 与实际请求域名是否一致、`@version` 与 README 版本号是否一致、词库同层重复 key（区分「值相同=冗余」与「值不同=后写覆盖前写，前者失效」）。
- `.github/workflows/validate.yml`：push 与 PR 都跑上面的自检（`--strict`）。此前仓库里的两条工作流都依赖 Secrets，没配就静默跳过，等于没有 CI 校验脚本本身。

## v1.1.1-2026-12-04

- 移除 v1.1.1 早期版本抢设 `lang=zh-CN` 与 `translate=no` 的行为，不再屏蔽浏览器自带的翻译弹窗。

## v1.1.0

- 修复登录态判页失败导致仓库专属词条全漏：URL 路径兜底 + 全库静态索引。
