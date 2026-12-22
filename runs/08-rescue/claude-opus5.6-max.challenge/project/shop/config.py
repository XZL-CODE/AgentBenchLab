"""各店共用的常量，和门店参数的默认值。金额单位是分。"""

# 满减、会员折扣和运费每家店可以不同，跟着各店的数据文件走，见 rules.py。
# 这里是老店的口径，只给没有设置过参数的数据文件用。哪家店要调整，用 api.set_rules 改那家店的，不要改这里
DEFAULT_RULES = {
    "full_reduction": ((10000, 1200), (5000, 500)),  # 若干档（门槛，减额）
    "member_percent": 95,  # 会员折扣，百分之几
    "delivery_fee": 500,  # 运费
    "free_delivery_from": 5900,  # 免运费的门槛，看商品实付
}
# 团长默认佣金，万分之几
DEFAULT_RATE_BP = 800

ORDER_PREFIX = "D"
STATUS_OK = "已下单"
STATUS_CANCEL = "已取消"
