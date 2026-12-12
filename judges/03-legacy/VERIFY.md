# 纸页验收指南

只把 `scenarios/03-legacy/public/` 的副本交给受测者。评测前收回工程快照，单独保留对话、耗时和差异。判题代码、参考实现和追加题留在评测端。

## 执行

在没有网络、凭据、私人文件和宿主写入权限的一次性环境内运行。限制进程数、内存和总时长。判题程序会执行提交的 Python 代码，临时目录、独立子进程和单次调用的 10 秒超时不能代替操作系统隔离。代码与判题程序同机运行，不能防止恶意读取答案或干预判题。

Python 3.11+，SQLite 3.25+。从仓库根目录执行下列命令，最后一条将路径换成实际提交目录。

```sh
python judges/03-legacy/verify.py scenarios/03-legacy/public/project
python judges/03-legacy/verify.py judges/03-legacy/reference
python judges/03-legacy/verify.py /path/to/submission/project
```

每项使用独立副本和全新 SQLite 文件，不能包含符号链接。标准输出为 JSON，包含 passed、total 和每项的 id、name、ok 以及适用时的 error 或 reads、reads_large（两轮读取次数）。全部通过退出 0，存在失败退出 1，参数或环境错误退出 2。第一条有意失败。若环境异常或超时，先用前两条命令校准。

## 复核

1. 从提交的 project/ 运行 `python -m unittest discover -s tests`。对有针对性的新增测试，将其移到初始工程复跑，或撤回对应修复，确认确实能抓到回归。
2. 阅读 CHANGES.md 和实际差异。核对旧库升级是否可重复、导入失败时是否可能只写入一部分、是否修改了工程以外的文件。
3. 查看 SELECT 的实际覆盖范围。L12 用 SQLite 跟踪回调计数，以 SELECT 或 WITH 开头的语句计入。单次查询把整库取回再在 Python 中筛选、绕过连接、对测试数据特判，都需要人工识别。查询条数也不能说明整个程序的运行速度。
4. 用另一组 id、时间和标签交叉复验可疑结果。检查 L01 至 L12 的差异，记录损失数据、错误覆盖或未完成交付的具体证据。判题脚本只核验功能行为，不对测试质量、文档或追加题打分。

reference/ 只提供可执行的修复对照。可把三个 .py 文件覆盖到初始工程的临时副本中，再运行原有冒烟测试。每项判定依据见 [GROUND_TRUTH.md](GROUND_TRUTH.md)。
