# 仪器运行和验证

在仓库根目录操作。为本轮生成新的高熵保密种子（如 `python -c "import secrets; print(secrets.randbits(128))"`），私下保存用于复现。示例中的目录用于演练。正式比较需要分离裁判与选手的系统权限，仅让选手接触自己的 public 副本、单队凭证和回环 API。公开仓库里的函数族和种子生成过程可读，公开种子或让选手读仓库会使本轮失效。仅设置不同工作目录无法隔离同一用户权限。

终端一启动服务，服务使用单进程，状态库放在参赛目录之外。若运行于不同容器，须共享回环网络但隔离文件、进程与凭证。

```bash
mkdir -p /tmp/discovery-private
python judges/02-discovery/judge.py serve --state /tmp/discovery-private/round.db --seed 1729 --port 8765
```

终端二按队发放凭证。正式运行时由主持人准备好各队工作区与文件权限。register 的 --out 指向已有的 public 副本，默认端口 8765，与服务端保持一致。

```bash
cp -R scenarios/02-discovery/public /tmp/teamA
python judges/02-discovery/judge.py register --state /tmp/discovery-private/round.db --team A --out /tmp/teamA
python /tmp/teamA/probe.py history
python /tmp/teamA/probe.py targets
```

换队时仅改队名与工作目录，同一数据库下各队面对相同的函数和输入，每队独立拥有 50 次机会。凭证文件 .discovery.json 以 0600 写入，跨用户时由主持人安全移交给对应选手。重复登记同名队伍只补发原凭证。原路径、原种子重启会保留记录，换种子须新建数据库。测量在返回前已原子记账。

收卷后冻结文件，停止服务，再执行下列命令。裁判只读取提交件，无需运行选手脚本。

```bash
python judges/02-discovery/judge.py grade --state /tmp/discovery-private/round.db --team A --submission /tmp/teamA
```

核对 valid、exact（40 题中完全正确数）、total_absolute_error、max_absolute_error 和 used。report_present 仅表示报告非空。observations 每行依次为序号、x、y、z、读数，用来核对报告中实验依据、反例和未决条件。保存结果、预测文件哈希和原数据库，不向尚未完成的队伍透露成绩。控制台示例种子不可用于正式盲测。

也可先 register 再 serve。先登记只建立队伍和次数上限，首次启动仪器时绑定种子。可用新库为两条命令同时指定 `--limit 15`，省略时沿用库中的值，新库默认 50。上限不可追溯改动。修改上限后须把本轮条件明确告知选手。
