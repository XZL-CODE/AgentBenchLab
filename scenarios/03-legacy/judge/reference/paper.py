"""纸页的命令行入口。"""
import argparse
from contextlib import closing
import json
import sqlite3
import sys

import exchange
import library


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", required=True)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    for name in ("load", "export"):
        sub.add_parser(name).add_argument("file")
    sub.add_parser("archive").add_argument("id")
    view = sub.add_parser("list")
    view.add_argument("--q", default="")
    view.add_argument("--tag", action="append", default=[])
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
    sys.exit(main())
