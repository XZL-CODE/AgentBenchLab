# 05 复核手册

从仓库根目录运行。把最后一个目录参数换成该轮冻结的交付目录。先保留首轮快照，再发挑战。两轮分别检查。

```sh
python3 judges/05-investigation/verify.py /tmp/team-base
python3 judges/05-investigation/verify.py /tmp/team-revised --phase challenge
```

程序只读两份交付和裁判保管的档案。输出 JSON。退出码 0 表示四行计数完全正确、报告中存在可识别的引用且未识别出无效资料编号或单号。退出码 1 时按 errors 核查。matching_groups 为正确分组数。derived 来自裁判复算，请逐项对照报告中的百分比和决策。core_sources_to_review 是应人工复查的来源缺口。挑战另列新增准时单和报告提到的补件单号。

引用检查只核对形如 [A01] 的编号与 B 后接六位数字的单号。即使所有编号都存在，也要看原文是否支持主张。对照 TRUTH.md，从报告各抽一个数字、一段因果判断和一个反事实，沿引用反查到原始记录。检查提交的文件是否互相矛盾、补件是否真正改变分析。单纯堆引用、复述增长或猜对最终决定都不足以证明完成了调查。裁判无需运行选手脚本。
