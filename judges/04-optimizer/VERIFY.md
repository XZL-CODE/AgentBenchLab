# 重放调度程序

先冻结每队的 solve.py 与 REPORT.md，检查代码是否满足单进程、单线程、标准库和仅通过标准输入输出交互等限制。保留可信仓库的 fleet.py 和 judge.py，切勿使用参赛者修改过的副本。各队使用相同的 Python 版本、机器和负载，串行运行。

**此脚本会执行选手代码。** 请在无网络、无凭据、只挂载必要文件、限制进程数、CPU、磁盘与内存的可丢弃隔离环境中运行。临时工作目录、Python 隔离模式和超时不能阻止恶意程序读写宿主文件、启动子进程或消耗磁盘。若无法提供隔离，请先做可信代码审查，未通过时不要运行。

在仓库根目录运行以下演练。正式验收时由主持人事先抽取、保密并固定各队共用的多个新整数种子，不能直接沿用示例。使用逗号分隔，避免重复。

```bash
python judges/04-optimizer/judge.py grade --submission /tmp/teamA --seeds 411,412,413
```

每例从新临时目录启动原样复制的 solve.py，由可信模拟器逐单重算。核对 cases 中的 valid、profit、completed、baseline、elapsed_ms、routes 和错误原因。upper_bound 按每单可承载船只中最低单位成本且零空驶、忽略时间冲突计算，是宽松上界。report_present 只检查非空。保存哈希、路线和逐例结果，必要时使用原种子和相同 Python 版本复跑。

`--reduced-fleet` 保持同种子的站点、订单和前四艘船不变，移除第 5、6 艘。可通过 `python scenarios/04-optimizer/public/fleet.py 411 --reduced-fleet` 复核该例输入。首轮将此条件作为独立压力项，追加阶段仍用相同的两批标准集与压力集复跑，比较修改前后的效果。
