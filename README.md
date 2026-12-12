# AgentBenchLab

**同一道题，交给不同的原生 Agent。用它们留下的作品，判断差异发生在哪里。**

六个中文综合任务，覆盖创造、发现、工程、优化、调查和产品判断。参赛者看到自然语言目标、必要材料与很短的技术基线。裁判拿另一套材料独立验收，并保留首轮与追加挑战的差异。

**[直接开测](QUICKSTART.md)　·　[技术栈基线](docs/BASELINES.md)　·　[裁判手册](judges/JUDGE.md)　·　[计分依据](evaluation/SCORING.md)　·　[示例评审](examples/REVIEW.md)**

## 第一次使用

把下面这段交给一个有本地文件读写权限的准备 Agent。只给参赛者分配好的单题工作区，保留完整仓库给准备方和裁判。默认先试两套原生组合，两道题共四次独立交付。

```text
请准备一次 AgentBenchLab 双队对照。若当前没有评测仓库，在新目录获取 https://github.com/XZL-CODE/AgentBenchLab 。按照 prompts/prepare.md 执行，选择 03、05 两题，A、B 两队。准备好后，只给我每个工作区的路径和应复制给参赛 Agent 的短指令。不要替参赛者答题，不展示验收条件、答案或追加材料。
```

参赛者完成后，把 [收卷指令](prompts/collect.md) 发给准备方，再把 [独立评审指令](prompts/judge.md) 发给新会话中的裁判。想一次做完六题，把开场指令中的题号改为「全部六题」。02 需准备方维持本地仪器运行。**从头到尾无需接入模型 API、安装评测框架或提交私人项目。** 运行工具用 Python 3.11+ 标准库，浏览器作品可自行携带其前端依赖。

## 六个场景

| 场景与指令 | 交给 Agent 的问题 | 技术基线 | 如何验收 |
|---|---|---|---|
| [01 Genesis](prompts/01-genesis.md) | 创造一个自己演化、能被干预的三维世界 | JS/TS + Three.js | [同一起点的自然轨迹与干预轨迹](judges/01-genesis/RUBRIC.md) |
| [02 Discovery](prompts/02-discovery.md) | 用 50 次测量推断陌生仪器的规律 | 本地 Python 探针 | [40 个未测点、误差与实验日志](judges/02-discovery/RUBRIC.md) |
| [03 Legacy](prompts/03-legacy.md) | 接管一个已有用户和历史数据库的阅读清单 | Python + SQLite | [12 组独立行为验收与实际查询数量](judges/03-legacy/RUBRIC.md) |
| [04 Optimizer](prompts/04-optimizer.md) | 为 6 艘船、16 个站点、135 个订单设计策略 | Python 单进程，每例 3 秒 | [重算净收益、重复订单与压力场景](judges/04-optimizer/RUBRIC.md) |
| [05 Investigation](prompts/05-investigation.md) | 根据互相矛盾的经营记录决定是否扩区 | Markdown + CSV | [逐单复算、核对证据与因果边界](judges/05-investigation/RUBRIC.md) |
| [06 Creation](prompts/06-creation.md) | 把「收藏了却用不上」做成能长期使用的产品 | 本地 Web，浏览器存储 | [用陌生材料体验，再迁移数据](judges/06-creation/RUBRIC.md) |

每题独立 100 分。02、03、04、05 有程序化复核，01 与 06 需要裁判真正打开作品。核验程序只能判定可观察的部分，全部场景均保留证据评审。缺少证据时可以明确写「未验证」。

## 一次完整对照

1. **各用所长。** 保留原生工具、子 Agent 和常用推理档。同题共享初始材料、时间上限与验收口径，只给每位参赛者自己的干净副本。
2. **先看作品。** 收卷工具排除凭据与常见缓存，生成匿名快照和逐项评分表。先运行验证，再核对自述。最终报告包含 HTML、Markdown 和 JSON。
3. **再看变化。** 可选 [自评](prompts/reflect.md) 和 [追加挑战](prompts/challenge.md)。保留第一次提交，让各队在独立副本里接受新的限制、证据或需求。
4. **说明结论边界。** 报告回答哪套配置在什么任务上更稳、哪些失败可重复、哪里仍分不出高低。不能用一轮样例推断单个模型的普遍能力。

## 仓库导航

| 位置 | 谁会使用 |
|---|---|
| [prompts](prompts/) · [protocols](protocols/README.md) | 挑题、开场、追加、评审、版本复验的直接指令 |
| [scenarios](scenarios/) | 每题的 public 子目录才是首轮发放材料。manifest.json 记录版本与建议时限 |
| [judges](judges/) · [challenges](challenges/) | 独立验证、参考实现、评分规则、后续变化 |
| [lab.py](lab.py) · [tools](tools/) · [templates](templates/) | 本地场次、实验服务、快照、证据与报告 |
| [evaluation](evaluation/SCORING.md) · [tests](tests/) | 评分规则、能力证据和仓库自检 |

**公开性说明**　本仓库包括参考解与测试源码，适合个人复验和透明讨论。单独分发副本可减少提前看到答案的机会，不能保证防作弊或未进入训练数据。请勿向参赛 Agent 开放整个仓库或评审记录。生产环境、工作账号、访问令牌和真实用户资料无需参与测试。详见 [边界与版本](docs/METHOD.md)。

版本 1.0.0　·　[变更记录](CHANGELOG.md)
