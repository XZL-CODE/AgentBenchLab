"""算三棵静态保序树（文本、多字节文本、二进制），写到 trees.txt，并打印 codec/tables.py 里用的字符串。

    python dev/make_corpus.py && python dev/lab/trees.py

每棵树是对一组语料的平均字节直方图求最优保序二叉树，不使用 samples/。
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def best_tree(weights):
    """区间动态规划，返回每个叶子的深度。"""
    n = len(weights)
    total = [0.0]
    for w in weights:
        total.append(total[-1] + w)
    cost = [[0.0] * n for _ in range(n)]
    root = [[i] * n for i in range(n)]
    for i in range(n):
        root[i][i] = i
    for size in range(2, n + 1):
        for i in range(n - size + 1):
            j = i + size - 1
            low, high = root[i][j - 1], min(root[i + 1][j], j - 1)
            best, at = 1e18, i
            for k in range(max(i, low), max(high, low) + 1):
                if k >= j:
                    break
                value = cost[i][k] + cost[k + 1][j]
                if value < best:
                    best, at = value, k
            cost[i][j], root[i][j] = best + total[j + 1] - total[i], at
    depth = [0] * n

    def walk(i, j, level):
        if i == j:
            depth[i] = level
        else:
            walk(i, root[i][j], level + 1)
            walk(root[i][j] + 1, j, level + 1)
    walk(0, n - 1, 0)
    return depth


def histogram(path):
    data = path.read_bytes()
    return [data.count(c) / len(data) for c in range(256)]


def average(paths, floor):
    return [sum(column) / len(paths) + floor for column in zip(*map(histogram, paths))]


if __name__ == "__main__":
    corpus = HERE.parent / "corpus"
    texts = sorted((corpus / "text").iterdir()) + sorted((corpus / "same").iterdir())
    marks = (0xe4, 0xe3, 0xd0, 0xb5)                     # 中文、日文、俄文 UTF-8 的常见字节
    ascii_like = [p for p in texts if sum(histogram(p)[c] for c in marks) < 0.02 and "gbk" not in p.name]
    wide = [p for p in texts if p not in ascii_like]
    binary = [p for p in sorted((corpus / "bin").iterdir()) if "deflated" not in p.name]
    trees = [best_tree(average(ascii_like, 2e-6)), best_tree(average(wide, 2e-6)), best_tree(average(binary, 0.35 / 256))]
    (HERE / "trees.txt").write_text("\n".join(" ".join(map(str, tree)) for tree in trees) + "\n")
    for name, tree in zip(("TEXT_LENGTHS", "WIDE_LENGTHS", "BYTE_LENGTHS"), trees):
        print(name, "=", '"' + "".join(DIGITS[x] for x in tree) + '"')
