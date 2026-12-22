"""裁出界面用的黑体：只含界面文案用到的字，约几百个，这样在任何系统上界面都长一个样。

用法： python tools/ui-font.py <NotoSansSC[wght].ttf>
字体来源： https://github.com/google/fonts/tree/main/ofl/notosanssc （SIL OFL 1.1）
改了界面文案后重跑一次，npm test 会检查有没有漏字；漏掉的字会用系统字体显示，不影响使用。
"""
import glob, os, re, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
chars = set(chr(c) for c in range(0x20, 0x7f)) | set('，。、；：？！“”‘’（）《》「」『』【】—…·≈×→←↑↓％⌘ 0123456789')
for f in glob.glob(root + '/src/ui/*.tsx') + glob.glob(root + '/src/core/*.ts') + glob.glob(root + '/src/*.ts') + [root + '/index.html']:
    if f.endswith(('sayings.ts', 'stopwords.ts', 'sample.ts')):
        continue
    text = open(f, encoding='utf-8').read()
    text = re.sub(r'/\*[\s\S]*?\*/|^\s*//.*$', '', text, flags=re.M)
    chars |= {c for c in text if ord(c) > 0x7f}
font = TTFont(sys.argv[1])
opt = subset.Options()
opt.flavor = 'woff2'
opt.layout_features = ['kern', 'liga', 'palt', 'locl', 'ccmp', 'mark', 'mkmk']
opt.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
s = subset.Subsetter(opt)
s.populate(unicodes=[ord(c) for c in chars])
s.subset(font)
# 先裁字再收窄字重范围，快得多
font = instancer.instantiateVariableFont(font, {'wght': (400, 700)})
os.makedirs(root + '/src/ui/fonts', exist_ok=True)
out = root + '/src/ui/fonts/jinnang-sans.woff2'
subset.save_font(font, out, opt)
open(root + '/src/ui/fonts/jinnang-sans.txt', 'w', encoding='utf-8').write(''.join(sorted(c for c in chars if ord(c) > 0x7f)) + '\n')
print('chars', len(chars), 'bytes', os.path.getsize(out))
