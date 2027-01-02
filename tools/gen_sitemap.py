#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用 git 提交历史生成/校正 sitemap.xml 的 lastmod

为什么要这么干：
    站点是纯静态的 GitHub Pages，没有任何构建步骤，以前 sitemap.xml 里的
    lastmod 是手工写死的日期。时间一长就会和页面真实改动对不上——搜索引擎
    看到几十个页面同一天更新，会认定这个信号不可信，干脆忽略 lastmod，
    新改的页面就要等更久才被重新抓取。

做法：
    1) 以仓库里现有的 sitemap.xml 为骨架，保持顺序、changefreq、priority 不变；
    2) 每个 <loc> 映射回仓库里的 HTML 文件，用 `git log -1 --format=%cs`
       取该文件最后一次提交的日期；
    3) 仓库里存在、但 sitemap 里漏掉的页面自动补上（首页在最前）；
    4) 404.html、各搜索引擎验证文件（baidu_verify_*、google*、BingSiteAuth 等）
       以及带 noindex 的页面不写入 sitemap。

用法：
    python3 tools/gen_sitemap.py            # 写入 sitemap.xml
    python3 tools/gen_sitemap.py --dry-run  # 只打印将要发生的变化

注意：GitHub Actions 里必须 checkout 全历史（fetch-depth: 0），
      否则浅克隆只有一次提交，所有 lastmod 会变成同一天。
"""
import argparse
import os
import re
import subprocess
import sys
from datetime import date
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.obenno.com"

# 不写进 sitemap 的文件
SKIP_RE = re.compile(r"^(404|baidu_verify_|google|BingSiteAuth|yandex_)", re.I)


def git_last_date(relpath):
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", relpath],
            cwd=ROOT, capture_output=True, text=True, check=False,
        ).stdout.strip()
    except Exception:
        out = ""
    return out or ""


def url_for(relpath):
    p = relpath.replace(os.sep, "/")
    if p == "index.html":
        return SITE + "/"
    if p.endswith("/index.html"):
        return SITE + "/" + p[: -len("index.html")]
    return SITE + "/" + p


def page_files():
    files = []
    for rt, dirs, fs in os.walk(ROOT):
        parts = os.path.relpath(rt, ROOT).replace(os.sep, "/")
        if parts.startswith(".git") or parts.startswith("node_modules"):
            continue
        for f in fs:
            if not f.endswith(".html"):
                continue
            rel = (parts + "/" + f) if parts != "." else f
            if SKIP_RE.match(rel.split("/")[-1]):
                continue
            if is_noindex(os.path.join(ROOT, rel)):
                continue
            files.append(rel)
    return files


def is_noindex(path):
    try:
        head = open(path, encoding="utf-8", errors="ignore").read(4000)
    except OSError:
        return False
    return bool(re.search(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\'][^"\']*noindex', head, re.I))


def read_existing():
    path = os.path.join(ROOT, "sitemap.xml")
    if not os.path.exists(path):
        return []
    txt = open(path, encoding="utf-8").read()
    rows = []
    for m in re.finditer(r"<url>(.*?)</url>", txt, re.S):
        block = m.group(1)
        loc = re.search(r"<loc>(.*?)</loc>", block)
        if not loc:
            continue
        rows.append({
            "loc": loc.group(1).strip(),
            "changefreq": (re.search(r"<changefreq>(.*?)</changefreq>", block) or [None, ""])[1],
            "priority": (re.search(r"<priority>(.*?)</priority>", block) or [None, ""])[1],
        })
    return rows


def default_meta(rel):
    if rel == "index.html":
        return ("weekly", "1.0")
    if rel.startswith("en/") and rel.count("/") == 1:
        return ("weekly", "0.9")
    if rel.startswith("en/"):
        return ("monthly", "0.7")
    return ("monthly", "0.8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    files = page_files()
    file_by_url = {url_for(f): f for f in files}

    rows = read_existing()
    seen = set()
    out = []
    missing = []
    for r in rows:
        rel = file_by_url.get(r["loc"])
        if rel is None:
            # sitemap 里有、仓库里没有 —— 保留但记一笔
            print("警告：sitemap 中的地址找不到对应文件，已保留：" + r["loc"], file=sys.stderr)
            out.append(r)
            seen.add(r["loc"])
            continue
        seen.add(r["loc"])
        out.append(r)

    for u, rel in file_by_url.items():
        if u in seen:
            continue
        cf, pr = default_meta(rel)
        out.append({"loc": u, "changefreq": cf, "priority": pr})
        missing.append(u)

    today = date.today().isoformat()
    lines = []
    changed = 0
    old = {r["loc"]: r for r in rows}
    for r in out:
        rel = file_by_url.get(r["loc"])
        lm = git_last_date(rel) if rel else ""
        if not lm:
            lm = (old.get(r["loc"], {}).get("lastmod") or "") or today
        r["lastmod"] = lm
        lines.append(
            "  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>"
            % (escape(r["loc"]), r.pop("lastmod"), r["changefreq"] or "monthly", r["priority"] or "0.6")
        )

    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "\n".join(lines) + "\n</urlset>\n")

    path = os.path.join(ROOT, "sitemap.xml")
    before = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    same = before == xml
    dates = {}
    for ln in lines:
        d = re.search(r"<lastmod>(.*?)</lastmod>", ln).group(1)
        dates[d] = dates.get(d, 0) + 1
    print("页面数 %d，补入 %d 条，lastmod 日期分布：%s" % (len(lines), len(missing), sorted(dates.items(), reverse=True)[:5]))
    if missing:
        print("新补入：" + "、".join(missing[:8]) + ("…" if len(missing) > 8 else ""))
    if a.dry_run:
        print("dry-run：未写文件；%s" % ("内容无变化" if same else "内容有变化"))
        return
    if same:
        print("sitemap.xml 无需改动")
        return
    open(path, "w", encoding="utf-8").write(xml)
    print("已写入", path)


if __name__ == "__main__":
    main()
