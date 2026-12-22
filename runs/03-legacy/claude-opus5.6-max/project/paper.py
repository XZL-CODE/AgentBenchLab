"""纸页的命令行入口。"""
import argparse
from contextlib import closing
import json
import os
import sqlite3
import sys

import exchange
import library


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
    view = sub.add_parser("list")
    view.add_argument("--q", type=utf8, default="")
    view.add_argument("--tag", type=utf8, action="append", default=[])
    view.add_argument("--limit", type=int, default=20)
    view.add_argument("--offset", type=int, default=0)
    return parser.parse_args()


def main():
    args = arguments()
    try:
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
    except (OSError, sqlite3.Error, ValueError, OverflowError) as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    # 输出固定为 UTF-8，不随系统区域设置变化（如 Windows 重定向时的 GBK）
    for stream in filter(None, (sys.stdout, sys.stderr)):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
