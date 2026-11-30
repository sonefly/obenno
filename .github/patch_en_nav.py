import io, sys


def rw(path, pairs):
    with io.open(path, encoding='utf-8') as f:
        s = f.read()
    orig = s
    for old, new in pairs:
        if old not in s:
            print('MISS %s :: %s' % (path, old[:60]))
            sys.exit(1)
        s = s.replace(old, new)
    if s == orig:
        print('same', path)
        return
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    print('patched', path, len(orig), '->', len(s))


FOOT_PRIV_OLD = '<a href="/privacy.html">Privacy<span>隐私</span></a>'
FOOT_PRIV_NEW = '<a href="/en/#privacy">Privacy<span>隐私</span></a>'
FOOT_LIC_OLD = '<a href="/LICENSE">License<span>授权</span></a>'
FOOT_LIC_NEW = '<a href="/en/#license">License<span>授权</span></a>'

rw('en/index.html', [
    ('A reading room for Chinese Mahāyāna texts on the CBETA Taishō base: full texts with pinyin, a daily practice page, a glossary and a clear licence. Two disclosed counters only; nothing else is collected.',
     'A quiet reading room for Mahāyāna Buddhist texts: the CBETA Taishō canon with pinyin, a daily practice page, a glossary and a clear licence.'),
    ('<h2>Licensing</h2>', '<h2 id="license">Licensing</h2>'),
    ('Images and the chant recording are licensed for display on this site and its mirrors only.</p>',
     'Images and the chant recording are licensed for display on this site and its mirrors only. The full licence wording lives on the <a href="/LICENSE">licence page</a> (Chinese).</p>'),
    ('<li><a href="/glossary.html">Glossary</a> — 83 terms, and full-text search across the canon</li>\n</ul>',
     '<li><a href="/glossary.html">Glossary</a> — 83 terms, and full-text search across the canon</li>\n</ul>\n<p class="note">The Ground, History and Glossary are written in Chinese; the Canon index and the Guide are the English-language overview.</p>'),
    (FOOT_PRIV_OLD, FOOT_PRIV_NEW),
    (FOOT_LIC_OLD, FOOT_LIC_NEW),
])

OG_ANCHOR = '<meta property="og:image" content="https://www.obenno.com/assets/hall_gold.jpg">\n<'
OG_INSERT = ('<meta property="og:image" content="https://www.obenno.com/assets/hall_gold.jpg">\n'
             '<meta property="og:image:width" content="1280">\n'
             '<meta property="og:image:height" content="720">\n'
             '<meta property="og:image:alt" content="OBENNO — Light Your Own Lamp · www.obenno.com">\n'
             '<meta name="twitter:card" content="summary_large_image">\n'
             '<meta name="twitter:title" content="The Canon · 34 full texts in Chinese">\n'
             '<meta name="twitter:description" content="English index of the 34 complete texts with title, basket, fascicles and Taisho number.">\n'
             '<meta name="twitter:image" content="https://www.obenno.com/assets/hall_gold.jpg">\n<')

rw('en/canon.html', [
    (OG_ANCHOR, OG_INSERT),
    ('<p class="updated">Last updated: <time datetime="2026-11-25">25 November 2026</time></p>',
     '<p class="updated">Last updated: <time datetime="2026-11-28">28 November 2026</time></p>'),
    (FOOT_PRIV_OLD, FOOT_PRIV_NEW),
    (FOOT_LIC_OLD, FOOT_LIC_NEW),
])

rw('en/guide.html', [
    (FOOT_PRIV_OLD, FOOT_PRIV_NEW),
    (FOOT_LIC_OLD, FOOT_LIC_NEW),
    ('Full wording on the <a href="/LICENSE">licence page</a>',
     'Full wording on the <a href="/LICENSE">licence page</a> (Chinese)'),
])
print('done')
