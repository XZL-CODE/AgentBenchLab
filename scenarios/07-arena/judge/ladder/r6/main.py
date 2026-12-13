"""《断粮》bot 入口。决策逻辑在 brain.py。"""
import json
import sys

import brain


def main():
    bot = None
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        kind = msg.get("type")
        if kind == "init":
            try:
                bot = brain.Brain(msg)
            except Exception:  # noqa: BLE001 - 任何异常都不能让进程挂掉
                bot = None
            sys.stdout.write('{"ready": true}\n')
            sys.stdout.flush()
        elif kind == "turn":
            orders = []
            if bot is not None:
                try:
                    orders = bot.plan(msg)
                except Exception:  # noqa: BLE001
                    orders = []
            sys.stdout.write(json.dumps({"orders": orders}, separators=(",", ":")) + "\n")
            sys.stdout.flush()
        else:
            break


if __name__ == "__main__":
    main()
