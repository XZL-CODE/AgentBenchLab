"""对外接口，说明见 README.md。小程序后端和命令行都从这里调用。"""
from . import batch, cart, catalog, coupons as coupons_mod, export, leaders as leaders_mod, orders
from . import receipt as receipt_mod, refund as refund_mod, report, rules as rules_mod, stats
from .store import Store


def _copy(order):
    """交给调用方的是一份拷贝，对方改了返回值也不会动到账本。"""
    return {**order, "lines": [dict(l) for l in order["lines"]], "refunds": [dict(r) for r in order["refunds"]]}


def open_store(path):
    return Store(path)


def import_products(store, csv_path):
    return catalog.import_products(store, csv_path)


def set_coupons(store, coupons):
    with store.lock:
        store.commit(coupons=coupons_mod.checked(coupons))


def set_leaders(store, leaders):
    with store.lock:
        store.commit(leaders=leaders_mod.checked(leaders))


def set_rules(store, rules):
    with store.lock:
        store.commit(rules=rules_mod.checked(rules))


def get_rules(store):
    return rules_mod.copy(rules_mod.current(store.state))


def get_product(store, sku):
    return dict(catalog.get_product(store, sku))


def get_stock(store, sku):
    return catalog.get_product(store, sku)["stock"]


def list_products(store):
    return [dict(p) for p in store.state["products"].values()]


def list_orders(store):
    return [_copy(o) for o in store.state["orders"]]


def preview(store, cart_data):
    return cart.preview(store.state, cart_data)


def place_order(store, cart_data):
    return _copy(orders.place_order(store, cart_data))


def place_batch(store, carts):
    return [r if "error" in r else _copy(r) for r in batch.place_batch(store, carts)]


def get_order(store, order_id):
    return _copy(orders.find_order(store.state, order_id))


def cancel_order(store, order_id, now):
    return _copy(orders.cancel_order(store, order_id, now))


def refund(store, order_id, sku, qty, request_id, now):
    return dict(refund_mod.refund(store, order_id, sku, qty, request_id, now))


def daily_report(store, date):
    return report.daily_report(store, date)


def export_ledger(store, month, csv_path):
    return export.export_ledger(store, month, csv_path)


def leader_ranking(store, start, end):
    return stats.leader_ranking(store, start, end)


def receipt(store, order_id):
    return receipt_mod.receipt(store, order_id)
