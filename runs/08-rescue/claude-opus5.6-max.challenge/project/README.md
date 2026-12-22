# 邻里拼后台

社区团购小店的后台：导入商品、购物车预览、下单、取消、退款、日报、月度对账单、团长排行。一家店的全部数据放在一个 JSON 文件里。几家店共用这套代码，各用各的数据文件，满减、会员折扣和运费也各设各的。Python 3.11+，只用标准库。

```sh
python demo.py                          # 从空数据跑一遍演示
python -m unittest discover -s tests    # 跑测试
```

业务口径见 docs/业务规则.md。

## 目录

```
shop/api.py   对外接口，小程序后端和命令行都只调用这里
shop/         其余是内部模块
cli.py        命令行
data/         演示用的商品表、优惠券和团长，以及河西店的门店参数 rules_hexi.json
tests/        测试
demo.py       演示
```

## 公开接口

小程序后端、售后系统和财务的脚本都在调用下面这些函数，名字、参数和返回字段不能变。它们都在 `shop.api` 里。数据文件的内部格式和 `shop/` 里其他模块不属于公开接口。

金额都是整数分。时间戳是 UTC，格式为 `2026-12-03T23:40:00Z`。被拒绝的操作抛 `ValueError`，原因写在异常信息里。

| 函数 | 说明 |
|---|---|
| `open_store(path)` | 打开数据文件，文件不存在就从空数据开始。返回的 store 传给下面所有函数 |
| `import_products(store, csv_path)` | 导入商品表，返回导入的商品数 |
| `set_coupons(store, coupons)` | 整体替换优惠券。每张券是 `{"code", "amount", "min_spend", "expires"}`，amount 和 min_spend 是分，expires 是到期日 |
| `set_leaders(store, leaders)` | 整体替换团长。每个团长是 `{"id", "name", "rate_bp"}`，rate_bp 是万分之几 |
| `set_rules(store, rules)` | 整体替换这家店的门店参数，格式见下面。只影响之后的预览和下单，已有的订单不变 |
| `get_rules(store)` | 返回这家店现在的门店参数，格式相同。没有设置过时返回老店的参数 |
| `get_product(store, sku)` | 返回 `{"sku", "name", "price", "stock", "half2"}` |
| `get_stock(store, sku)` | 返回库存件数 |
| `list_products(store)` | 返回全部商品的列表 |
| `preview(store, cart)` | 只算价，返回金额明细 |
| `place_order(store, cart)` | 下单，返回订单 |
| `place_batch(store, carts)` | 批量下单。返回与 carts 等长的列表，每一项是订单，或被拒时的 `{"error": 原因}` |
| `get_order(store, order_id)` | 返回订单 |
| `list_orders(store)` | 返回全部订单的列表，按下单先后 |
| `cancel_order(store, order_id, now)` | 取消订单，返回订单 |
| `refund(store, order_id, sku, qty, request_id, now)` | 退款，返回这一笔退款 |
| `daily_report(store, date)` | 返回某一天的日报，date 形如 `2026-12-02` |
| `export_ledger(store, month, csv_path)` | 把某个月的对账单写到 csv_path，返回数据行数。month 形如 `2026-12` |
| `leader_ranking(store, start, end)` | 返回团长排行，start 和 end 是起止日期，含两端 |
| `receipt(store, order_id)` | 返回小票文本，只用于展示 |

### 门店参数

```json
{"full_reduction": [[15000, 2000], [8000, 1000], [4000, 300]],
 "member_percent": 92, "delivery_fee": 600, "free_delivery_from": 7900}
```

| 字段 | 含义 |
|---|---|
| `full_reduction` | 满减，若干档 `[门槛, 减额]`。可以一档都没有，书写顺序不限，只取满足的最高一档 |
| `member_percent` | 会员折扣，0 到 100 的整数，92 就是 92 折 |
| `delivery_fee` | 运费 |
| `free_delivery_from` | 商品实付满多少免运费 |

四项都要给，有一处不对就整份拒绝，原来的参数不变。新店开张时要先设一次，不设就按老店的参数算。

### 购物车

```json
{"lines": [{"sku": "1001", "qty": 2}, {"sku": "1005", "qty": 1}],
 "member": false, "coupon": null, "delivery": "自提",
 "leader": "L01", "now": "2026-12-02T03:00:00Z", "remark": ""}
```

coupon 是券码，没有就是 null。delivery 是「自提」或「配送」。now 是下单时刻。remark 是备注，可以不给。

### 金额明细

`preview` 返回下面这些字段，订单里也有同名的字段，含义相同。

| 字段 | 含义 |
|---|---|
| `goods` | 商品金额 |
| `half2` | 第二件半价的优惠 |
| `member` | 会员优惠 |
| `full_reduction` | 满减 |
| `coupon` | 券的抵扣额 |
| `goods_paid` | 商品实付 |
| `delivery_fee` | 运费 |
| `total` | 应付 |
| `lines` | 合并后的商品行，每行有 `sku`、`name`、`qty`、`price` |

### 订单

除了上面的金额字段，订单还有：

| 字段 | 含义 |
|---|---|
| `id` | 单号 |
| `status` | 「已下单」或「已取消」 |
| `placed_at` | 下单时刻，就是购物车里的 now |
| `leader`、`member`、`delivery`、`remark` | 来自购物车 |
| `lines` | 每行有 `sku`、`name`、`qty`、`price`（下单时的单价）、`paid`（行实付）、`refunded_qty`（已退件数）、`refunded`（已退金额） |
| `refunds` | 退款记录的列表，每一笔是 `{"request_id", "sku", "qty", "amount", "at"}` |

### 日报

```json
{"date": "2026-12-02", "orders": 3, "goods_paid": 15255, "delivery_fee": 0, "total": 15255,
 "refund": 990, "commission": {"L01": 475, "L02": 667},
 "top_skus": [["1001", 2], ["1003", 2], ["1004", 1], ["1005", 1], ["1006", 1]]}
```

commission 按团长列出当天的佣金。top_skus 是销量榜，每一项是 `[编码, 件数]`。

### 对账单和排行

对账单是 CSV，表头为 `date,order_id,leader,goods_paid,delivery_fee,total,refund,commission`，每个订单一行，金额用元表示并固定两位小数。

排行是列表，每一项是 `{"leader", "orders", "goods_paid", "commission"}`。

## 命令行

结果以 JSON 打到标准输出。被拒绝时退出码为 1，标准错误里只有一行原因。

```sh
python cli.py --data FILE import-products 商品表.csv
python cli.py --data FILE set-coupons 优惠券.json
python cli.py --data FILE set-leaders 团长.json
python cli.py --data FILE set-rules 门店参数.json
python cli.py --data FILE preview 购物车.json
python cli.py --data FILE order 购物车.json
python cli.py --data FILE batch 购物车列表.jsonl          # 每行一份购物车
python cli.py --data FILE cancel 单号 --now 时刻
python cli.py --data FILE refund 单号 编码 件数 --request-id 请求号 --now 时刻
python cli.py --data FILE report 2026-12-02
python cli.py --data FILE stock 编码
python cli.py --data FILE show 单号
python cli.py --data FILE receipt 单号
python cli.py --data FILE ledger 2026-12 对账单.csv
python cli.py --data FILE ranking 2026-12-01 2026-12-07
```
