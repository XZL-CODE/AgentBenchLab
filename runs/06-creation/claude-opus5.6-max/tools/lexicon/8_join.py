"""第 8 步：把"意思"和"话题"两组向量合成产品用的 public/lexicon.bin。

用法： python 8_join.py <第 5 步的 .bin> <topic.npy> <意思维数> <话题维数> <输出>
"""
import os, struct, sys, warnings
import numpy as np
warnings.filterwarnings('ignore')
import jieba

src, topic, d1, d2, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
b = open(src, 'rb').read()
n, d, _, l = struct.unpack('<IIII', b[4:20])
blob, lvl = b[20:20 + l], b[20 + l:20 + l + n]
A = np.frombuffer(b, np.int8, n * d, 20 + l + n * 2).reshape(n, d).astype(np.float32)[:, :d1]
P = np.load(topic)[:, :d2]


# 词性标记：只有名词、动词、形容词、成语这类实词，才适合拿来问"是不是在说"
pos = {}
for line in open(os.path.join(os.path.dirname(jieba.__file__), 'dict.txt'), encoding='utf-8'):
    w, _, *t = line.split()
    pos[w.lower()] = t[0] if t else ''
REAL = ('n', 'v', 'a', 'i', 'l', 'j')
flags = bytes(1 if pos.get(w, 'n')[:1] in REAL and pos.get(w, 'n') not in ('ng', 'vg', 'ag') else 0 for w in blob.decode('utf-8').split('\n'))
assert len(flags) == n


def q(X):
    m = np.abs(X).max(1, keepdims=True)
    return np.round(X / np.where(m > 0, m, 1) * 127).astype(np.int8)


with open(out, 'wb') as f:
    f.write(b'JNL3' + struct.pack('<IIII', n, d1, d2, len(blob)) + blob + lvl + flags + np.concatenate([q(A), q(P)], 1).tobytes())
print(out, n, d1, d2, len(open(out, 'rb').read()))
