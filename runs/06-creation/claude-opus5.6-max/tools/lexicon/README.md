# 词表是怎么做出来的

平时用不到。产品只读成品 `public/lexicon.bin`，不需要这些脚本，也不需要联网。

想重做或换语料时，按编号依次运行。需要 Python 3.11 以上（`numpy scipy jieba onnxruntime "tokenizers<0.23"`）和 Node 22.18 以上。

```bash
W=工作目录
python -I 1_extract.py  $W/c4 $W/sentences.txt                      # C4 中文分片 → 接近日常说话的句子
python    2_vocab.py    $W/sentences.txt extra_words.txt $W/vocab.tsv 52000
python -I 3_fasttext.py head.vec.gz $W/vocab.tsv $W/ft
python    4_embed.py    $W/bge model.onnx $W/vocab.tsv $W/words.npy 1000000 4
python    4_embed.py    $W/bge model_quantized.onnx $W/sentences.txt $W/sents.npy 90000 3 56
python    5_meaning.py  $W 96 $W/meaning.bin
node      6_topic.mjs   $W/c4/00000.json.gz $W/meaning.bin $W/topic/00000   # 每个分片跑一次，可并行
python -I 7_topic.py    $W/topic 45429 128 $W/topic.npy                     # 词数以第 5 步输出为准
python    8_join.py     $W/meaning.bin $W/topic.npy 64 48 ../../public/lexicon.bin
```

原料：allenai/c4 的 `multilingual/c4-zh.tfrecord-0000{0..3}-of-01024.json.gz`（ODC-BY）、fastText `cc.zh.300`（CC BY-SA 3.0）、`BAAI/bge-small-zh-v1.5` 的 ONNX 版（MIT）、jieba 词典（MIT）。成品沿用其中最严格的 CC BY-SA 3.0。

换了词表，记得用 `node ../../test/bench/run.mjs` 看一眼效果有没有退步。
