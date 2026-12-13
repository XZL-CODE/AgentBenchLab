"""商品资料：从店员导出的 CSV 导入。"""

FIELDS = ("sku", "name", "price", "stock", "half2")


def import_products(store, csv_path):
    with open(csv_path, encoding="utf-8") as f:
        text = f.read()
    rows = text.split("\n")
    header = [h.strip() for h in rows[0].split(",")]
    pos = {}
    for name in FIELDS:
        pos[name] = header.index(name)
    n = 0
    # 文件以换行结尾，split 之后最后一个是空串，去掉
    for row in rows[1:-1]:
        cells = row.split(",")
        try:
            sku = cells[pos["sku"]].strip()
            name = cells[pos["name"]].strip()
            price = int(float(cells[pos["price"]]) * 100)  # 元 -> 分
            stock = int(cells[pos["stock"]])
            half2 = cells[pos["half2"]].strip() == "1"
        except (ValueError, IndexError):
            # 坏行跳过，不影响其他商品
            continue
        if not sku:
            continue
        store.state["products"][sku] = {"sku": sku, "name": name, "price": price,
                                        "stock": stock, "half2": half2}
        n += 1
    store.save()
    return n


def get_product(store, sku):
    p = store.state["products"].get(sku)
    if p is None:
        raise ValueError("没有这个商品：%r" % (sku,))
    return p
