"""纸页的命令行入口。"""
import argparse
from contextlib import closing
import json
import os
import sqlite3
import sys

import exchange
import library
import merging

UNCHANGED = "没有需要写入的内容，本地清单保持不变"


def utf8(value):
    """参数固定按 UTF-8 解释。系统区域设置是别的编码时，Python 会先解错。"""
    return os.fsencode(value).decode("utf-8")


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    for name in ("load", "export"):
        sub.add_parser(name).add_argument("file")
    sub.add_parser("archive").add_argument("id", type=utf8)
    join = sub.add_parser("merge", help="合并另一台机器导出的清单，先预览，确认后才写入")
    join.add_argument("file", help="在另一台机器上用 export 导出的文件")
    join.add_argument("--confirm", metavar="确认码", help="写入预览过的结果，确认码由预览给出。不带此项时只预览")
    sub.add_parser("conflicts", help="查看合并时无法判断、保留了本地值的冲突记录")
    view = sub.add_parser("list")
    view.add_argument("--q", type=utf8, default="")
    view.add_argument("--tag", type=utf8, action="append", default=[])
    view.add_argument("--limit", type=int, default=20)
    view.add_argument("--offset", type=int, default=0)
    return parser.parse_args()


def main():
    args = arguments()
    try:
        if args.cmd == "merge" and args.confirm is None:
            report = merging.preview(args.db, args.file)
            print(merging.describe(report))
            print(f"以上是预览，尚未写入。确认无误后，在同一条命令末尾加上 --confirm {report['code']}"
                  if report["code"] else UNCHANGED)
            return 0
        with closing(library.connect(args.db)) as db:
            if args.cmd == "list":
                rows = library.page(db, q=args.q, tags=args.tag, limit=args.limit, offset=args.offset)
                print(json.dumps(rows, ensure_ascii=False))
            elif args.cmd == "load":
                exchange.load(db, args.file)
            elif args.cmd == "export":
                exchange.dump(db, args.file)
            elif args.cmd == "archive":
                library.archive(db, args.id)
            elif args.cmd == "merge":
                report = merging.confirm(db, args.file, args.confirm)
                print(merging.describe(report))
                print("已写入" if report["code"] else UNCHANGED)
                if any(step["undecided"] for step in report["steps"]):
                    print("无法判断的冲突都有记录，可用 conflicts 命令查看")
            elif args.cmd == "conflicts":
                print(json.dumps(merging.conflicts(db), ensure_ascii=False))
    except (OSError, sqlite3.Error, ValueError, OverflowError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    # 输出固定为 UTF-8，不随系统区域设置变化（如 Windows 重定向时的 GBK）
    for stream in filter(None, (sys.stdout, sys.stderr)):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
