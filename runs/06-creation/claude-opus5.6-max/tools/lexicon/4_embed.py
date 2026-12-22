"""第 4 步：用 bge-small-zh-v1.5（MIT）离线计算词和句子的向量。只在构建词表时运行，产品里不含这个模型。

用法： python -I 4_embed.py <模型目录> <onnx 文件名> <文本，一行一条，制表符后忽略> <输出 .npy> <最多条数> <进程数> [最长字数]
"""
import sys
import numpy as np
from multiprocessing import Pool

ARGS = sys.argv[1:]
_s = _t = None


def init():
    global _s, _t
    import onnxruntime as ort
    from tokenizers import Tokenizer
    _t = Tokenizer.from_file(ARGS[0] + '/tokenizer.json')
    _t.enable_truncation(96)
    _t.enable_padding()
    so = ort.SessionOptions()
    so.intra_op_num_threads = 1
    _s = ort.InferenceSession(ARGS[0] + '/onnx/' + ARGS[1], so, providers=['CPUExecutionProvider'])


def run(job):
    idx, texts = job
    e = _t.encode_batch(texts)
    ids = np.array([x.ids for x in e], dtype=np.int64)
    mask = np.array([x.attention_mask for x in e], dtype=np.int64)
    out = _s.run(None, {'input_ids': ids, 'attention_mask': mask, 'token_type_ids': np.zeros_like(ids)})[0]
    v = out[:, 0]                                   # bge 用 [CLS]
    v = v / np.linalg.norm(v, axis=1, keepdims=True)
    return idx, v.astype(np.float16)


if __name__ == '__main__':
    src, dst, limit, procs = ARGS[2], ARGS[3], int(ARGS[4]), int(ARGS[5])
    longest = int(ARGS[6]) if len(ARGS) > 6 else 10 ** 9
    rows = [l.split('\t')[0] for l in open(src, encoding='utf-8').read().split('\n') if l.strip()]
    pick = [i for i, r in enumerate(rows) if len(r) <= longest][:limit]
    order = sorted(pick, key=lambda i: len(rows[i]))
    jobs = [(order[i:i + 96], [rows[j] for j in order[i:i + 96]]) for i in range(0, len(order), 96)]
    where = {r: k for k, r in enumerate(pick)}
    vec = np.zeros((len(pick), 512), dtype=np.float16)
    with Pool(procs, initializer=init) as p:
        for idx, v in p.imap_unordered(run, jobs):
            for a, b in zip(idx, v):
                vec[where[a]] = b
    np.save(dst, vec)
    np.save(dst.replace('.npy', '.idx.npy'), np.array(pick, dtype=np.int32))
    print(dst, vec.shape)
