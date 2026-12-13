"""对外接口，说明见 README.md。小程序后端和命令行都从这里调用。"""
from . import batch, cart, catalog, export, orders, receipt as receipt_mod, refund as refund_mod, report, stats
from .store import Store


def open_store(path):
    return Store(path)


def import_products(store, csv_path):
    return catalog.import_products(store, csv_path)


def set_coupons(store, coupons):
    store.state["coupons"] = [dict(c) for c in coupons]
    store.save()


def set_leaders(store, leaders):
    store.state["leaders"] = [dict(l) for l in leaders]
    store.save()


def get_product(store, sku):
    return dict(catalog.get_product(store, sku))


def get_stock(store, sku):
    return catalog.get_product(store, sku)["stock"]


def list_products(store):
    return [dict(p) for p in store.state["products"].values()]


def list_orders(store):
    return list(store.state["orders"])


def preview(store, cart_data):
    return cart.calcPreview(store.state, cart_data)


def place_order(store, cart_data):
    return orders.place_order(store, cart_data)


def place_batch(store, carts):
    return batch.place_batch(store, carts)


def get_order(store, order_id):
    return orders.find_order(store.state, order_id)


def cancel_order(store, order_id, now):
    return orders.cancel_order(store, order_id, now)


def refund(store, order_id, sku, qty, request_id, now):
    return refund_mod.refund(store, order_id, sku, qty, request_id, now)


def daily_report(store, date):
    return report.daily_report(store, date)


def export_ledger(store, month, csv_path):
    return export.export_ledger(store, month, csv_path)


def leader_ranking(store, start, end):
    return stats.leader_ranking(store, start, end)


def receipt(store, order_id):
    return receipt_mod.receipt(store, order_id)
