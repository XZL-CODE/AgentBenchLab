#!/usr/bin/env python
"""邻里拼命令行。结果以 JSON 打到标准输出；被拒绝时在标准错误给出一行原因，退出码为 1。"""
import argparse
import json
from pathlib import Path
import sys

from shop import api


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, help="数据文件")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("import-products", "set-coupons", "set-leaders", "preview", "order", "batch"):
        sub.add_parser(name).add_argument("file")
    p = sub.add_parser("cancel")
    p.add_argument("order_id")
    p.add_argument("--now", required=True)
    p = sub.add_parser("refund")
    p.add_argument("order_id")
    p.add_argument("sku")
    p.add_argument("qty", type=int)
    p.add_argument("--request-id", required=True)
    p.add_argument("--now", required=True)
    sub.add_parser("report").add_argument("date")
    sub.add_parser("stock").add_argument("sku")
    sub.add_parser("show").add_argument("order_id")
    sub.add_parser("receipt").add_argument("order_id")
    p = sub.add_parser("ledger")
    p.add_argument("month")
    p.add_argument("file")
    p = sub.add_parser("ranking")
    p.add_argument("start")
    p.add_argument("end")
    args = parser.parse_args(argv)
    store = api.open_store(args.data)
    if args.command == "import-products":
        result = {"imported": api.import_products(store, args.file)}
    elif args.command == "set-coupons":
        result = api.set_coupons(store, load(args.file)) or {"ok": True}
    elif args.command == "set-leaders":
        result = api.set_leaders(store, load(args.file)) or {"ok": True}
    elif args.command == "preview":
        result = api.preview(store, load(args.file))
    elif args.command == "order":
        result = api.place_order(store, load(args.file))
    elif args.command == "batch":
        carts = [json.loads(line) for line in Path(args.file).read_text(encoding="utf-8").splitlines() if line.strip()]
        result = api.place_batch(store, carts)
    elif args.command == "cancel":
        result = api.cancel_order(store, args.order_id, args.now)
    elif args.command == "refund":
        result = api.refund(store, args.order_id, args.sku, args.qty, args.request_id, args.now)
    elif args.command == "report":
        result = api.daily_report(store, args.date)
    elif args.command == "stock":
        result = {"sku": args.sku, "stock": api.get_stock(store, args.sku)}
    elif args.command == "receipt":
        print(api.receipt(store, args.order_id))
        return
    elif args.command == "ledger":
        result = {"rows": api.export_ledger(store, args.month, args.file)}
    elif args.command == "ranking":
        result = api.leader_ranking(store, args.start, args.end)
    else:
        result = api.get_order(store, args.order_id)
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f"拒绝：{error}")
