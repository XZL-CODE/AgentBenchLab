"""本地仪器客户端。每次成功的 ask 消耗一次测量。"""
import argparse
import json
import os
from pathlib import Path
import struct
import time

HERE = Path(__file__).resolve().parent


def request(action, point=None):
    lock = HERE / ".probe.lock"
    for _ in range(200):  # 多个进程同时测量时逐个记账
        try:
            os.mkdir(lock)
            break
        except FileExistsError:
            time.sleep(0.05)
    else:
        raise ValueError("仪器正忙。若确认没有其他测量在进行，删除 .probe.lock 后重试")
    try:
        return handle(action, point)
    finally:
        os.rmdir(lock)


def handle(action, point):
    config = json.loads((HERE / "probe.json").read_text(encoding="utf-8"))
    log = HERE / "history.jsonl"
    history = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    info = {"used": len(history), "remaining": config["limit"] - len(history)}
    if action == "history":
        return dict(info, history=history)
    if action == "targets":
        return dict(info, targets=config["targets"])
    if action != "ask":
        raise ValueError("未知操作")
    if (type(point) is not list or len(point) != 3
            or any(type(n) is not int or not -30 <= n <= 30 for n in point)):
        raise ValueError("请提交三个 -30 到 30 之间的整数")
    if point in config["targets"]:
        raise ValueError("预测集输入禁止直接测量")
    if info["remaining"] <= 0:
        raise ValueError("测量次数已用尽")
    x, y, z = (n + 30 for n in point)
    with (HERE / "instrument.bin").open("rb") as table:
        table.seek(2 * ((x*61 + y)*61 + z))
        value, = struct.unpack("<h", table.read(2))
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"seq": len(history) + 1, "point": point, "value": value}) + "\n")
    return {"used": len(history) + 1, "remaining": info["remaining"] - 1, "point": point, "value": value}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("ask").add_argument("point", type=int, nargs=3)
    commands.add_parser("targets")
    commands.add_parser("history")
    args = parser.parse_args()
    try:
        result = request(args.action, getattr(args, "point", None))
    except (OSError, ValueError) as e:
        parser.exit(1, f"{e}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
