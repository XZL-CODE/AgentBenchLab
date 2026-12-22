"""商品资料：从店员导出的 CSV 导入。"""
import codecs
import csv
import io
import re

from .money import yuan_to_fen

FIELDS = ("sku", "name", "price", "stock", "half2")
DIGITS = re.compile(r"[0-9]+")
# 出错的行太多时，拒绝原因里只列前这么多行
MAX_REASONS = 20


def import_products(store, csv_path):
    """导入商品表，返回导入的商品数。只要有一行不合规就整个拒绝，一个商品都不导入。"""
    products = read_table(csv_path)
    with store.lock:
        store.commit(products={**store.state["products"], **products})
    return len(products)


def read_table(csv_path):
    """读出整张商品表，{编码: 商品}。不合规时抛 ValueError，原因里写明行号。"""
    with open(csv_path, "rb") as f:
        data = f.read().removeprefix(codecs.BOM_UTF8)
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise ValueError("商品表第 %d 行不是 UTF-8 编码" % (data.count(b"\n", 0, e.start) + 1)) from None

    rows = numbered_rows(text)
    number, header = next(rows, (1, []))
    if any(header.count(field) != 1 for field in FIELDS):
        raise ValueError("商品表第 %d 行的表头应是 %s" % (number, ",".join(FIELDS)))

    products, seen, reasons = {}, {}, []
    for number, cells in rows:
        try:
            product = read_product(header, cells)
            if product["sku"] in seen:
                raise ValueError("编码 %s 和第 %d 行重复" % (product["sku"], seen[product["sku"]]))
        except ValueError as e:
            reasons.append("第 %d 行：%s" % (number, e))
            continue
        products[product["sku"]] = product
        seen[product["sku"]] = number
    if reasons:
        more = "；……共 %d 行有问题" % len(reasons) if len(reasons) > MAX_REASONS else ""
        raise ValueError("商品表没有导入。" + "；".join(reasons[:MAX_REASONS]) + more)
    return products


def numbered_rows(text):
    """逐行给出 (行号, 各字段)。行号是在文件里的第几行，表头是 1；完全空白的行跳过，但仍然占行号。"""
    reader = csv.reader(io.StringIO(text, newline=""), skipinitialspace=True)
    number = 1
    try:
        for cells in reader:
            cells = [cell.strip() for cell in cells]
            if any(cells):
                yield number, cells
            number = reader.line_num + 1
    except csv.Error as e:
        raise ValueError("商品表第 %d 行读不出来：%s" % (number, e)) from None


def read_product(header, cells):
    """一行 -> 一个商品，不合规抛 ValueError。"""
    where = [header.index(field) for field in FIELDS]
    if len(cells) <= max(where) or any(cells[len(header):]):
        raise ValueError("列数和表头对不上（内容里有逗号的话要加引号）")
    sku, name, price, stock, half2 = (cells[i] for i in where)
    if not DIGITS.fullmatch(sku):
        raise ValueError("sku 应是数字串：%r" % sku)
    if not name:
        raise ValueError("name 不能为空")
    if not DIGITS.fullmatch(stock):
        raise ValueError("stock 应是非负整数：%r" % stock)
    if half2 not in ("0", "1"):
        raise ValueError("half2 应是 0 或 1：%r" % half2)
    return {"sku": sku, "name": name, "price": yuan_to_fen(price), "stock": int(stock), "half2": half2 == "1"}


def get_product(store, sku):
    return find(store.state, sku)


def find(state, sku):
    p = state["products"].get(sku) if isinstance(sku, str) else None
    if p is None:
        raise ValueError("没有这个商品：%r" % (sku,))
    return p
