"""库存。"""


def check(state, lines):
    # 先整单校验再扣减，保证不会超卖
    for line in lines:
        p = state["products"][line["sku"]]
        if line["qty"] > p["stock"]:
            raise ValueError("库存不足：%s 只剩 %d" % (line["sku"], p["stock"]))


def deduct(state, lines):
    for line in lines:
        state["products"][line["sku"]]["stock"] -= line["qty"]


def restore(state, lines):
    for line in lines:
        if line["sku"] in state["products"]:
            state["products"][line["sku"]]["stock"] += line["qty"]
