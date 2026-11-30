import io, re

p = 'assets/app.js'
s = io.open(p, encoding='utf-8').read()

# 1) X label: drop the Chinese-only parenthetical
x_old = '\\u5206\\u4EAB\\u5230 X\\uFF08\\u63A8\\u7279\\uFF09'
x_new = '\\u5206\\u4EAB\\u5230 X'
assert s.count(x_old) == 1, 'X label not found'
s = s.replace(x_old, x_new, 1)

# 2) blurb: English first, Chinese second
b_old = '</span><p>\'+BLURB+"</p><em>"+BLURB_EN+'
b_new = '</span><p>\'+BLURB_EN+"</p><em>"+BLURB+'
assert s.count(b_old) == 1, 'blurb sequence not found'
s = s.replace(b_old, b_new, 1)

# 3) remove the Weibo-only short blurb row
w_old = '<button type="button" class="sp-row" data-sp="wbblurb"><b>\\u590D\\u5236\\u5FAE\\u535A\\u77ED\\u5206\\u4EAB\\u8BED</b><span>Short blurb that fits Weibo\'s 140-character box</span></button>'
assert s.count(w_old) == 1, 'wbblurb row not found'
s = s.replace(w_old, '', 1)

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

h = io.open('index.html', encoding='utf-8').read()
h = h.replace('app.js?v=40', 'app.js?v=41')
io.open('index.html', 'w', encoding='utf-8', newline='\n').write(h)

print('len', len(s), '| wbblurb', s.count('data-sp="wbblurb"'), '| x-lbl', s.count(x_new), '| v41', 'app.js?v=41' in h)
