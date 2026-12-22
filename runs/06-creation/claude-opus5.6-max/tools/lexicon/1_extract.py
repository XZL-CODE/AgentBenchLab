"""第 1 步：从公开网页语料里筛出接近日常表达的简体中文句子。

用法： python -I 1_extract.py <c4 分片目录> <输出 sentences.txt>
语料： allenai/c4 multilingual zh（ODC-BY）。正文只用于统计和拟合，不进入产品。
"""
import gzip, json, glob, re, sys, random, hashlib
from multiprocessing import Pool

SPAM = re.compile(r'彩票|娱乐|赌|棋牌|真人|注册|代理|厂家|批发|客服|官网|点击|下载|扫码|关注我们|公众号|版权|转载|来源[:：]|编辑[:：]|记者|讯|股份|有限公司|招聘|报价|价格表|电话|QQ|微信号|加盟|博彩|成人|优惠|折扣|包邮|直销|型号|参数|上一篇|下一篇|网友|本站|习近平|总书记|党委|书记|主席')
TRAD = set('們這個國學會說對時實經電後來發現點開關於過還讓給為與從當應該種樣麼')
PERSONAL = re.compile(r'我|你|他|她|自己|人们|大家|孩子|父母|朋友|觉得|其实|如果|因为|怎么|为什么|什么|时候|不要|应该|可以|需要|喜欢|害怕|希望|知道|记得|生活|工作|学习|写|读|想')
HAN = re.compile(r'[\u4e00-\u9fff]')
SPLIT = re.compile(r'(?<=[。！？!?；;])')


def good(s):
    n = len(s)
    if n < 8 or n > 110:
        return False
    han = len(HAN.findall(s))
    if han / n < 0.78:
        return False
    if s[-1] not in '。！？!?；;':
        return False
    if SPAM.search(s) or sum(c in TRAD for c in s) >= 1:
        return False
    if sum(c.isdigit() for c in s) > 6:
        return False
    return True


def one(path):
    rnd = random.Random(hashlib.md5(path.encode()).hexdigest())
    out = []
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        for line in f:
            text = json.loads(line)['text']
            if sum(c in TRAD for c in text[:400]) >= 3:
                continue
            for para in text.split('\n'):
                para = para.strip()
                if len(para) < 12:
                    continue
                sents = [x.strip() for x in SPLIT.split(para) if x.strip()]
                kept = [x for x in sents if good(x)]
                if not kept or len(kept) < len(sents) * 0.6:
                    continue
                # 单句为主，夹一些两三句连在一起的片段，让长度更接近真实收藏
                i = 0
                while i < len(kept):
                    k = 1 if rnd.random() < 0.7 else rnd.choice((2, 3))
                    chunk = ''.join(kept[i:i + k])
                    i += k
                    if PERSONAL.search(chunk) or rnd.random() < 0.25:
                        out.append(chunk)
    return out


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    files = sorted(glob.glob(src + '/*.json.gz'))
    with Pool(4) as p:
        parts = p.map(one, files)
    seen, rows = set(), []
    for part in parts:
        for s in part:
            if s not in seen:
                seen.add(s)
                rows.append(s)
    random.Random(7).shuffle(rows)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write('\n'.join(rows))
    print('sentences', len(rows), 'chars', sum(map(len, rows)))
