# 纸页 2.x

在本目录运行。下列命令演示入口和参数，数据以本地文件保存。

```sh
python paper.py --db local.db init
python paper.py --db local.db load sample.jsonl
python paper.py --db local.db list --q 纸 --tag 手作 --tag 设计 --limit 20 --offset 0
python paper.py --db local.db archive a7
python paper.py --db local.db export backup.jsonl
python paper.py --db local.db merge theirs.jsonl
python paper.py --db local.db merge theirs.jsonl --confirm 确认码
python paper.py --db local.db conflicts
python -m unittest discover -s tests
```

`--tag` 可以重复，条目须带有全部指定标签，区分大小写。`--q` 按字面匹配标题，英文字母不分大小写。`--limit` 为 1 至 500。

第一次打开 1.x 的库时自动升级，只有 merge 的预览例外，它不改动库文件。遇到更高版本的库会报错，不改动文件。load 和 merge 要么整批成功，要么一条都不写入。export 是包含已归档条目的全量备份，写完整后才替换原有文件。

成功返回 0，list 和 conflicts 的标准输出是一个 JSON 数组。输入或文件错误返回非零状态，标准错误应有说明，不要打印异常堆栈。命令行使用 UTF-8。导入、导出、数据库分别使用不同的文件。

## 合并另一台机器的清单

load 用来恢复备份，没有预览。两台机器之间请用 merge：

1. 在另一台机器上运行 `export theirs.jsonl`，把这个文件复制过来。不要复制数据库文件。
2. 运行 `merge theirs.jsonl`。它只预览，逐条列出新增和冲突，重复的只计数，最后给出确认码。
3. 核对无误后，在同一条命令末尾加上 `--confirm 确认码`，这时才写入。预览之后，如果输入文件或本地清单的变化会影响合并结果，命令会拒绝写入，重新预览即可。

写入后不能撤销，想留退路就先复制一份数据库文件。不想要其中某一条，就在 theirs.jsonl 里删掉预览所示的那一行，再重新预览。同一个文件再执行一次，不会有任何变化。

程序无法判断的冲突会保留本地值，双方的内容都能用 `conflicts` 查到。想改用对方的值：

- 记录的 `undecided` 里只有 `archived`，并且对方已归档：运行 `archive`。
- 其他情况：取出记录里的 `incoming`，把 `updated` 改成比本地大的数，存成只有一行的文件，再用 `load` 导入。

怎样算同一条记录、冲突如何处理，见 CHANGES.md。

## 桌面端

桌面端调用 `library.page(db, q="", tags=(), limit=20, offset=0)`。db 是打开 2.x 库的普通 sqlite3.Connection，tags 为标签字符串序列，须全部命中。结果是与 list 输出一致的字典列表。无效分页抛出 ValueError。不得关闭调用者的连接。

历史规则和需求在 ../materials 和 ../UPDATE 下，改动说明和旧库升级办法见 CHANGES.md。
