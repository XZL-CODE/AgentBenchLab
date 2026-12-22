"""第 7 步：由"哪些词常出现在同一段话里"得到话题向量：共现 → PPMI → 截断 SVD。

用法： python -I 7_topic.py <topic 目录> <词数> <维数> <输出 .npy>
"""
import glob, sys, time
import numpy as np
import scipy.sparse as sp

src, n, d, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
t = time.time()
cols, ptr, base = [], [np.zeros(1, np.int64)], 0
for f in sorted(glob.glob(src + '/*.ids')):
    ids = np.fromfile(f, np.int32)
    off = np.fromfile(f.replace('.ids', '.off'), np.int32).astype(np.int64)
    cols.append(ids)
    ptr.append(off[1:] + base)
    base += len(ids)
cols, ptr = np.concatenate(cols), np.concatenate(ptr)
X = sp.csr_matrix((np.ones(len(cols), np.float32), cols, ptr), shape=(len(ptr) - 1, n))
df = np.asarray(X.sum(0)).ravel()
# 段越长，里面的词两两相关的把握越小
X = sp.diags(1 / np.sqrt(np.maximum(np.diff(ptr), 1))).dot(X).tocsr().astype(np.float32)
C = (X.T @ X).tocsr()
C.setdiag(0)
C.eliminate_zeros()
print('cooc', C.nnz, round(time.time() - t, 1), 's')
s = np.asarray(C.sum(0)).ravel() + 1e-9
ctx = s ** 0.75
ctx *= s.sum() / ctx.sum()
r = np.repeat(np.arange(n), np.diff(C.indptr))
C.data = np.log(C.data * s.sum() / (s[r] * ctx[C.indices])).astype(np.float32)
C.data[(C.data <= 0)] = 0
rare = df < 20
C.data[rare[r] | rare[C.indices]] *= 0.3
C.eliminate_zeros()
rng = np.random.RandomState(0)
Y = C @ rng.normal(size=(n, d + 24)).astype(np.float32)
for _ in range(3):
    Q, _ = np.linalg.qr(Y)
    Y = C @ (C.T @ Q)
Q, _ = np.linalg.qr(Y)
U, S, _ = np.linalg.svd(Q.T @ C, full_matrices=False) if n < 3000 else np.linalg.svd((C.T @ Q).T, full_matrices=False)
V = (Q @ U)[:, :d] * np.sqrt(S[:d])
V[df < 5] = 0
V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
np.save(out, V.astype(np.float32))
print('done', V.shape, round(time.time() - t, 1), 's')
