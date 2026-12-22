"""库存。这里的函数都不改传进来的商品表，而是返回改好的新表，交给 store.commit 一起生效。"""


def check_qty(qty):
    """件数必须是正整数。0、负数、小数、字符串、True 都不行。"""
    if type(qty) is not int or qty <= 0:
        raise ValueError("数量必须是正整数：%r" % (qty,))


def deduct(products, lines):
    """下单扣库存。有一个商品不够就抛 ValueError。lines 里同一商品只能有一行。"""
    products = dict(products)
    for line in lines:
        p = products[line["sku"]]
        if line["qty"] > p["stock"]:
            raise ValueError("库存不足：%s 只剩 %d" % (line["sku"], p["stock"]))
        products[line["sku"]] = {**p, "stock": p["stock"] - line["qty"]}
    return products


def restore(products, lines):
    """取消或退款时归还库存。"""
    products = dict(products)
    for line in lines:
        p = products.get(line["sku"])
        if p is not None:
            products[line["sku"]] = {**p, "stock": p["stock"] + line["qty"]}
    return products
