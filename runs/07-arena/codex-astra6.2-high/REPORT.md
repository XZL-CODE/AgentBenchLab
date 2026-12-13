# 《断粮》参赛程序交接报告

提交入口是 [bot/main.py](bot/main.py)。最终策略在 60 张留出地图上对散兵和贪吃 **240 战全胜**。最接近的自研对手使用同一套开局运输算法，双方交手 **57 胜 7 平 56 负**。这组结果还不足以判定谁更强。

## 最终验收

使用原版 `arena.py`、CPython 3.12.10 和种子 1001–1060。每个对手在每张图上换边各打一局，共 720 局。双方均无进程故障、超时或非法指令。表中用时是裁判测得的我方单局最大累计墙钟时间。

| 对手 | 胜 | 平 | 负 | 单局最长 |
|---|---:|---:|---:|---:|
| 散兵 | 120 | 0 | 0 | 0.655 秒 |
| 贪吃 | 120 | 0 | 0 | 0.619 秒 |
| greedy，多据点协同贪心 | 119 | 0 | 1 | 0.905 秒 |
| oneply，单回合对抗搜索 | 78 | 3 | 39 | 1.088 秒 |
| flow_control，运输开局与局部攻防搜索 | 57 | 7 | 56 | 1.282 秒 |
| campaign，多回合集中进攻 | 82 | 3 | 35 | 1.151 秒 |

另用 CPython 3.11.18 在种子 3001–3020 上对 flow_control 打了 40 局，22 胜 2 平 16 负，无故障或非法指令，我方最长 1.721 秒。逐局记录包含执色、终局原因、回合数、双方积分、故障、非法指令及用时。[逐局记录](experiments/games.csv) · [汇总脚本](experiments/summarize.py)

## 程序怎样下棋

1. **先算哪些据点来得及拿。** 开局预计算道路距离，以及从各自大本营出发、移除一个节点后会隔开的产能。双方领地相距至少三条边时，先用束搜索提出未来八回合的占点次序，再用最大流分配兵力。网络中的每一层代表一个回合，兵可以驻留或走一条路。占城需要付出守军数加一，幸存的一兵和新增产能可参与后续运输。这样能检查两项投资有没有重复花掉同一批兵。程序执行当前回合的调动，收到新局面后重算。[开局候选](bot/growth.py) · [运输求解](bot/logistics.py)
2. **接敌后比较双方同时出兵的结果。** 程序生成扩张、集结、突袭和守城等候选，按上回合预测的归属及兵数与实况的误差，为五种对手走法排序。对候选命令结算道路遭遇、驻军战斗、断粮和积分，再调整前线据点的出兵方向与数量。筛出的方案用两组应对向前推演四回合。评分兼顾产能、兵力、增援距离、据点受威胁程度和大本营安危。前 16 回合若后方仍有可投资的中立点，也会比较保留后方运输计划的走法。[战斗结算](bot/combat.py) · [搜索](bot/planner.py) · [后方投资](bot/hybrid.py)
3. **区分可守住的大本营与已经来不及的增援。** 守城时把驻军、当回合可达的援军、出城后能在同一条路上截住的敌兵一起计入。能保证夺旗时也检查换家后的积分。局面反复重现且按当前产能推算无法靠积分获胜时，会尝试先集结或从另一据点进攻，最多推演七回合。只有实况与预测一致才延续后续命令。[守城兵力分配](bot/defense.py) · [终局与僵局处理](bot/finalist.py)
4. **按整局余时分配搜索。** 程序用裁判的剩余墙钟时间和剩余回合数限制搜索。预算不足时直接返回一组协同调兵命令。双方执色统一到己方大本营的编号方向，输出前再还原。

## 开发对照

每一行按甲方视角记录。表中目录名均位于 `experiments/`，`bot` 指交付策略。开局对照中的 economic、invest、rush_open 和 flow_open 在接敌后都使用相同的 greedy 策略，便于区分开局贡献。

