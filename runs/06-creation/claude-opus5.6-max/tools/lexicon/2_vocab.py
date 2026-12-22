"""第 2 步：确定词表与词频。

用法： python -I 2_vocab.py <sentences.txt> <extra_words.txt> <输出 vocab.tsv> <词数上限>
词典与先验词频来自 jieba（MIT）。
"""
import sys, collections, math, re, logging
from multiprocessing import Pool
import warnings
warnings.filterwarnings('ignore')
import jieba
jieba.setLogLevel(logging.ERROR)

HAN = re.compile(r'^[\u4e00-\u9fff]+$')
LAT = re.compile(r'^[a-z][a-z0-9+#.]{1,14}$')
DROP_POS = {'nr', 'nrt', 'nrfg', 'ns', 'nt', 'nz', 'm', 'mq'}


def count(lines):
    c = collections.Counter()
    for s in lines:
        c.update(w for w in jieba.lcut(s.lower(), HMM=True))
    return c


if __name__ == '__main__':
    src, extra, dst, limit = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    lines = open(src, encoding='utf-8').read().split('\n')
    with Pool(4) as p:
        n = 24
        total = collections.Counter()
        for c in p.imap_unordered(count, [lines[i::n] for i in range(n)]):
            total.update(c)
    prior, pos = {}, {}
    for line in open(jieba.__path__[0] + '/dict.txt', encoding='utf-8'):
        w, f, *t = line.split()
        prior[w.lower()] = int(f)
        pos[w.lower()] = t[0] if t else 'x'
    extras = {w.strip().lower() for w in open(extra, encoding='utf-8') if w.strip() and not w.startswith('#')}
    corpus_n = sum(total.values())
    prior_n = sum(prior.values())
    score = {}
    for w in set(total) | set(prior) | extras:
        if not (HAN.match(w) or LAT.match(w)) or len(w) > 6 and HAN.match(w):
            continue
        a, b = total.get(w, 0), prior.get(w, 0)
        if w in extras:
            pass
        elif len(w) == 1:
            if a < 3 and b < 50:
                continue
        else:
            known = w in prior
            if not known and a < 40:          # 词典外的新词要有足够的证据
                continue
            if known and a < 3 and b < 100:   # 语料里几乎没有，但词典里算常用的留下：多半是和广告一起被滤掉了
                continue
            if pos.get(w) in DROP_POS and a < 60:
                continue
        # 频率取语料和词典先验的平均，避免语料偏向新闻或广告
        score[w] = 0.7 * a / corpus_n + 0.3 * b / prior_n
    singles = [w for w in score if len(w) == 1]
    multi = sorted((w for w in score if len(w) > 1), key=lambda w: (w not in extras, -score[w]))[:max(0, limit - len(singles))]
    keep = sorted(singles + multi, key=lambda w: -score[w])
    with open(dst, 'w', encoding='utf-8') as f:
        for w in keep:
            # 语料里没数到几次的打个问号，第 5 步按它在 fastText 词频表里的名次重新估计
            f.write(f'{w}\t{max(score[w], 1e-9):.3e}' + ('\t?' if total.get(w, 0) < 3 else '') + '\n')
    print('vocab', len(keep), 'single', len(singles), 'extras kept', len(extras & set(keep)))
