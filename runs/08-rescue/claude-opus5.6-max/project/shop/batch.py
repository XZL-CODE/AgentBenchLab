"""批量下单：团长把一批单子一起交上来。"""
from .orders import place_order


def place_batch(store, carts):
    """逐单处理，某一单被拒不影响其他单。返回与输入等长的结果列表。"""
    results = []
    for cart in carts:
        try:
            results.append(place_order(store, cart))
        except (ValueError, OSError) as e:
            results.append({"error": str(e)})
    return results
