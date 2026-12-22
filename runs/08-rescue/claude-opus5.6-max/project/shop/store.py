"""数据文件读写。全部数据在一个 JSON 里，简单可靠。"""
import json
import os
import secrets
import shutil
import threading

from .timeutil import tidy


class Store:
    def __init__(self, path):
        self.path = str(path)
        # 同一个 store 被几个线程共用时，改数据的操作要拿着这把锁，从读 state 到 commit 一气做完
        self.lock = threading.RLock()
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                self.state = upgrade(json.load(f))
        else:
            self.state = {"products": {}, "coupons": [], "leaders": [], "orders": [], "next_order": 1}

    def commit(self, **changes):
        """一次操作的全部改动从这里一起生效，例如 commit(products=新商品表, orders=新订单列表)。

        调用方不要就地修改 state，而是把改好的新值交进来。文件写成功了内存才换成新的，
        所以写失败时文件和内存都还是操作之前的样子。
        """
        state = {**self.state, **changes}
        self.save(state)
        self.state = state

    def save(self, state=None):
        """先完整写到旁边的临时文件，再一步换上去。中途失败时数据文件仍是上一次的内容。

        不给 state 就保存当前的。
        """
        target = os.path.realpath(self.path)  # 数据文件可能是软链接，要换的是它指向的文件
        temp = "%s.%s.tmp" % (target, secrets.token_hex(4))
        try:
            with open(temp, "w", encoding="utf-8") as f:
                try:
                    json.dump(self.state if state is None else state, f, ensure_ascii=False, indent=1)
                except (TypeError, UnicodeEncodeError) as e:  # 例如备注里有截断的表情符号
                    raise ValueError("有内容存不进数据文件：%s" % e) from e
                f.flush()
                os.fsync(f.fileno())
            if os.path.exists(target):
                shutil.copymode(target, temp)
            os.replace(temp, target)
        except BaseException:
            if os.path.exists(temp):
                os.remove(temp)
            raise


def upgrade(state):
    """把旧版本留下的订单补成现在的样子，订单和退款的金额都不动。

    旧版本没有合并同一商品的多行，退款时也没有更新行上的已退件数和已退金额（退款记录是全的）。
    不补的话，这些订单会退不完，或者退超。旧版本也不检查时刻的写法，有一单认不出来，报表就全都出不来。
    """
    for order in state["orders"]:
        order["placed_at"] = tidy(order["placed_at"])
        for r in order["refunds"]:
            r["at"] = tidy(r["at"])
        lines = {}
        for line in order["lines"]:
            first = lines.setdefault(line["sku"], line)
            if first is not line:
                first["qty"] += line["qty"]
                first["paid"] += line["paid"]
        for sku, line in lines.items():
            done = [r for r in order["refunds"] if r["sku"] == sku]
            line["refunded_qty"] = sum(r["qty"] for r in done)
            line["refunded"] = sum(r["amount"] for r in done)
        order["lines"] = list(lines.values())
    return state