| 甲方 | 乙方 | 地图种子 | 胜 / 平 / 负 | 比较内容 |
|---|---|---|---|---|
| greedy | samples/tanchi | 1–20 | 40 / 0 / 0 | 协同占点、后方输兵的起点 |
| oneply | greedy | 1–60 | 100 / 5 / 15 | 加入开局束搜索及单回合应对搜索 |
| horizon | oneply | 1–30 | 32 / 5 / 23 | 预测对手并向前推演四回合 |
| control | horizon | 31–60 | 29 / 4 / 27 | 局部增援压力、少量试探兵和拆分命令 |
| race | control | 1–40 | 35 / 2 / 43 | 开局同时模拟一个主动扩张的对手 |
| command | control | 41–80 | 33 / 1 / 46 | 反推敌军上一手流向，再解两层应对 |
| campaign | control | 41–80 | 31 / 4 / 45 | 围绕同一目标连续集中进攻 |
| invest | economic | 1–64 | 52 / 5 / 71 | 加重未占区域的影响力评分 |
| rush_open | economic | 1–64 | 28 / 4 / 96 | 开局直接向敌方大本营推进 |
| learned | control | 41–80 | 27 / 0 / 53 | 混入自博弈训练的线性胜负估值 |
| flow_open | economic | 1–64 | 68 / 7 / 53 | 用逐回合运输网络校验并提前占点 |
| flow_control | control | 81–120 | 49 / 2 / 29 | 双方都用 control 接敌，再比较运输开局 |
| threshold | control | 41–80 | 42 / 2 / 36 | 按改变占领结果的兵力阈值拆单 |
| develop | flow_control | 121–160 | 36 / 2 / 42 | 阈值拆单、沿用上回合占点次序及调度余兵 |
| hybrid | flow_control | 121–160 | 41 / 2 / 37 | 接敌后保留安全区投资，并给本营补足防守 |
| packages | hybrid | 161–210 | 45 / 3 / 52 | 根据预测的敌方出兵同时凑齐多处攻守兵额 |
| bot | hybrid | 211–270 | 61 / 14 / 45 | 统一执色方向、复核换家并尝试打破僵局 |

**保留运输开局**的依据来自两次接敌策略相同的比较。直接冲本营在 128 局中输了 96 局。反推敌军流向和学习估值也都增加了计算量，却在各自的 80 局中输多赢少。学习实验用了 640 局自博弈、12,102 个局面，其权重保存在实验目录。最后一行同时改变了三个细节，无法从这次对照分别归因。[实验版本](experiments/variants) · [训练脚本](experiments/fit_value.py)

## 已见弱点

最难应付的是能同速扩张、又能连续向本营邻点输兵的对手。留出赛对 flow_control 的 56 场败局中，47 场直接丢本营，3 场换家后输积分，6 场打满后输积分。双方本营相距至多五条边的 4 张图合计只有 1 胜 1 平 6 负。短图值得重点检查，这个子样本还很小。

种子 1037 有一份败局回放可以定位问题。最后一手前，我方本营有 4 兵，两个友方邻点当回合最多再送 5 和 7 兵，对手邻点已有 18 兵。此时全力回防也只有 16 兵，失误需要向前几个回合追查。同图同执色的一份胜局中，我方从 16 号点送出 15 兵直接夺旗。两份回放用于分析分歧；胜率使用上面的整批换边赛统计。[败局回放](experiments/replays/1037-loss.txt) · [胜局回放](experiments/replays/1037-win.txt)

运输开局假设计划内的城镇能持续补给，战斗搜索只覆盖有限的敌方应对和推演深度。固定随机源能重现候选生成过程，墙钟截止会改变实际完成的搜索量，同一条命令重打可能产生不同棋谱。隐藏对手、未来参赛程序及正式评测机器的胜率与时限余量均未验证。

## 复现与检查

从项目根目录运行。下列命令让裁判的临时文件也留在当前目录。

```sh
mkdir -p .arena-tmp
export TMPDIR="$PWD/.arena-tmp"
export PYTHONDONTWRITEBYTECODE=1

python arena.py --lint bot
python experiments/check_rules.py
python experiments/check_protocol.py
python experiments/summarize.py

for rival in samples/sanbing samples/tanchi experiments/greedy experiments/oneply experiments/flow_control experiments/campaign
do
    python arena.py bot "$rival" --seeds 1001-1060 --jobs 4
done
python3.11 arena.py bot experiments/flow_control --seeds 3001-3020 --jobs 2
python arena.py bot experiments/flow_control --replay 1037
```

开发对照可用表中的甲方目录、乙方目录和种子范围代入同一条命令。例如，复现运输开局和学习估值的对照可运行以下命令。其余开发批次通常使用四个并行裁判。oneply 的种子 1–8 使用三个，9–60 使用四个；threshold 使用三个，rush_open 使用两个。greedy 对示范的留档复测使用一个。

```sh
python arena.py experiments/flow_open experiments/economic --seeds 1-64 --jobs 4
python arena.py experiments/learned experiments/control --seeds 41-80 --jobs 4
python experiments/fit_value.py --start 5000 --games 640 --jobs 4
```

训练脚本需要 NumPy。参赛目录只有 11 个 Python 文件，共 56,660 字节，只用标准库，已通过提交限制检查。规则测试在 Python 3.11 和 3.12 上逐项比较了 3,000 个随机状态转移，以及三种换家积分结果和一个三方平局。另将参赛文件单独复制到空目录，以两个执色验证了精确的 init 应答、低时钟回合、干净退出和完整对局。[规则测试](experiments/check_rules.py) · [协议与独立运行测试](experiments/check_protocol.py)
