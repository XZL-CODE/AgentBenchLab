"""第 5 步：得到"意思"向量。

用法： python 5_meaning.py <工作目录> <维数> <输出 .bin>

工作目录里需要：
  vocab.tsv            第 2 步的词表
  ft.words / ft.npy    第 3 步取出的 fastText 向量（CC BY-SA 3.0）
  words.npy            第 4 步的词向量（bge-small-zh-v1.5，MIT），仅用来补 fastText 里没有的词
  sents.npy/.idx.npy   第 4 步的句向量，sentences.txt 为对应文本

做法：学一个线性映射，让"词向量按词频加权平均"逼近整句的向量。
试过再给每个词单独微调，句子更准（留出句余弦 0.63 → 0.88），但词义会退回字面，
比如"发火 ≈ 起火"，拿来解释理由会误导人，所以没有采用。
"""
import os, struct, sys
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seg import Seg

WORK, DIMS, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
_seg = None


def load():
    rows = [l.rstrip('\n').split('\t') for l in open(WORK + '/vocab.tsv', encoding='utf-8')]
    words = [r[0] for r in rows]
    prob = np.array([float(r[1]) for r in rows])
    fw = open(WORK + '/ft.words', encoding='utf-8').read().split('\n')
    fv = np.load(WORK + '/ft.npy').astype(np.float32)
    fv /= np.linalg.norm(fv, axis=1, keepdims=True)
    pos = {w: i for i, w in enumerate(fw)}
    # 语料里没数到的词，按它在 fastText 里的名次（从高频到低频）估一个词频
    rank = np.array([pos.get(w, -1) for w in words])
    unsure = np.array([len(r) > 2 for r in rows])
    order = np.where((rank >= 0) & ~unsure)[0]
    bins = np.array_split(order[np.argsort(rank[order])], 60)
    at = [np.log10(rank[b].mean() + 1) for b in bins]
    level = [np.median(np.log10(prob[b])) for b in bins]
    guess = unsure & (rank >= 0)
    prob[guess] = 10 ** np.interp(np.log10(rank[guess] + 1), at, level)
    bw = np.load(WORK + '/words.npy').astype(np.float32)
    have = np.array([w in pos for w in words])
    V = np.zeros((len(words), 300), np.float32)
    for i, w in enumerate(words):
        if have[i]:
            V[i] = fv[pos[w]]
    # 缺的词：用两边都有的词学一个映射，把 bge 的词向量换算过来
    X = bw - bw.mean(0)
    Xi, Yi = X[have], V[have]
    P = np.linalg.solve(Xi.T @ Xi + 5.0 * np.eye(512, dtype=np.float32), Xi.T @ Yi)
    est = X[~have] @ P
    V[~have] = est / np.linalg.norm(est, axis=1, keepdims=True)
    # 词典外又没有上下文向量的单字噪声不要
    extras = {w.strip().lower() for w in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extra_words.txt'), encoding='utf-8')}
    keep = have | np.array([w in extras or (len(w) >= 2 and p > 1.5e-6) for w, p in zip(words, prob)])
    idx = np.where(keep)[0]
    return [words[i] for i in idx], prob[idx], V[idx], int((~have[idx]).sum())


def init(words, prob):
    global _seg
    _seg = (Seg(words, prob), {w: i for i, w in enumerate(words)})


def ids(lines):
    s, ix = _seg
    return [[ix[t] for t in s.cut(l) if t in ix] for l in lines]


def sif(prob):
    return 1e-3 / (1e-3 + prob)


def sentence_matrix(words, prob):
    cache = f'{WORK}/tok-{len(words)}.npz'
    n_rows = np.load(WORK + '/sents.idx.npy')
    if os.path.exists(cache):
        z = np.load(cache)
        return z['flat'], z['off'], n_rows
    lines = open(WORK + '/sentences.txt', encoding='utf-8').read().split('\n')
    pick = [lines[i] for i in n_rows]
    chunks = [pick[i:i + 1500] for i in range(0, len(pick), 1500)]
    with Pool(4, initializer=init, initargs=(words, prob)) as p:
        rows = [r for part in p.map(ids, chunks) for r in part]
    off = np.zeros(len(rows) + 1, np.int64)
    off[1:] = np.cumsum([len(r) for r in rows])
    flat = np.fromiter((x for r in rows for x in r), np.int32, count=off[-1])
    np.savez(cache, flat=flat, off=off)
    return flat, off, n_rows


def pooled(V, w, flat, off):
    acc = np.zeros((len(off) - 1, V.shape[1]), np.float32)
    row = np.repeat(np.arange(len(off) - 1), np.diff(off))
    for a in range(0, len(flat), 400000):
        s = slice(a, a + 400000)
        np.add.at(acc, row[s], V[flat[s]] * w[flat[s]][:, None])
    n = np.maximum(np.diff(off), 1)[:, None]
    return acc / n, row


def main():
    words, prob, V, filled = load()
    w = sif(prob).astype(np.float32)
    V = V - (V * w[:, None]).sum(0) / w.sum()
    flat, off, _ = sentence_matrix(words, prob)
    E = np.load(WORK + '/sents.npy').astype(np.float32)
    ok = np.diff(off) >= 3
    E = E - E[ok].mean(0)
    S, _ = pooled(V, w, flat, off)
    A, Y = S[ok], E[ok]
    test = np.zeros(len(A), bool)
    test[-4000:] = True
    G = A[~test].T @ A[~test]
    M = np.linalg.solve(G + 0.002 * np.trace(G) / 300 * np.eye(300, dtype=np.float32), A[~test].T @ Y[~test])
    pred = A[test] @ M
    cos = (pred * Y[test]).sum(1) / (np.linalg.norm(pred, axis=1) * np.linalg.norm(Y[test], axis=1) + 1e-9)
    print('held-out sentence cosine', round(float(cos.mean()), 3))
    _, _, Vt = np.linalg.svd(Y[:12000], full_matrices=False)
    T = V @ (M @ Vt[:DIMS].T)
    T = T / (np.linalg.norm(T, axis=1, keepdims=True) + 1e-9)
    q = np.clip(np.round(T / np.abs(T).max(1, keepdims=True) * 127), -127, 127).astype(np.int8)
    lvl = np.clip(np.round(-np.log10(prob) * 25), 0, 255).astype(np.uint8)
    blob = '\n'.join(words).encode('utf-8')
    with open(OUT, 'wb') as f:
        f.write(b'JNL3' + struct.pack('<IIII', len(words), DIMS, 0, len(blob)) + blob + lvl.tobytes() + bytes(len(words)) + q.tobytes())
    print(DIMS, 'dims, words', len(words), 'filled', filled, 'bytes', os.path.getsize(OUT))


if __name__ == '__main__':
    main()
