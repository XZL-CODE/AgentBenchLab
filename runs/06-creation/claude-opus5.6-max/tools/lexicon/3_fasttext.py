"""第 3 步：从 fastText 中文词向量里取出词表需要的部分。

用法： python -I 3_fasttext.py <cc.zh.300.vec.gz 或其开头一段> <vocab.tsv> <输出前缀>
来源： https://fasttext.cc/docs/en/crawl-vectors.html （CC BY-SA 3.0）
文件按词频从高到低排，只下载开头 230 MB 就够：
  curl -r 0-230000000 -o head.vec.gz https://dl.fbaipublicfiles.com/fasttext/vectors-crawl/cc.zh.300.vec.gz
"""
import sys, zlib
import numpy as np

src, vocab, out = sys.argv[1:4]
want = {l.split('\t')[0] for l in open(vocab, encoding='utf-8')}
dec, buf, words, rows, first = zlib.decompressobj(31), b'', [], [], True
seen = set()
with open(src, 'rb') as f:
    while chunk := f.read(1 << 22):
        buf += dec.decompress(chunk)
        lines = buf.split(b'\n')
        buf = lines.pop()
        for l in lines:
            if first:
                first = False
                continue
            k = l.index(b' ')
            w = l[:k].decode('utf-8', 'ignore').lower()
            if w in want and w not in seen:
                seen.add(w)
                words.append(w)
                rows.append(np.array(l[k + 1:].split(), dtype=np.float32))
np.save(out + '.npy', np.stack(rows).astype(np.float16))
open(out + '.words', 'w', encoding='utf-8').write('\n'.join(words))
print('found', len(words), 'of', len(want))
