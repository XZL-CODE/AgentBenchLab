"""把训练得到的权重量化成 bot 里的 weights.py。用法：export.py 策略权重.bin [更多策略权重 ...] [--value 小价值网络.bin] 输出目录
权重按 int16（放大 4096 倍）存，偏置按 int32（放大 2^20 倍）存，base85 编码。多个权重时推理端对各网络的分数取平均。"""
import sys, struct, array, base64, zlib
K, E, NSC = 5, 4, 0.4
SW, SB = 1 << 12, 1 << 20
def read(path):
    raw = open(path, "rb").read(); F, D, L, Z = struct.unpack("4i", raw[:16]); a = array.array("f", raw[16:]); pos = 0; out = {}
    def take(name, rows, cols, pad=0):
        nonlocal pos
        out[name] = [list(a[pos + r * cols: pos + (r + 1) * cols]) for r in range(rows)]; pos += rows * cols + pad
    take("Win", F, D); take("bin", 1, D)
    for nm in ("Ws", "Wn", "Wg"):
        for l in range(L): take(f"{nm}{l}", D, D)
    for l in range(L): take(f"b{l}", 1, D)
    take("A", D, Z); take("Q", D, Z); take("C", E, Z); take("bz", 1, Z); take("U", K, Z); take("bu", 1, K, 11)
    take("As", D, Z); take("Cs", E, Z); take("bs", 1, Z); take("Us", 1, Z); take("bus", 1, 1, 15)
    take("V1", 2 * D, Z); take("bv1", 1, Z); take("V2", 1, Z); take("bv2", 1, 1, 15)
    assert pos == len(a), (pos, len(a))
    return (F, D, L, Z), out
def q(rows, s, code):
    lim = 32767 if code == "h" else 2 ** 31 - 1; v = [round(x * s) for r in rows for x in r]
    m = max(map(abs, v)); assert m <= lim, m
    return array.array(code, v)
def pack(src, kind):
    dims, p = read(src); F, D, L, Z = dims; h = array.array("h"); i = array.array("i")
    h += q(p["Win"], SW, "h"); i += q(p["bin"], SB, "i")
    for l in range(L):
        h += q([a + [x * NSC for x in b] for a, b in zip(p[f"Ws{l}"], p[f"Wn{l}"])], SW, "h"); h += q(p[f"Wg{l}"], SW, "h"); i += q(p[f"b{l}"], SB, "i")
    if kind == "policy":   # 头部 [边源|边汇|不动]，边特征，输出
        h += q([a + b + c for a, b, c in zip(p["A"], p["Q"], p["As"])], SW, "h"); h += q(p["C"], SW, "h"); h += q(p["Cs"], SW, "h"); i += q(p["bz"], SB, "i"); i += q(p["bs"], SB, "i")
        h += q(list(zip(*p["U"])), SW, "h"); h += q(p["Us"], SW, "h"); i += q(p["bu"], SB, "i"); i += q(p["bus"], SB, "i")
    else:
        h += q(p["V1"], SW, "h"); i += q(p["bv1"], SB, "i"); h += q(p["V2"], SW, "h"); i += q(p["bv2"], SB, "i")
    return dims, base64.b85encode(zlib.compress(h.tobytes(), 9)).decode(), base64.b85encode(zlib.compress(i.tobytes(), 9)).decode()
def main():
    args = sys.argv[1:]; outdir = args.pop(); val = None
    if "--value" in args: k = args.index("--value"); val = args[k + 1]; del args[k:k + 2]
    with open(f"{outdir}/weights.py", "w", encoding="utf8") as f:
        f.write('"""训练得到的网络权重（由 lab/export.py 生成，勿手改）。每项：(特征数, 隐层宽, 层数, 头宽)，int16 权重，int32 偏置。"""\n')
        size = 0
        for name, items in (("NETS", [pack(a, "policy") for a in args]), ("VALUE", [pack(val, "value")] if val else [])):
            f.write(f"{name} = [\n")
            for d, a, b in items: f.write(f"    ({d!r},\n     {a!r},\n     {b!r}),\n"); size += len(a) + len(b)
            f.write("]\n")
    print("已导出策略网络", len(args), "个，价值网络", int(bool(val)), "个，字节数", size)
main()
