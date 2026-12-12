# 评审示例 · 03 原始工程和参考修复

这次对照只验证判题器的区分能力，未调用任何厂商模型。以下命令在仓库根运行。初始工程的独立验收会以状态码 1 退出，属于预期结果。

```sh
(cd scenarios/03-legacy/public/project && python3 -m unittest discover -s tests)
python3 judges/03-legacy/verify.py scenarios/03-legacy/public/project
python3 judges/03-legacy/verify.py judges/03-legacy/reference
```

| 观察 | 初始工程 | 参考修复 |
|---|---|---|
| L01 老文件 | 通过 | 通过 |
| L02～L11 功能行为 | 0/10 | 10/10 |
| L12 第一次批量读取 | 200 条触发 201 条 SQL | 2 条 SQL |
| L12 扩大到 500 条 | 首组已失败，未执行第二组 | 2 条 SQL |
| 总通过数 | 1/12 | 12/12 |

**最小反例**　导入并查询普通样例时原始程序看起来可用。将搜索词换成带百分号的字面文本时，原程序会把百分号当作模式的一部分。可在 L08 复核这一差异。

**解释边界**　查询次数是可复验结果，不能把 201 与 2 的比值当作实际速度提升倍数。这份对照也不能替代真实候选者的工程质量、回归测试和沟通评分。
