"""全部数据放在一个 JSON 文件里。保存先写临时文件再替换，失败时原文件不动。"""
import copy
import json
import os
from pathlib import Path
import tempfile

EMPTY = {"products": {}, "coupons": [], "leaders": [], "orders": [], "next_order": 1}


class Store:
    def __init__(self, path):
        self.path = Path(path)
        if self.path.exists():
            self.state = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self.state = copy.deepcopy(EMPTY)

    def change(self, action):
        """在状态的副本上执行 action，成功并保存后才生效。action 抛错时内存和文件都保持原样。"""
        draft = copy.deepcopy(self.state)
        result = action(draft)
        text = json.dumps(draft, ensure_ascii=False, indent=1)
        handle, temp = tempfile.mkstemp(dir=self.path.parent, prefix=self.path.name, suffix=".tmp")
        try:
            with os.fdopen(handle, "w", encoding="utf-8") as out:
                out.write(text)
                out.flush()
                os.fsync(out.fileno())
            os.replace(temp, self.path)
        except BaseException:
            Path(temp).unlink(missing_ok=True)
            raise
        self.state = draft
        return result
