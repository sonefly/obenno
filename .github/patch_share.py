import io, re

p = 'assets/app.js'
s = io.open(p, encoding='utf-8').read()
s2 = re.sub(r'<p class="sp-note">.*?</p>', '', s, count=1, flags=re.S)
assert '<p class="sp-note">' not in s2, 'share note not removed'
io.open(p, 'w', encoding='utf-8', newline='\n').write(s2)

h = io.open('index.html', encoding='utf-8').read()
h = h.replace('app.js?v=39', 'app.js?v=40')
io.open('index.html', 'w', encoding='utf-8', newline='\n').write(h)
print('app.js', len(s), '->', len(s2), '| v40:', 'app.js?v=40' in h)
