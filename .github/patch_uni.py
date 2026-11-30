import io, os, re, sys, glob

ROOT = '.'
SKIP = ('baidu_verify', 'google1b7a16e99649553c')
CARD = 'https://www.obenno.com/assets/og-image.jpg'
ALT = 'OBENNO — Light Your Own Lamp · www.obenno.com'
TW_KEYS = ('twitter:card', 'twitter:title', 'twitter:description', 'twitter:image', 'twitter:image:alt')
OG_IMG_KEYS = ('og:image', 'og:image:width', 'og:image:height', 'og:image:alt')

changed = []


def meta_val(head, prop):
    m = re.search(r'<meta (?:property|name)="%s" content="([^"]*)"' % re.escape(prop), head)
    return m.group(1) if m else None


def strip_meta(head, keys):
    for k in keys:
        head = re.sub(r'[ \t]*<meta (?:property|name)="%s"[^>]*>\n?' % re.escape(k), '', head)
    return head


def norm(files):
    for f in files:
        p = os.path.join(ROOT, f)
        s = io.open(p, encoding='utf-8').read()
        hi = s.find('</head>')
        head, body = s[:hi], s[hi:]
        if 'og:image' not in head:
            continue
        title = meta_val(head, 'og:title') or ''
        desc = meta_val(head, 'og:description') or ''
        img = CARD
        w, h, alt = '1200', '630', ALT
        if f == 'gallery.html':
            img = meta_val(head, 'og:image')
            w, h = '960', '1200'
            alt = meta_val(head, 'og:image:alt') or ALT
        anchor = re.search(r'<meta property="og:url" content="[^"]*">\n?', head)
        head = strip_meta(head, OG_IMG_KEYS + TW_KEYS)
        block = ('<meta property="og:image" content="%s">\n'
                 '<meta property="og:image:width" content="%s">\n'
                 '<meta property="og:image:height" content="%s">\n'
                 '<meta property="og:image:alt" content="%s">\n'
                 '<meta name="twitter:card" content="summary_large_image">\n'
                 '<meta name="twitter:title" content="%s">\n'
                 '<meta name="twitter:description" content="%s">\n'
                 '<meta name="twitter:image" content="%s">\n'
                 '<meta name="twitter:image:alt" content="%s">\n') % (img, w, h, alt, title, desc, img, alt)
        if not anchor:
            m = re.search(r'<meta property="og:title" content="[^"]*">\n?', head)
            if not m:
                continue
            pos = m.end()
            head = head[:pos] + block + head[pos:]
        else:
            head = head.replace(anchor.group(0), anchor.group(0) + block, 1)
        new = head + body
        if new != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(new)
            changed.append(f)


def footer(files):
    for f in files:
        p = os.path.join(ROOT, f)
        s = io.open(p, encoding='utf-8').read()
        if f.startswith('en/') or '<footer' not in s:
            continue
        seg = s[s.find('<footer'):s.find('</footer>')]
        if '关于本站' not in seg:
            continue
        if 'href="/search.html"' not in seg:
            s = s.replace('<nav class="foot-nav" aria-label="站点信息">\n',
                          '<nav class="foot-nav" aria-label="站点信息">\n<a href="/search.html">全站检索<span>Search</span></a>\n', 1)
        s = s.replace('标点依通行读法', '标点依 CBETA')
        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


def en_footer():
    block = ('<nav class="foot-nav" aria-label="Site information">\n'
             '<a href="/en/">About<span>This site</span></a>\n'
             '<a href="/en/guide.html">Guide<span>How to read</span></a>\n'
             '<a href="/en/canon.html">Canon<span>34 texts</span></a>\n'
             '<a href="/en/#privacy">Privacy<span>隐私</span></a>\n'
             '<a href="/en/#license">License<span>授权</span></a>\n'
             '<a href="/sitemap.xml">Sitemap<span>地图</span></a>\n'
             '<a href="/">中文站<span>Chinese</span></a>\n'
             '</nav>')
    for f in ('en/index.html', 'en/canon.html', 'en/guide.html'):
        p = os.path.join(ROOT, f)
        s = io.open(p, encoding='utf-8').read()
        s2 = re.sub(r'<nav class="foot-nav" aria-label="Site information">.*?</nav>', block, s, flags=re.S)
        if s2 != s:
            io.open(p, 'w', encoding='utf-8', newline='\n').write(s2)


def misc():
    p = os.path.join(ROOT, 'about.html')
    s = io.open(p, encoding='utf-8').read()
    s = s.replace('"dateModified":"2026-11-22"', '"dateModified":"2026-11-23"')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

    p = os.path.join(ROOT, '404.html')
    s = io.open(p, encoding='utf-8').read()
    if 'footer.site-foot::after' not in s:
        st = ('<style>\nfooter.site-foot::after{content:"";display:block;width:56px;height:56px;'
              'margin:28px auto 0;background:url("/assets/icon-192.png") center/contain no-repeat;opacity:.7}\n</style>\n')
        s = s.replace('</head>', st + '</head>', 1)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


allf = [x.replace(os.sep, '/') for x in glob.glob(os.path.join(ROOT, '**/*.html'), recursive=True)]
allf = [x[len(ROOT):].lstrip('/') for x in allf]
allf = [f for f in allf if not os.path.basename(f).startswith(SKIP)]
norm(allf)
footer(allf)
en_footer()
misc()
print('cards normalised:', len(changed))
