# 开场、收卷、评审

如果只想发 Prompt，按下方第一列执行。命令供准备方和裁判使用。完整仓库与场次目录应为**同级目录**。一场可以只含一道题。

| 阶段 | 在哪个会话操作 |
|---|---|
| [准备](prompts/prepare.md) | 主持方打开完整仓库。默认 03、05 双队，也可指定任意题号、队数 |
| 参赛 | 打开主持方交付的独立目录，每个题号、每个组合均用新会话。提示词来自本场 PLAN.md |
| [收卷](prompts/collect.md) | 主持方确认该轮全部交付后生成匿名快照 |
| [盲评](prompts/judge.md) | 未参与答题的新会话，按匿名编号、验证证据、逐项分值评审 |
| [揭盲与对比](prompts/compare.md) | 主持方锁定评分后生成有名报告 |
| [追加](prompts/challenge.md) | 自选。沿用同一组合，切换到 next 给出的新目录 |

## 一次双队演练

在仓库根目录运行。工具只使用 Python 3.11+ 标准库。部分题面使用 `python`，在没有此别名的系统可统一换为 `python3`。

```sh
python3 lab.py prepare ../Round-01 --teams 2 --cases 03 05
```

场次目录必须尚不存在。主持人阅读 `../Round-01/PLAN.md`，将 `work/03/A` 只给组合 A，`work/03/B` 只给组合 B。05 同理。分别记录 `private/identities.json` 的 label、模型与客户端版本、档位、工具、环境。未知值保留 null。不要让参赛者查看本场的父目录。

等全部参赛者交付或到截止点后，保持各目录不动。没有成功结果也应收卷。工具不会调用模型、自动计时或自动停止会话。

```sh
python3 lab.py collect ../Round-01
python3 lab.py verify ../Round-01
python3 lab.py report ../Round-01
```

现在已能打开 `../Round-01/reports/base/blind/report.html` 查看待审状态。默认 verify 只读 02、05 的数据。**03、04 需执行选手程序**，请仅在无私人数据与凭据、断网并限制资源的一次性环境中运行下列命令。无法隔离时先审查，无法验证则标 blocked。01、06 同样需要在可信隔离副本中启动作品。

```sh
python3 lab.py verify ../Round-01 --execute
```

按照 [裁判手册](judges/JUDGE.md) 在 `scores/base/题号/匿名码.json` 填写证据与剩余分数。复核文件在 `evidence/base/`。所有表完成后执行以下命令。两种报告分开保存，未完成的表会阻止揭盲。

```sh
python3 lab.py report ../Round-01
python3 lab.py report ../Round-01 --reveal
```

最后打开 `../Round-01/reports/base/named/report.html`。同目录有 Markdown 与机器可读 JSON。不要把本地场次目录提交到公开仓库。

## 六题全测与本地仪器

```sh
python3 lab.py prepare ../Round-All --teams 3
python3 lab.py serve ../Round-All
```

第二条仅在选中 02 时需要。在主持方独立终端保持运行。选手的 `probe.py` 通过 127.0.0.1 访问仪器，每队凭据与次数独立。准备时如有端口冲突，用新目录并加 `--port 8766`。同一场重启不重置额度。全部完成后停止服务，用上面的命令收卷，把路径换成对应场次。额外工作区或容器须确保能访问同一个本机回环端口。启动失败属于环境问题，避免把它当作推理错误。

## 追加轮

先完成首轮收卷，再为全部已选场景生成新工作区。它们从已封存的提交恢复，只多出 UPDATE 和必要的新凭据。

```sh
python3 lab.py challenge ../Round-All
python3 lab.py serve ../Round-All --phase challenge
```

如无 02，跳过 serve。分发 `next/题号/队名` 及 [追加指令](prompts/challenge.md)。收卷与评审增加 `--phase challenge`，其余相同。02 使用新仪器与 15 次额度。两轮数据不可直接相减解释为同难度成长。

```sh
python3 lab.py collect ../Round-All --phase challenge
python3 lab.py verify ../Round-All --phase challenge
# 在独立隔离环境下重放 03、04
python3 lab.py verify ../Round-All --phase challenge --execute
# 裁判完成追加轮评分后
python3 lab.py report ../Round-All --phase challenge --reveal
```

## 自检

```sh
python3 -m unittest discover -s tests -v
```

自检使用合成样例和临时目录。包含真实本地 HTTP 请求和可信参考程序执行，不会访问模型服务。某些沙箱禁用本地端口，需换到允许回环通信的环境。样例程序 `03-legacy/public/project` 故意带有缺陷，不要拿真实资料试用。
