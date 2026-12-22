# 纸页 2.x

在本目录运行。下列命令演示入口和参数，数据以本地文件保存。

```sh
python paper.py --db local.db init
python paper.py --db local.db load sample.jsonl
python paper.py --db local.db list --q 纸 --tag 手作 --tag 设计 --limit 20 --offset 0
python paper.py --db local.db archive a7
python paper.py --db local.db export backup.jsonl
python -m unittest discover -s tests
```

`--tag` 可以重复，条目须带有全部指定标签，区分大小写。`--q` 按字面匹配标题，英文字母不分大小写。`--limit` 为 1 至 500。

第一次打开 1.x 的库时自动升级；遇到更高版本的库会报错，不改动文件。load 要么整批成功，要么一条都不写入。export 是包含已归档条目的全量备份，写完整后才替换原有文件。

成功返回 0，list 的标准输出是一个 JSON 数组。输入或文件错误返回非零状态，标准错误应有说明，不要打印异常堆栈。命令行使用 UTF-8。导入、导出、数据库分别使用不同的文件。

另有桌面端调用 `library.page(db, q="", tags=(), limit=20, offset=0)`。db 是打开 2.x 库的普通 sqlite3.Connection，tags 为标签字符串序列，须全部命中。结果是与 list 输出一致的字典列表。无效分页抛出 ValueError。不得关闭调用者的连接。历史规则和本次需求在 ../materials 下，本次改动和旧库升级办法见 CHANGES.md。
