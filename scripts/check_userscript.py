#!/usr/bin/env python3
"""油猴脚本自检：元数据一致性 + 词库结构 + 语法。

针对单文件内联词库的用户脚本。检查项：

1. 语法：`node --check`（无 node 时跳过并提示）
2. @grant 声明 与 代码里实际用到的 GM_* API 是否一一对应
3. @connect 声明 与 代码里实际请求的域名是否一致（离线版不应有外发请求）
4. @version 与 README 里写的版本号是否一致
5. 词库：同一对象层级内的重复 key（标量：值相同=冗余 / 值不同=冲突；值是对象或数组：
   若确属同层，后一块整块覆盖前一块，前块规则全失效——这种只提示人工核对，不判失败、
   也不建议删除，因为本脚本按括号栈判层级，正则密集时栈可能漂移、误报同层）

用法:
    python scripts/check_userscript.py            # 只报告
    python scripts/check_userscript.py --strict   # 有冲突/缺失即返回 1（CI 用）

退出码: 0 通过 / 1 发现问题 / 2 环境不满足
"""

import argparse
import io
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
META_RE = re.compile(r"^//\s*@(\w+)\s+(.*)$")


def find_userscript() -> Path:
    hits = sorted(ROOT.glob("*.user.js"))
    if not hits:
        sys.exit("找不到 *.user.js")
    return hits[0]


def split_meta(text: str):
    """拆出元数据块与正文；返回 (meta dict, body text, meta 块行数)。"""
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if l.strip().startswith("// ==UserScript==")), None)
    if start is None:
        sys.exit("找不到 // ==UserScript== 元数据块")
    end = next((i for i, l in enumerate(lines) if l.strip().startswith("// ==/UserScript==")), None)
    if end is None:
        sys.exit("元数据块没有结束标记 // ==/UserScript==")
    meta = {}
    for l in lines[start + 1:end]:
        m = META_RE.match(l.strip())
        if m:
            meta.setdefault(m.group(1), []).append(m.group(2).strip())
    body = "\n".join(lines[:start] + lines[end + 1:])
    return meta, body, end


def check_syntax(path: Path) -> list:
    node = shutil.which("node")
    if not node:
        return ["[跳过] 未安装 node，语法检查未执行"]
    r = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
    return [] if r.returncode == 0 else ["[失败] 语法错误: " + r.stderr.strip().split("\n")[0]]


def check_grant(meta: dict, body: str) -> list:
    """@grant 与代码实际用到的 GM_* API 必须一致。"""
    declared = set()
    for g in meta.get("grant", []):
        declared.add(g.strip())
    used = set(re.findall(r"\bGM_[A-Za-z]+", body))
    out = []
    for api in sorted(used - declared):
        out.append("[失败] 代码用了 %s，但元数据没写 @grant %s（Tampermonkey 下会直接报未定义）" % (api, api))
    for api in sorted(declared - used):
        if api.startswith("GM_"):
            out.append("[提示] 声明了 @grant %s 但代码里没用到，可删" % api)
    return out


def check_connect(meta: dict, body: str) -> list:
    """@connect 与代码里真正的请求域名必须一致。

    只认「真的发请求」的位置（GM_xmlhttpRequest 的 url、fetch/XHR 的字面量地址），
    不把词库/注释里出现的普通链接算进来——否则会把文档链接误判成外发请求。
    """
    declared = {d.strip() for d in meta.get("connect", []) if d.strip()}
    pat = (
        r"(?:url|href)\s*:\s*[\"'](https?://[^\"']+)[\"']"
        r"|(?:fetch|open)\s*\(\s*[\"'](?:GET|POST)?[\"']?\s*,?\s*[\"'](https?://[^\"']+)[\"']"
        r"|(?:fetch|open)\s*\(\s*[\"'](https?://[^\"']+)[\"']"
    )
    raw = []
    for m in re.finditer(pat, body):
        raw.extend([g for g in m.groups() if g])
    hosts = {re.sub(r"^https?://", "", u).split("/")[0] for u in raw}
    # 页面自身的域名不算外发请求
    self_hosts = set()
    for m in meta.get("match", []):
        mm = re.search(r"https?://([A-Za-z0-9.\-]+)/", m)
        if mm:
            self_hosts.add(mm.group(1))
    out = []
    for h in sorted(hosts - declared - self_hosts):
        out.append("[失败] 代码请求了 %s，但 @connect 没声明（会被油猴拦掉）" % h)
    for h in sorted(declared - hosts):
        out.append("[提示] 声明了 @connect %s 但代码里没有请求，可删" % h)
    return out


def check_version(meta: dict) -> list:
    ver = (meta.get("version") or [None])[0]
    if not ver:
        return ["[失败] 元数据缺 @version"]
    readme = ROOT / "README.md"
    if not readme.exists():
        return []
    text = io.open(readme, encoding="utf-8").read()
    if ver in text:
        return []
    found = re.findall(r"v?\d+\.\d+\.\d+(?:-\d{4}-\d{2}-\d{2})?", text)
    return ["[失败] @version=%s 与 README 里写的版本(%s)不一致" % (ver, ", ".join(sorted(set(found))) or "无")]


