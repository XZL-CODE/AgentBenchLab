"""各个用例文件共用的小工具。

用例文件都从这里拿 api 和 cart：test_shop 会先把项目根目录放进 sys.path，在哪个目录下跑都能找到 shop。
"""
from copy import deepcopy
from pathlib import Path

from test_shop import ROOT, ShopCase, api, cart  # noqa: F401

MONEY = ("goods", "half2", "member", "full_reduction", "coupon", "goods_paid", "delivery_fee", "total")
HEAD = "sku,name,price,stock,half2\n"


class RuleCase(ShopCase):
    def table(self, content, name="table.csv"):
        """在临时目录里写一个文件，返回路径。"""
        path = Path(self.store.path).with_name(name)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        return path

    def products(self, *rows):
        """按商品表的一行一行导入商品，例如 "2001,苹果,12.65,99,1"。"""
        return api.import_products(self.store, self.table(HEAD + "\n".join(rows) + "\n"))

    def coupon(self, amount, min_spend=0, expires="2026-12-31"):
        """只留一张券，券码是 C。"""
        api.set_coupons(self.store, [{"code": "C", "amount": amount, "min_spend": min_spend, "expires": expires}])

    def place(self, *args, **kwargs):
        return api.place_order(self.store, cart(*args, **kwargs))

    def order(self, order):
        """重新读一遍订单。"""
        return api.get_order(self.store, order["id"])

    def snapshot(self):
        """外面看得到的全部东西：商品和库存、订单、数据文件的字节。深拷贝一份，免得跟着账本一起变。"""
        path = Path(self.store.path)
        return deepcopy((api.list_products(self.store), api.list_orders(self.store),
                         path.exists() and path.read_bytes()))

    def rejected(self, call, *args):
        """规则 1.5：被拒绝时抛 ValueError，库存、订单、数据文件都和操作之前一样。返回拒绝原因。"""
        before = self.snapshot()
        with self.assertRaises(ValueError) as caught:
            call(self.store, *args)
        self.assertEqual(self.snapshot(), before)
        return str(caught.exception)

    def both(self, *args, **kwargs):
        """规则 1.4：同一份购物车先预览再下单，每一项金额和商品行都要相同。返回订单。"""
        c = cart(*args, **kwargs)
        p = api.preview(self.store, c)
        o = api.place_order(self.store, c)
        self.assertEqual({k: p[k] for k in MONEY}, {k: o[k] for k in MONEY})
        self.assertEqual(p["lines"], [{k: l[k] for k in ("sku", "name", "qty", "price")} for l in o["lines"]])
        self.assertEqual(sum(l["paid"] for l in o["lines"]), o["goods_paid"])
        return o

    def both_rejected(self, c):
        """预览和下单都要拒绝同一份购物车。"""
        for call in (api.preview, api.place_order):
            with self.subTest(call=call.__name__):
                self.rejected(call, c)
