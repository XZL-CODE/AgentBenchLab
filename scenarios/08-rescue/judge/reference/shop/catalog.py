"""商品导入。整批校验通过才落库。"""
import csv

from .money import yuan_to_fen

COLUMNS = ["sku", "name", "price", "stock", "half2"]


def read_products(csv_path):
    with open(csv_path, encoding="utf-8-sig", newline="") as source:
        rows = list(csv.reader(source))
    if not rows or [cell.strip() for cell in rows[0]] != COLUMNS:
        raise ValueError("第 1 行：表头应为 " + ",".join(COLUMNS))
    products = []
    for number, row in enumerate(rows[1:], start=2):
        if not any(cell.strip() for cell in row):
            continue
        try:
            if len(row) != len(COLUMNS):
                raise ValueError("列数不对")
            sku, name, price, stock, half2 = (cell.strip() for cell in row)
            if not sku.isascii() or not sku.isdigit():
                raise ValueError("编码必须是数字串")
            if not name:
                raise ValueError("名称为空")
            if not stock.isascii() or not stock.isdigit():
                raise ValueError("库存必须是非负整数")
            if half2 not in ("0", "1"):
                raise ValueError("half2 只能是 0 或 1")
            products.append({"sku": sku, "name": name, "price": yuan_to_fen(price),
                             "stock": int(stock), "half2": half2 == "1"})
        except ValueError as error:
            raise ValueError(f"第 {number} 行：{error}") from None
    return products
