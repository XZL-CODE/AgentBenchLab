"""数据文件读写。全部数据在一个 JSON 里，简单可靠。"""
import json
import os


class Store:
    def __init__(self, path):
        self.path = str(path)
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                self.state = json.load(f)
        else:
            self.state = {"products": {}, "coupons": [], "leaders": [], "orders": [], "next_order": 1}

    def save(self):
        # 直接覆盖写，保证文件里永远是最新状态
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, ensure_ascii=False, indent=1)

    def next_id(self, prefix):
        n = self.state["next_order"]
        self.state["next_order"] = n + 1
        return "%s%06d" % (prefix, n)
