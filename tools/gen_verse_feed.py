#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成「每日一偈」RSS：feed-verse.xml

偈语取 assets/app.js 内的 GATHAS 数组，按与前端一致的规则取当日偈语：
    doy = 本地日期距本年 1 月 1 日的天数；索引 = doy % len(GATHAS)
因此同一天无论何时生成，内容一致。

用法：python3 tools/gen_verse_feed.py [--days 21] [--date 2026-12-31]
GitHub Actions 每日定时运行，保证 feed 始终含最近 N 天。
"""
import argparse, datetime, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.obenno.com"

def load_gathas():
    src = open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
    i = src.index("GATHAS=[") + 7
    depth = 0
    for j in range(i, len(src)):
        if src[j] == "[":
            depth += 1
        elif src[j] == "]":
            depth -= 1
            if depth == 0:
                return json.loads(src[i:j + 1])
    raise SystemExit("未能解析 GATHAS 数组")

def beijing_now():
    """一律按北京时间取"今天"。

    2027-01-02 修：以前用 datetime.date.today()，在 GitHub Actions（UTC）上
    跑出来的是 UTC 的日期；定时任务落在北京时间 00:10，此时 UTC 还停在前一天，
    于是 RSS 里"最新一偈"总比站内首页显示的当日偈语晚一天。现在统一按
    Asia/Shanghai 取日期与 lastBuildDate，和前端 doy 计算口径对齐。
    """
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Asia/Shanghai"))
    except Exception:
        return datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)


def verse_index(d, n):
    return (d - datetime.date(d.year, 1, 1)).days % n

def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=21)
    ap.add_argument("--date", default=None, help="today, YYYY-MM-DD")
    a = ap.parse_args()

    today = datetime.date.fromisoformat(a.date) if a.date else beijing_now().date()
    gathas = load_gathas()
    n = len(gathas)

    items = []
    for k in range(a.days):
        d = today - datetime.timedelta(days=k)
        zh, en = gathas[verse_index(d, n)]
        link = "%s/#gatha" % SITE
        guid = "%s/verse/%s" % (SITE, d.isoformat())
        items.append("""<item>
<title>%s ｜ %s</title>
<link>%s</link>
<guid isPermaLink="false">%s</guid>
<description><![CDATA[<p lang="zh-Hans">%s</p><p lang="en">%s</p>]]></description>
<pubDate>%s</pubDate>
</item>""" % (esc(zh), esc(en), link, guid, zh, en,
              d.strftime("%a, %d %b %Y 00:05:00 +0800")))

    xml = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>梵音殿 OBENNO · 每日一偈</title>
<link>%s/</link>
<description>每日一句汉传偈语，中英对照，可随时退订</description>
<language>zh-Hans</language>
<lastBuildDate>%s</lastBuildDate>
<ttl>1440</ttl>
<atom:link href="%s/feed-verse.xml" rel="self" type="application/rss+xml"/>
%s
</channel>
</rss>
""" % (SITE, beijing_now().strftime("%a, %d %b %Y %H:%M:00 +0800"), SITE, "\n".join(items))

    out = os.path.join(ROOT, "feed-verse.xml")
    open(out, "w", encoding="utf-8").write(xml)

    import xml.etree.ElementTree as ET
    ch = ET.parse(out).getroot().find("channel")
    its = ch.findall("item")
    print("写出", out, "条目", len(its), "最新", ch.find("lastBuildDate").text)
    print("今日偈语:", its[0].find("title").text)

if __name__ == "__main__":
    main()
