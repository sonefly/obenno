import io, sys


def rw(path, pairs):
    with io.open(path, encoding='utf-8') as f:
        s = f.read()
    orig = s
    for old, new in pairs:
        if old not in s:
            print('MISS %s :: %s' % (path, old[:50]))
            sys.exit(1)
        s = s.replace(old, new)
    if s == orig:
        print('same', path)
        return
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    print('patched', path, len(orig), '->', len(s))


rw('pilgrimage.html', [
    ('<th>灵岩山寺</td>', '<th>灵岩山寺</th>'),
    ('<th>光孝寺</td>', '<th>光孝寺</th>'),
    ('<th>雪窦寺</td>', '<th>雪窦寺</th>'),
])

rw('precepts.html', [
    ('<th>二、不偷盗（不与取）</td>', '<th>二、不偷盗（不与取）</th>'),
])

rw('sitemap.xml', [
    ('<loc>https://www.obenno.com/en/</loc><lastmod>2026-11-26</lastmod>',
     '<loc>https://www.obenno.com/en/</loc><lastmod>2026-11-30</lastmod>'),
    ('<loc>https://www.obenno.com/en/canon.html</loc><lastmod>2026-11-24</lastmod>',
     '<loc>https://www.obenno.com/en/canon.html</loc><lastmod>2026-11-30</lastmod>'),
    ('<loc>https://www.obenno.com/en/guide.html</loc><lastmod>2026-11-27</lastmod>',
     '<loc>https://www.obenno.com/en/guide.html</loc><lastmod>2026-11-30</lastmod>'),
])
print('done')
