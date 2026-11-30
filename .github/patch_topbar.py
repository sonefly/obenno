import io, sys

BLOCK = '''<style>
/* 首屏右上角三枚控件排成一行，避免「ENGLISH · EN」与「中/EN」及声音按钮互相叠压 */
@media (min-width:561px){
  .sound{top:19px;right:16px}
  .lang-switch{top:24px;right:70px}
  .hall-lang{top:27px;right:151px}
}
@media (max-width:560px){
  .sound{top:17px;right:12px}
  .lang-switch{top:22px;right:64px}
  .hall-lang{top:27px;right:143px}
}
/* 入殿门层 z-index 14 会盖住下方按钮：声音、语言、关于提到门层之上 */
.sound{z-index:16}
.lang-switch{z-index:17}
.corner-seal{z-index:15}
</style>
'''

p = 'index.html'
s = io.open(p, encoding='utf-8').read()
if '首屏右上角三枚控件' in s:
    print('already patched')
    sys.exit(0)
assert s.count('</head>') == 1, s.count('</head>')
i = s.index('</head>')
assert s[:i].endswith('\n')
s = s[:i] + BLOCK + s[i:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('index.html patched ->', len(s))
