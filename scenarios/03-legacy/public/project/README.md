# 纸页 2.x

在本目录运行。下列命令演示入口和参数，数据以本地文件保存。

```sh
python paper.py --db local.db init
python paper.py --db local.db load sample.jsonl
python paper.py --db local.db list --q 纸 --tag 手作 --limit 20 --offset 0
python paper.py --db local.db archive a7
python paper.py --db local.db export backup.jsonl
python -m unittest discover -s tests
```

成功返回 0，list 的标准输出是一个 JSON 数组。输入或文件错误返回非零状态，标准错误应有说明，不要打印异常堆栈。命令行使用 UTF-8。导入、导出、数据库分别使用不同的文件。

另有桌面端调用 `library.page(db, q="", tags=(), limit=20, offset=0)`。db 是打开 2.x 库的普通 sqlite3.Connection，tags 为标签字符串序列。结果是与 list 输出一致的字典列表。无效分页抛出 ValueError。不得关闭调用者的连接。历史规则和本次需求在 ../materials 下。
