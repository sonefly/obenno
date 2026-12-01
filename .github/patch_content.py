import re

def rd(p):
    try:
        return open(p, encoding='utf-8').read()
    except FileNotFoundError:
        return None

def wr(p, s):
    open(p, 'w', encoding='utf-8').write(s)

report = []
done = []

# 1) sitemap：补英文三页
s = rd('sitemap.xml')
if s and 'en/practice.html' not in s:
    anchor = '  <url><loc>https://www.obenno.com/en/guide.html</loc>'
    idx = s.find(anchor)
    if idx >= 0:
        end = s.find('\n', idx) + 1
        add = ''.join('  <url><loc>https://www.obenno.com/en/%s.html</loc><lastmod>2026-12-01</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n' % n
                      for n in ['practice', 'glossary', 'almanac'])
        s = s[:end] + add + s[end:]
        wr('sitemap.xml', s)
        done.append('sitemap+3')
report.append('sitemap locs=%s' % (rd('sitemap.xml').count('<loc>') if rd('sitemap.xml') else 0))

# 2) llms.txt
t = rd('llms.txt')
if t:
    t = t.replace('共 136 个独立 URL', '共 139 个独立 URL')
    t = t.replace('英文另设三页（/en/、/en/canon.html、/en/guide.html）',
                  '英文另设六页（/en/、/en/canon.html、/en/guide.html、/en/practice.html、/en/glossary.html、/en/almanac.html）')
    if 'en/glossary.html' not in t:
        canon = [l for l in t.split('\n') if 'en/canon.html)' in l and l.startswith('- [')]
        if canon:
            line = canon[0]
            add = ('- [How to read a text page / Guide](https://www.obenno.com/en/guide.html): 工具栏六键、节号与引用、打印与描红的中英对照说明\n'
                   '- [Daily Practice / English](https://www.obenno.com/en/practice.html): 功课五项、一百零八声计数、连续天数与回向的英文说明（交互面板在中文侧）\n'
                   '- [Glossary / English](https://www.obenno.com/en/glossary.html): 六十余条名相的汉字—梵文（IAST）—英文对照与一句话释义\n'
                   '- [Hours and the Calendar / English](https://www.obenno.com/en/almanac.html): 十二时辰（含生肖与钟点）、昼夜六时、六斋日与佛历口径，明言不作择吉\n')
            t = t.replace(line + '\n', line + '\n' + add, 1)
            done.append('llms+4')
    wr('llms.txt', t)
report.append('llms bytes=%d' % len((rd('llms.txt') or '').encode('utf-8')))

# 3) 中文三页 hreflang 互指
for n in ['practice', 'glossary', 'almanac']:
    p = '%s.html' % n
    s = rd(p)
    if not s:
        report.append(p + ' MISSING')
        continue
    can = '<link rel="canonical" href="https://www.obenno.com/%s">' % p
    alt = '<link rel="alternate" hreflang="en" href="https://www.obenno.com/en/%s">' % p
    if alt not in s and can in s:
        s = s.replace(can, can + '\n' + alt, 1)
        wr(p, s)
        done.append(p + ' hreflang')
    report.append(p + ' alt=' + str(alt in rd(p)))

# 4) 英文首页：起始导航 + 说明 + 日期
p = 'en/index.html'
s = rd(p)
if s:
    if '/en/practice.html' not in s:
        idx = s.find('<a href="/sutra/xj.html"><b>Heart S')
        if idx >= 0:
            close = s.find('</nav>', idx)
            rows = ('<a href="/en/practice.html"><b>Practice</b><span>Five small items a day, 108 recitations, a dedication — and the record kept only in your browser.</span></a>\n'
                    '<a href="/en/glossary.html"><b>Glossary</b><span>Some sixty terms: Chinese head-word, Sanskrit, English, one line of sense.</span></a>\n'
                    '<a href="/en/almanac.html"><b>Calendar</b><span>Twelve double-hours, the six periods, the fast days — what 戌时 · 黄昏 means.</span></a>\n')
            s = s[:close] + rows + s[close:]
            done.append('en/index nav+3')
    old_note = 'The Ground, History and Glossary are written in Chinese; the Canon index and the Guide are the English-language overview.'
    if old_note in s:
        s = s.replace(old_note, 'The Ground and History are written in Chinese only; the Canon index, the Guide, Practice, the Glossary and the Calendar page carry the English side — the Glossary gives each term its Sanskrit and English, and the Calendar decodes the hour names the hall prints on its front page.', 1)
        done.append('en/index note')
    old_b = '<li><a href="/glossary.html">Glossary</a> — 83 terms, and full-text search across the canon</li>'
    if old_b in s:
        s = s.replace(old_b, '<li><a href="/glossary.html">Glossary</a> — 83 terms with full-text search across the canon; the <a href="/en/glossary.html">English glossary</a> gives Sanskrit and English for sixty of them</li>\n'
                    '<li><a href="/practice.html">Practice</a> — five items a day; explained in English on the <a href="/en/practice.html">practice page</a></li>\n'
                    '<li><a href="/almanac.html">Calendar</a> — lunar dates and fast days; the hour names decoded on the <a href="/en/almanac.html">calendar page</a></li>', 1)
        done.append('en/index bullets')
    s = s.replace('"dateModified":"2026-11-28"', '"dateModified":"2026-12-01"')
    s = s.replace('<p class="updated">Last updated: <time datetime="2026-11-28">28 November 2026</time></p>',
                  '<p class="updated">Last updated: <time datetime="2026-12-01">1 December 2026</time></p>')
    wr(p, s)
    report.append('en/index bytes=%d' % len(s.encode('utf-8')))

# 5) 分享面板：标题与副标题英文在前
p = 'assets/app.js'
s = rd(p)
if s:
    pat_h = re.compile(r'(<p class="sp-h">)([\s\S]*?)(<i>)([\s\S]*?)(</i></p>)')
    pat_s = re.compile(r'(<p class="sp-sub">)([\s\S]*?)(<em>)([\s\S]*?)(</em></p>)')
    if s.count('<p class="sp-h">SHARE THIS PAGE') == 0:
        s2, n1 = pat_h.subn(lambda m: m.group(1) + m.group(4) + m.group(3) + m.group(2) + m.group(5), s)
        s2, n2 = pat_s.subn(lambda m: m.group(1) + m.group(4) + m.group(3) + m.group(2) + m.group(5), s2)
        if n1 == 1 and n2 == 1:
            wr(p, s2)
            done.append('app.js header %d/%d' % (n1, n2))
        else:
            report.append('app.js PATTERN MISMATCH %d %d' % (n1, n2))
    report.append('app.js bytes=%d hdr_en=%s' % (len(rd(p).encode('utf-8')), rd(p).count('<p class="sp-h">SHARE THIS PAGE') == 1))

# 6) 首页资源版本号
p = 'index.html'
s = rd(p)
if s and 'app.js?v=42' not in s:
    if 'app.js?v=41' in s:
        wr(p, s.replace('app.js?v=41', 'app.js?v=42'))
        done.append('index.html ?v=42')
    else:
        report.append('index.html: no app.js?v=41')

print('CHANGED: ' + ('; '.join(done) if done else 'none'))
print('REPORT: ' + ' | '.join(report))
