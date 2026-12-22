# research

研发阶段的 C++ 原型，只用来核对 `REPORT.md` 里的负结果。不参与交付，`solve.py` 不依赖它们。

在项目根目录准备数据并编译：

```bash
python research/dump.py 1000 1100 0 research/full.txt
g++ -O3 -march=native -fopenmp -o research/proto research/sa_main.cpp   # 其他 .cpp 同理
```

| 源文件 | 验证什么 | 运行方式 |
|---|---|---|
| `sa_main.cpp` | 纯退火的迭代收益递减 | `research/proto research/full.txt 1000000 40 3 0.1 0 0 0 1`（第二个参数是迭代次数） |
| `beam2_main.cpp` | 价格引导的集束搜索 | `echo "100 60 10 20 1 1000000 1" \| research/proto research/full.txt 0 20 500`（第一个数是宽度） |
| `lagdive_main.cpp` | 不解主问题的潜水 | `echo "160 400 0.15 0.9 12 1.2 0.5 4" \| research/proto research/full.txt 0 20` |
| `pairdive.cpp` | 作为对照的精确线性规划潜水 | `research/proto research/full.txt 0 20 0.95 2 1` |
| `pipe.cpp` | 按空驶距离静态删弧 | `printf "waste=1000\nwaste=16\n" \| research/proto research/full.txt 0 20` |

其余 `.h` 是它们共用的实例读取、动态规划、单纯形和退火代码。