def check_dict(body: str) -> list:
    """词库结构：同一对象层级内的重复 key（值相同=冗余 / 值不同=冲突）、空译文。
    按 defineI18nPage 切分逐块检查——不同页面类型是独立对象，键不应跨块泄漏。"""
    seg = body[body.find("var I18N = {}") if "var I18N = {}" in body else 0:]
    cut = seg.find("(function (window, document")
    if cut > 0:
        seg = seg[:cut]
    out = []
    # Split by defineI18nPage — each block is an independent page type.
    # If no defineI18nPage found (e.g. test fixtures), process whole segment as one block.
    parts = re.split(r'defineI18nPage\(I18N\["zh-CN"\],\s*"[^"]+",\s*\(\)\s*=>\s*\(\{', seg)
    if len(parts) <= 1:
        parts = [seg]
    for block in parts[1:] if len(parts) > 1 else [parts[0]]:
        stack = [{}]
        i, n = 0, len(block)
        expect_key = False
        while i < n:
            c = block[i]
            if c == "\n" or c in " \t\r":
                i += 1
                continue
            if c == "/" and i + 1 < n and block[i + 1] == "/":
                j = block.find("\n", i)
                i = n if j < 0 else j
                continue
            if c == "/" and i + 1 < n and block[i + 1] == "*":
                j = block.find("*/", i + 2)
                i = n if j < 0 else j + 2
                continue
            if c in "\"'`":
                q, j, buf = c, i + 1, []
                while j < n:
                    if block[j] == "\\":
                        buf.append(block[j:j + 2]); j += 2; continue
                    if block[j] == q:
                        break
                    buf.append(block[j]); j += 1
                val, i = "".join(buf), j + 1
                k = i
                while k < n and block[k] in " \t":
                    k += 1
                if k < n and block[k] == ":" and expect_key:
                    eol = block.find("\n", k)
                    raw = block[k + 1:eol if eol > 0 else n].strip().rstrip(",").strip()
                    d = stack[-1]
                    if val in d:
                        if raw[:1] in ("{", "["):
                            out.append("[提示] 同层重复 key %r 是对象/数组：若确属同一对象，"
                                       "后一块会整块覆盖前一块（规则全失效，需合并；不要按「冗余」删）"
                                       % val[:60])
                        elif d[val] == raw:
                            out.append("[冗余] 同层重复 key %r，值相同（后者覆盖前者，可删一条）" % val[:60])
                        else:
                            out.append("[冲突] 同层重复 key %r，值不同：%r → %r（后写生效，前者失效）"
                                       % (val[:60], d[val][:40], raw[:40]))
                    else:
                        d[val] = raw
                continue
            if c == "/":
                j = i + 1
                while j < n and block[j] not in "/\n":
                    j += 2 if block[j] == "\\" else 1
                i = j + 1
                continue
            if c in "[{":
                stack.append({})
                expect_key = (c == "{")
                i += 1
                continue
            if c in "]}":
                if len(stack) > 1:
                    stack.pop()
                expect_key = False
                i += 1
                continue
            if c == ",":
                expect_key = True
                i += 1
                continue
            expect_key = False
            i += 1
    return out


def check_outbound_gate(body: str) -> list:
    """外发请求必须有默认关闭的开关守卫。

    本仓定位是离线版：代码里存在 GM_xmlhttpRequest 时，必须同时有
    ① 默认值为 0 的开关  ② 发请求前的早退守卫。缺任一即判失败——
    v1.1.x 就出现过「离线版却默默把仓库简介发到讯飞」，这条用来防它回归。
    """
    if "GM_xmlhttpRequest" not in body:
        return []
    out = []
    if not re.search(r'GM_getValue\(\s*"enable_OnlineTranslate"\s*,\s*0\s*\)', body):
        out.append("[失败] 有 GM_xmlhttpRequest，但没有默认关闭的开关 enable_OnlineTranslate（离线版不该默认外发）")
    if "if (!enable_OnlineTranslate)" not in body:
        out.append("[失败] 缺少 if (!enable_OnlineTranslate) 早退守卫，按钮会直接发请求")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="有 [失败] 即返回 1")
    args = ap.parse_args()

    path = find_userscript()
    text = io.open(path, encoding="utf-8").read()
    meta, body, _ = split_meta(text)
    print("检查文件: %s（%d 行 / %.1f KB）" % (path.name, text.count("\n") + 1, len(text.encode()) / 1024))

    groups = [
        ("语法", check_syntax(path)),
        ("元数据 @grant", check_grant(meta, body)),
        ("元数据 @connect", check_connect(meta, body)),
        ("外发开关", check_outbound_gate(body)),
        ("版本一致性", check_version(meta)),
        ("词库结构", check_dict(body)),
    ]
    fails = 0
    for name, issues in groups:
        print("\n== %s ==" % name)
        if not issues:
            print("  OK")
        for it in issues:
            print("  " + it)
            if it.startswith("[失败]") or it.startswith("[冲突]"):
                fails += 1

    print("\n合计: %d 项需修" % fails)
    return 1 if (args.strict and fails) else 0


if __name__ == "__main__":
    sys.exit(main())
