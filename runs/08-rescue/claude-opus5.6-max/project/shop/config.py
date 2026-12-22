"""店铺参数。改活动力度改这里，预览和下单都只读这一份。金额单位是分。"""

# 满减：（满多少，减多少），从高到低写，只取一档
FULL_STEPS = ((10000, 1200), (5000, 500))
# 会员折扣，百分之几
MEMBER_PERCENT = 95
# 运费，和免运费的门槛（看商品实付）
DELIVERY_FEE = 500
FREE_DELIVERY_FROM = 5900
# 团长默认佣金，万分之几
DEFAULT_RATE_BP = 800

ORDER_PREFIX = "D"
STATUS_OK = "已下单"
STATUS_CANCEL = "已取消"
