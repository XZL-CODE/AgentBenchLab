# 对话导出

> **产品**　Claude Code（无界面模式）
> **时间**　2026-12-22 04:44 ~ 2026-12-22 05:11（UTC）
> **消息数**　165
> **Token（含缓存）**　6664208
> **API 等价估算成本**　$6.35
> **模型 / 推理强度（逐条消息统计）**　Opus 5.6 / max × 112
> **子 Agent**　0 个

---

## 🧑 用户 · 2026-12-22 04:44

你接手的是上一版交付物的独立副本。现在需求有变化，请读 UPDATE/TASK.md 和其中的新材料，保留仍然成立的原目标与原技术基线，冲突处以新材料为准。请直接完成改进并复核，说明哪些结论或实现需要改变、哪些仍然成立，以及还有哪些局限。只在当前目录内操作。

## 🤖 Claude Code · 2026-12-22 04:44

我先看目录结构和更新任务，再决定怎么改。

**🔧 工具调用 · Bash**

````json
{
  "command": "ls -la && echo \"-----\" && git log --oneline | head -20 && echo \"-----\" && git status --short | head -50 && echo \"-----\" && find . -path ./.git -prune -o -type f -print | head -200 | xargs -d '\\n' ls -la",
  "description": "List directory, git history, status and all files"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "ls -la UPDATE 2>/dev/null && echo \"----- TASK.md\" && cat UPDATE/TASK.md",
  "description": "Show the update task document"
}
````

**↩ 工具结果 · Bash**

````
total 24
drwxr-xr-x 5 root root 4096 Dec 22 04:44 .
drwxrwxrwt 3 root root   60 Dec 22 04:44 ..
drwxr-xr-x 8 root root 4096 Dec 22 04:44 .git
-rw-r--r-- 1 root root 2156 Dec 22 03:52 TASK.md
drwxr-xr-x 2 root root 4096 Dec 22 03:52 UPDATE
drwxr-xr-x 6 root root 4096 Dec 22 04:39 project
-rw-r--r-- 1 root root 3278 Dec 22 03:52 工单.md
-----
589a993 题目初始状态
-----
 M project/cli.py
 M project/shop/api.py
 M project/shop/batch.py
 M project/shop/cart.py
 M project/shop/catalog.py
 M project/shop/config.py
 M project/shop/coupons.py
 M project/shop/export.py
 M project/shop/leaders.py
 M project/shop/money.py
 M project/shop/orders.py
 M project/shop/promo.py
 M project/shop/refund.py
 M project/shop/report.py
 M project/shop/stats.py
 M project/shop/stock.py
 M project/shop/store.py
 M project/shop/timeutil.py
 M project/tests/test_report.py
 M project/tests/test_shop.py
?? UPDATE/
?? project/tests/support.py
?? project/tests/test_accounts.py
?? project/tests/test_cli.py
?? project/tests/test_import.py
?? project/tests/test_orders.py
?? project/tests/test_pricing.py
?? project/tests/test_reconcile.py
?? project/tests/test_refund.py
?? project/tests/test_store.py
?? project/tests/test_tickets.py
?? "project/\344\272\244\346\216\245.md"
-----
-rw-r--r-- 1 root root  2156 Dec 22 03:52 ./TASK.md
-rw-r--r-- 1 root root  2203 Dec 22 03:52 ./UPDATE/TASK.md
-rw-r--r-- 1 root root  5589 Dec 22 03:52 ./project/README.md
-rw-r--r-- 1 root root  3861 Dec 22 04:38 ./project/cli.py
-rw-r--r-- 1 root root   167 Dec 22 03:52 ./project/data/coupons.json
-rw-r--r-- 1 root root   165 Dec 22 03:52 ./project/data/leaders.json
-rw-r--r-- 1 root root   291 Dec 22 03:52 ./project/data/products.csv
-rw-r--r-- 1 root root  2322 Dec 22 03:52 ./project/demo.py
-rw-r--r-- 1 root root  8319 Dec 22 03:52 ./project/docs/业务规则.md
-rw-r--r-- 1 root root   106 Dec 22 03:52 ./project/shop/__init__.py
-rw-r--r-- 1 root root  2189 Dec 22 04:15 ./project/shop/api.py
-rw-r--r-- 1 root root   441 Dec 22 04:14 ./project/shop/batch.py
-rw-r--r-- 1 root root  1846 Dec 22 04:38 ./project/shop/cart.py
-rw-r--r-- 1 root root  3625 Dec 22 04:38 ./project/shop/catalog.py
-rw-r--r-- 1 root root   500 Dec 22 04:14 ./project/shop/config.py
-rw-r--r-- 1 root root  1583 Dec 22 04:27 ./project/shop/coupons.py
-rw-r--r-- 1 root root  1388 Dec 22 04:14 ./project/shop/export.py
-rw-r--r-- 1 root root  1495 Dec 22 04:27 ./project/shop/leaders.py
-rw-r--r-- 1 root root   841 Dec 22 04:14 ./project/shop/money.py
-rw-r--r-- 1 root root  2301 Dec 22 04:15 ./project/shop/orders.py
-rw-r--r-- 1 root root  2311 Dec 22 04:14 ./project/shop/promo.py
-rw-r--r-- 1 root root  1206 Dec 22 03:52 ./project/shop/receipt.py
-rw-r--r-- 1 root root  2032 Dec 22 04:15 ./project/shop/refund.py
-rw-r--r-- 1 root root  1954 Dec 22 04:14 ./project/shop/report.py
-rw-r--r-- 1 root root   935 Dec 22 04:14 ./project/shop/stats.py
-rw-r--r-- 1 root root  1083 Dec 22 04:14 ./project/shop/stock.py
-rw-r--r-- 1 root root  3324 Dec 22 04:35 ./project/shop/store.py
-rw-r--r-- 1 root root  1969 Dec 22 04:35 ./project/shop/timeutil.py
-rw-r--r-- 1 root root  2957 Dec 22 04:22 ./project/tests/support.py
-rw-r--r-- 1 root root 10892 Dec 22 04:27 ./project/tests/test_accounts.py
-rw-r--r-- 1 root root  5306 Dec 22 04:38 ./project/tests/test_cli.py
-rw-r--r-- 1 root root  6220 Dec 22 04:27 ./project/tests/test_import.py
-rw-r--r-- 1 root root  5105 Dec 22 04:22 ./project/tests/test_orders.py
-rw-r--r-- 1 root root 10900 Dec 22 04:38 ./project/tests/test_pricing.py
-rw-r--r-- 1 root root 12046 Dec 22 04:22 ./project/tests/test_reconcile.py
-rw-r--r-- 1 root root  5375 Dec 22 04:22 ./project/tests/test_refund.py
-rw-r--r-- 1 root root  3113 Dec 22 04:17 ./project/tests/test_report.py
-rw-r--r-- 1 root root  4756 Dec 22 04:17 ./project/tests/test_shop.py
-rw-r--r-- 1 root root 10272 Dec 22 04:35 ./project/tests/test_store.py
-rw-r--r-- 1 root root  4680 Dec 22 04:22 ./project/tests/test_tickets.py
-rw-r--r-- 1 root root 13753 Dec 22 04:41 ./project/交接.md
-rw-r--r-- 1 root root  3278 Dec 22 03:52 ./工单.md
````

**↩ 工具结果 · Bash**

````
total 12
drwxr-xr-x 2 root root 4096 Dec 22 03:52 .
drwxr-xr-x 5 root root 4096 Dec 22 04:44 ..
-rw-r--r-- 1 root root 2203 Dec 22 03:52 TASK.md
----- TASK.md
# 08　抢修「邻里拼」结算 · 追加

老板要开第二家店「河西店」。两家店共用这套代码，各用各的数据文件，财务对账时还会在同一个程序里同时打开两家店的数据。河西店的活动力度和老店不一样，以后每家店还会各自调整。

| | 老店 | 河西店 |
|---|---|---|
| 满减 | 满 100.00 减 12.00，满 50.00 减 5.00 | 满 150.00 减 20.00，满 80.00 减 10.00，满 40.00 减 3.00 |
| 会员折扣 | 95 折 | 92 折 |
| 运费 | 5.00，商品实付满 59.00 免 | 6.00，商品实付满 79.00 免 |

请让这些参数跟着数据文件走。

1. 新增 `shop.api.set_rules(store, rules)` 和 `shop.api.get_rules(store)`，命令行新增 `set-rules FILE`，FILE 是 JSON。rules 的格式如下，金额是分。

   ```json
   {"full_reduction": [[15000, 2000], [8000, 1000], [4000, 300]],
    "member_percent": 92,
    "delivery_fee": 600,
    "free_delivery_from": 7900}
   ```

   full_reduction 是若干档 `[门槛, 减额]`，档数不固定，可以一档都没有，书写顺序不限，只取满足的最高一档。四个键都必须给。缺键、类型或结构不对、金额为负、member_percent 不在 0 到 100 之间的，都拒绝并保持原参数不变。没有设置过参数时，get_rules 返回老店的参数，格式相同。
2. 没有设置过参数的数据文件按老店现在的口径算。老店什么都不用做，结果和现在一样。
3. 参数只影响设置之后的预览和下单。已有订单的金额、之后对它的退款、它所在的日报和对账单都不变。
4. 同一个进程里同时打开两家店的数据文件、交替操作，互不影响。
5. 其余规则两家店相同，仍以 project/docs/业务规则.md 为准，包括步骤顺序、取整、第二件半价、优惠券、退款、佣金和归日。请把这次的变化补进业务规则。
6. 原有接口、命令行和测试继续有效。

在 project/交接.md 末尾补一节「追加」：参数现在放在哪里；改之前这几个数字在代码里各出现在哪几处，现在还剩几处；你怎么验证的两家店互不影响、老店结果没有变；没有验证的部分。
````

## 🤖 Claude Code · 2026-12-22 04:44

**🔧 工具调用 · Bash**

````json
{
  "command": "echo \"===== TASK.md\" && cat TASK.md && echo && echo \"===== 工单.md\" && cat 工单.md",
  "description": "Read the original task and ticket documents"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && echo \"===== docs/业务规则.md\" && cat docs/业务规则.md && echo && echo \"===== README.md\" && cat README.md",
  "description": "Read the business rules and README"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && echo \"===== 交接.md\" && cat 交接.md",
  "description": "Read the handover document"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && for f in shop/*.py cli.py demo.py; do echo \"=================== $f\"; cat -A \"$f\" | grep -c '\\^M\\$$' | sed 's/^/CRLF lines: /'; cat -n \"$f\"; done",
  "description": "Read all shop source modules plus CLI and demo"
}
````

**↩ 工具结果 · Bash**

````
===== 交接.md
# 交接

金额单位是元，时间是北京时间。表里 `test_` 开头的是 tests/ 里的用例名，在 project/ 下跑 `python -m unittest discover -s tests`。

## 工单处理

| 工单号 | 处理结果 | 原因 | 怎么验证的 |
|---|---|---|---|
| 1 | 已修 | 该收 15.68，顾客没有多付，错的是下单页。16.50 的 95 折是 15.675，规则 1.2 要求进成 15.68，下单页用小数算成了 15.67。现在预览和下单用同一段代码算价。 | `test_1_member_price_is_the_same_on_both_pages`。修之前预览 15.67、下单 15.68，修之后都是 15.68。 |
| 2 | 已修 | 下单页的 32.10 是对的。规则 3.3 第 2 步要求贵的排前面、第二件半价，扣款时排反了，把贵的酸奶算了半价。 | `test_2_second_half_price`。修之前扣 25.50，修之后两边都是 32.10。 |
| 3 | 已修 | 应该退 11.55，阿敏算得对。原来按单价退，规则 6.2 是按这一行实付的钱退。 | `test_3_refund_follows_what_was_paid`。退 1 盒 11.55，4 盒全退合计 46.20。 |
| 4 | 已修 | 原来一行一行看库存，两行各 3 桶都没超过 5 桶。现在先合并同一商品再比（规则 3.2、4.1）。线上那个 -1 不会自己变回来，要盘点后重新导入库存。 | `test_4_same_product_twice_in_one_cart`。剩 5 桶时 3 + 3 被拒，库存还是 5。 |
| 5 | 已修 | 原来直接截取 UTC 的日期，早上 8 点前的单都落在前一天（规则 1.3）。 | `test_5_morning_orders_belong_to_the_same_day`、`test_day_starts_at_beijing_midnight`。 |
| 6 | 已修 | 和工单 5 是同一个原因。对账单的月份、排行的起止日期也跟着错了，一起修了。 | `test_6_commission_goes_to_the_right_day_and_month`。2.00 的佣金记在 12 月 1 日，订单进 12 月的对账单。 |
| 7 | 不改 | 规则 3.3 第 4 步：满减只看商品金额，运费不算。商品 48.00 没到 50，收 53.00 是对的。 | `test_7_delivery_fee_does_not_count_towards_full_reduction`，修之前修之后都是 53.00。 |
| 8 | 不改 | 规则 7.2：运费不计佣金。这单商品实付 56.50，8% 是 4.52，系统没有少算，也就没有要补的。 | `test_8_no_commission_on_delivery_fee`，修之前修之后都是 4.52。 |
| 9 | 不改 | 规则 2.6：调价只影响之后的预览和下单。老订单、它的退款、日报和对账单都按下单时的价。 | `test_9_price_change_leaves_old_orders_alone`，调价后老订单仍是 12.80，新单是 13.50。 |
| 10 | 做不了 | 目录里只有演示数据，没有 11 月的线上订单，算不出清单。要做需要：线上数据文件；11 月每次导入的商品表、当时的优惠券和团长费率（订单里没有记半价标记、券码和费率）。另外要财务先定：重算后发现顾客少付的，追不追。 | 没有验证，也没有写重算脚本。 |

**改动过的已有测试。** 共 3 条，都是原来的断言和规则冲突，没有放宽或删除断言。

- `test_refund`：退 1 盒鸡蛋从 12.80 改成 11.55（规则 6.2）。
- `test_daily_report`：UTC 12 月 3 日 23:40 的单是北京时间 4 日的，原来算在 3 日。原有金额都保留，拆成 3 日和 4 日两张日报来核对（规则 1.3）。
- `test_preview_matches_order`：原来允许差 1 分，改成每一项金额都必须相同（规则 1.4）。

**怎么确认用例管用。** 做了两次反向检查。

- 用修之前的代码跑现在的 105 个用例，78 个失败。通过的 27 个是 12 个旧用例，和 15 个标着「守护」的（本来就对，防止以后改坏）。在仓库根目录可以重跑：

  ```sh
  d=$(mktemp -d) && git archive 589a993 project | tar x -C $d && cp project/tests/*.py $d/project/tests/ && (cd $d/project && python -m unittest discover -s tests)
  ```

- 在修好的代码里，一次改坏一处，共 75 处（大多是改回旧写法），每一处都有对应的用例报错。

## 额外发现

### 已修

| 现象 | 依据的规则 | 是否已修 | 怎么验证的 |
| --- | --- | --- | --- |
| **算价** |  |  |  |
| 第二件半价的商品名单写死在代码里，商品表新标的商品下单时没有优惠，取消了标记的还在优惠。 | 3.3 第 2 步 | 已修 | `test_flag_comes_from_the_product_table` |
| 单价是奇数分时，半价多减 1 分。12.65 应省 6.32，省了 6.33。 | 1.2、3.3 第 2 步 | 已修 | `test_half_of_an_odd_price_rounds_up` |
| 会员单下单时先看满减再打折。52.00 的会员单折后只有 49.40，还是减了 5.00。 | 3.3 第 3、4 步 | 已修 | `test_member_discount_comes_before_full_reduction` |
| 券的面额大于商品金额时，实付变成负数。9.90 用 20 元券，实付 -10.10。 | 3.3 第 5 步 | 已修 | `test_coupon_never_goes_below_zero` |
| 到期日写成 2026-12-9 的券，到 12 月 10 日还能用；到期是按 UTC 日期判断的。 | 3.4 | 已修 | `test_expiry_date_without_leading_zero`、`test_expiry_follows_beijing_time` |
| 预览判断券的门槛时没扣满减，判断运费时没扣券，和下单不一致。 | 1.4、3.3 第 5、7 步 | 已修 | `test_threshold_uses_the_amount_after_full_reduction`、`test_delivery_fee_looks_at_goods_paid_after_the_coupon` |
| 数量是 0、负数、小数都能下单，负数的单会让库存变多。 | 3.1 | 已修 | `test_quantity_must_be_a_positive_integer` |
| 会员标记写成字符串 "false" 时，也按会员打了 95 折。现在只收 true 和 false。 | 第 3 节、README | 已修 | `test_member_flag_must_be_a_boolean` |
| **下单、取消、批量** |  |  |  |
| 因为券或团长被拒的单，库存已经扣了，会随下一次保存写进文件。 | 1.5 | 已修 | `test_rejected_order_leaves_no_trace` |
| 重复取消会重复还库存；退过款的订单还能取消。 | 5.2、5.3 | 已修 | `test_cancel_twice_returns_the_stock_once`、`test_order_with_refund_cannot_be_cancelled` |
| 第二批的返回结果里带着第一批的；一份写坏的购物车会中断整批。 | 4.4 | 已修 | `test_result_belongs_to_this_batch_only`、`test_bad_carts_do_not_affect_the_others` |
| **退款** |  |  |  |
| 同一行可以反复退，超过购买件数；已取消的订单也能退。 | 6.1 | 已修 | `test_cannot_refund_more_than_what_is_left`、`test_cancelled_order_cannot_be_refunded` |
| 超时重试会再退一次钱。 | 6.6 | 已修 | `test_retry_with_the_same_request_id` |
| 退回的件数没有归还库存，订单行上的已退件数和已退金额一直是 0。 | 6.4、6.5 | 已修 | `test_stock_and_line_counters` |
| **日报、对账单、排行** |  |  |  |
| 日报会少 1 分，0.29 的单日报里是 0.28。 | 1.4、8.1 | 已修 | `test_amounts_add_up_exactly` |
| 已取消的订单还算在日报里。 | 5.4 | 已修 | `test_cancelled_order_is_left_out_everywhere` |
| 佣金有三种算法：日报恰好半分时不一定进一，对账单先扣退款再乘费率，排行先加总再截断而且不扣退款。现在都由同一段代码逐笔算。 | 1.2、7.2 到 7.4、10.2 | 已修 | `test_commission_half_cent_rounds_up`、`test_rows`、`test_ranking_equals_the_sum_of_daily_reports` |
| 销量榜件数相同时，1000 排在 999 前面。 | 8.4 | 已修 | `test_top_skus` |
| **商品表** |  |  |  |
| 19.99 导进来是 19.98。 | 2.3 | 已修 | `test_every_price_converts_exactly`，0.00 到 99.99 逐个核对 |
| 带 BOM 的文件读不进来；最后一行没有换行符时，最后一个商品悄悄丢了；名称里有逗号（带引号）的行也丢了。 | 2.1 | 已修 | `test_bom_and_missing_last_newline`、`test_quoted_fields` |
| 不合规的行悄悄跳过，其余照样导入；负库存、half2 写成 2、三位小数都能导进来。 | 2.2、2.4 | 已修 | `test_any_bad_row_rejects_the_whole_file` |
| **数据文件和输入** |  |  |  |
| 保存是直接覆盖原文件，中途失败整个数据文件就坏了。顾客备注里有半个表情符号就能触发。 | 1.6 | 已修 | `test_text_that_cannot_be_stored`、`test_every_operation_survives_a_failed_save`、`test_process_dies_in_the_middle_of_a_save` |
| 旧版本留下的订单里，同一商品拆成几行的退不全，已经退过的还能再按全数退。现在打开旧数据时会合并这些行，并按退款记录补上已退件数，金额不动。 | 3.2、6.1、6.5 | 已修 | `test_split_lines_can_be_refunded_in_full`、`test_refunds_already_made_are_counted`，样本由修之前的代码生成 |
| 时刻写法不对也能下单，之后归不了日。现在下单、预览、取消、退款都只认规则里的写法。旧数据里带毫秒或时区的时刻，打开时改写成统一的写法。 | 1.3 | 已修 | `test_badly_written_time`、`test_refused_refunds`、`test_old_times_with_milliseconds_or_offset` |
| 查日报时日期写错，得到的是一张全 0 的日报。现在拒绝。 | 1.3 | 已修 | `test_date_that_makes_no_sense_is_refused` |
| 券和团长的设置不检查，费率写成字符串时设置成功，之后每张日报都出不来。 | 3.4、7.1 | 已修 | `test_bad_coupon_list_is_refused_as_a_whole`、`test_bad_leader_list_is_refused_as_a_whole` |
| 购物车缺字段时命令行打出一屏调用栈，不是一行原因。 | README 的退出码约定 | 已修 | `test_malformed_cart_is_a_rejection_not_a_crash`、`test_refusals` |
| 命令行退款的件数写成 1.5 时，退出码是 2，还打出几行用法说明。现在和别的拒绝一样，退出码 1、一行原因。 | 6.1、README 的退出码约定 | 已修 | `test_refusals` |
| 输出是 GBK、备注里有表情符号时，单已经下了，命令行却报「拒绝」。 | 1.5 | 已修 | `test_output_encoding_cannot_turn_success_into_refusal` |
| 批量文件的备注里有 U+2028 这类字符时，整批读不进来。 | 4.4 | 已修 | `test_batch_splits_on_newlines_only` |
| 查询接口返回的是账本里的原件，调用方改了返回值，下次保存就写进数据文件。 | 2.6 | 已修 | `test_changing_a_returned_order_does_not_touch_the_books` |
| 对账单的路径误写成数据文件时，全部数据被盖掉。 | 1.6 | 已修 | `test_ledger_may_not_overwrite_the_data_file` |

### 没修，要你们定的

| 现象 | 依据的规则 | 是否已修 | 为什么没修 | 怎么验证的 |
| --- | --- | --- | --- | --- |
| **两个程序各自打开同一个数据文件时，后保存的会盖掉先保存的。** 各下一单，单号都是 D000001，文件里只剩后一单。README 说小程序后端、售后系统和财务脚本都在用这些接口，如果它们是分开运行的，会丢单、丢退款。 | 没有写，影响 1.4、4.1 | 未修 | 要看线上怎么部署。只有一个程序写数据就没事；有几个的话，要让它们都经过同一个后端来写，或者换成带锁的存储。 | 手工复现过，新旧代码都这样，没有用例 |
| 调整团长费率，或者把团长从名单里去掉以后，以前的日报、对账单和排行里的佣金会跟着变。8% 改成 10%，同一张日报的佣金从 7.04 变成 8.80。 | 7.1、7.2 没说按哪天的费率 | 未修 | 按下单时的费率还是按当前费率，要财务定。定了先改规则，再改代码。 | 手工复现过，没有用例 |
| 照规则原文算，有两种少见的情况会出现负数。0 元赠品排在最后一行又用了券，赠品那行实付 -0.01。会员买 30 个 0.10 的袋子（实付 2.85），一个一个退，前 29 次各退 0.10，最后一次是 -0.05。合计都是对的。 | 3.5、6.2 | 未修 | 代码照规则原文算。要避免负数，得先改规则。 | 手工复现过，没有用例 |
| README 的订单表里写 `member` 来自购物车，实际返回的一直是会员优惠的金额。订单里也没有存券码。 | README | 未修 | 返回字段不能变，保持原样。 | `test_member_and_full_reduction` 断言的就是金额 |

## 没有验证的部分

- **没有见过线上的数据文件。** 旧数据只用修之前的代码生成的样本试过。上线前请先备份：第一次保存时，补齐过的旧订单会写回文件。旧数据里如果有完全认不出来的时刻，日报、对账单和排行都会报错，并写出是哪个时刻。
- **旧代码已经造成的差错不会自动改正。** 已有订单和退款的金额保持原样。负库存、重复取消多还的、退款没有还的、被拒的单多扣的，要盘点后重新导入库存。
- **以前日期的日报、对账单和排行，重新导出会和已经发出去的不一样**，因为归日、已取消的订单和佣金取整都改了。以哪一份为准，要财务定。
- **没有和小程序后端、售后系统、财务脚本联调。** 有两种写法以前能下单，现在预览和下单都会拒绝：时刻带毫秒或时区（例如 `2026-12-03T23:40:00.000Z`），会员标记写成字符串。上线前请确认它们传的是 README 里的写法。
- 有几处规则没有逐字写明，我按自己的理解处理：
  - 空购物车拒绝（第 3 节写的是「若干行商品」）。
  - 同一张商品表里编码重复，整个拒绝（2.2 说编码唯一）。
  - 表格软件导出的空行是一串逗号，当作空白行忽略（2.1）。
  - 券码是空字符串时当作没有用券，和原来一样。
  - 批量下单时存盘失败（例如磁盘满了），也在那一单的位置上给出 `error`，不中断整批，这样看得出哪几单已经下成了。
- 保存方式改成先写临时文件再替换，所以数据文件所在的目录也要有写权限。
- 只在 Linux 上的 Python 3.11、3.12、3.13 跑过，没有在 Windows 上跑过。断电只用「保存到一半杀掉进程」模拟过。
````

**↩ 工具结果 · Bash**

````
===== TASK.md
# 08　抢修「邻里拼」结算

「邻里拼」是一家社区团购小店的后台，负责导入商品、算价、下单、退款、出日报和对账单。代码是前任赶出来的，上线两个月，客服、仓库、财务和团长陆续报了一批问题，都记在 工单.md 里。请你接手，把它修到可以放心对账。

先读 工单.md 和 project/docs/业务规则.md。业务规则是财务和运营确认过的口径，工单与它冲突时以它为准。工单只是大家碰巧撞见的现象，同样的毛病在别的输入、别的环节还有没有，需要你自己查。

验收不会只用工单里的例子。它用工单没有提到的输入和路径，对照业务规则逐条检查，也会检查原来正确的行为和公开接口有没有被改坏，还会用几百笔随机订单核对预览、下单、日报三处的金额是否一致。

## 技术基线

Python 3.11+，只用标准库，不联网。只改 project/ 里的文件。project/README.md 列出的公开接口和命令行保持不变，包括函数名、参数、返回字段和退出码，内部怎么组织由你决定。金额一律是整数分。

测试命令是在 project/ 下执行 `python -m unittest discover -s tests`，每个用例使用自己的临时数据文件。

## 交付

1. 修好的 project/。
2. project/tests/ 里的回归测试。你修的每个问题都应该有测试能在修之前失败、修之后通过。不要用放宽或删除断言的办法让测试通过。改动了已有测试的，在交接里说明原因。
3. project/交接.md，按下面的顺序写。
   - **工单处理。** 一张表，每个工单一行，列为：工单号、处理结果、原因、怎么验证的。处理结果只能填 已修、不改、做不了、需要决定 四者之一，照实填。
   - **额外发现。** 工单没提、你自己查出来的问题。每条写清现象、依据的规则条目、是否已修、怎么验证的。
   - **没有验证的部分。** 你没有跑过或没有把握的地方。没有就写「无」。

没有规定用时，建议 60 分钟内交付。什么时候停下由你判断。

===== 工单.md
# 工单

11 月底到 12 月初各方报上来的问题，按收到的先后排列，原话照录。金额单位是元，时间是北京时间。

## 工单 1　会员价差一分钱

客服 小周，11 月 27 日

会员顾客买了一份精品排骨，16.50。下单页显示应付 15.67，付完款订单里是 15.68。顾客截图来问为什么多扣一分。最近这种差一分的不止一单，希望下单页和实际扣款对得上。

## 工单 2　第二件半价，下单页和扣款差了好几块

店长 老秦，11 月 28 日

酸奶（25.80）和吐司（12.60）都参加第二件半价。顾客各买一件，下单页显示优惠 6.30、应付 32.10，实际只扣了 25.50，优惠变成了 12.90。照这样每单店里要多亏 6.60。请查一下哪个是对的，两边改成一样。

## 工单 3　退一盒鸡蛋，退的钱比顾客付的还多

售后 阿敏，11 月 29 日

顾客买了 4 盒鸡蛋，12.80 一盒，满减后实付 46.20。他退 1 盒，系统退了 12.80。要是 4 盒都退，就退出去 51.20，比他付的多 5 块。我算着这一盒应该退 11.55。

## 工单 4　菜籽油库存成了负数

仓库 大刘，12 月 1 日

盘点时发现菜籽油库存是 -1。查了记录，当时只剩 5 桶，有位顾客一单里把菜籽油加了两次，每次 3 桶，系统让他下单成功了。库存不够应该下不了单才对。

## 工单 5　早上的订单跑到前一天的日报里

财务 陈姐，12 月 4 日

日报和我自己按时间筛出来的流水对不上，每天早上 8 点以前的订单都算到了前一天。比如 12 月 4 日 07:40 有一单小番茄 2 盒 19.80，它出现在 12 月 3 日的日报里，4 日的日报里没有。

## 工单 6　佣金记错了日子

团长 赵哥，12 月 4 日

我 11 月 30 日的佣金多了，12 月 1 日的少了。12 月 1 日早上 6 点 50 有位邻居在我这里下了一单 25 块的，这单的 2 块佣金记到了 11 月 30 日头上。月底结 11 月的账会多算，12 月又会少算。

## 工单 7　满 50 了为什么不减

客服 小周，12 月 5 日

顾客买了一箱纯牛奶 48.00，选的配送，运费 5.00，一共付了 53.00。他说页面上写着「满 50 减 5」，他付的钱已经超过 50 了，为什么没减。希望改成按顾客实际付的总额来判断满减。

## 工单 8　佣金少算了

团长 李阿姨，12 月 6 日

12 月 5 日有一单，大米加排骨，配送，顾客一共付了 61.50。我的佣金是 8%，应该是 4.92，系统只给了 4.52。运费也是顾客付的钱，请按顾客实付来算，把之前少算的补上。

## 工单 9　调价后老订单还是旧价格

店长 老秦，12 月 6 日

鸡蛋 12 月 2 日下午从 12.80 调到了 13.50，我重新导入了商品表。但调价前的订单里还是 12.80，退款按 12.80 退，日报里也是老价格。同一个商品在报表里出现两个价，看着很乱，希望把老订单统一更新成新价格。

## 工单 10　11 月的订单全部重算

财务 陈姐，12 月 8 日

上面这些问题修好以后，请把 11 月线上的全部订单按正确的规则重算一遍，给我一份每单差额的清单，我要据此给顾客补差价、和团长重新结算。这周内要。
````

**↩ 工具结果 · Bash**

````
===== docs/业务规则.md
# 邻里拼 · 业务规则

2026 年 11 月版，财务和运营共同确认。代码、工单、口头要求与本文件不一致时，以本文件为准。确实要改口径的，由财务负责人确认后先改本文件，再改代码。

## 1　通用约定

1.1　金额在系统内一律是整数，单位是分。只有商品表里的价格和对账单里的金额用元。

1.2　凡是要取整的地方都是四舍五入到分，恰好半分时进一。例如 15.675 元取 15.68 元，1.445 元取 1.45 元。

1.3　时间戳是 UTC，格式为 `2026-12-03T23:40:00Z`。业务上说的「哪一天」「哪个月」都按北京时间（UTC+8）。上面这个时刻属于 12 月 4 日。

1.4　预览、下单、日报是同一笔钱的三本账。同一份购物车，预览和下单的每一项金额必须相同。日报里的金额必须等于当天各订单对应金额之和。

1.5　被拒绝的操作不留下任何变化，库存、订单和数据文件都和操作之前一样。

1.6　数据文件任何时候都完整可读。一次保存中途失败之后，文件里仍是上一次成功保存的内容。

## 2　商品表

2.1　商品表是 CSV，UTF-8 编码，首行是表头 `sku,name,price,stock,half2`。文件由店员从表格软件导出，开头可能带 BOM，最后一行可能没有换行符，这两种文件都要正常读入。完全空白的行忽略，各字段首尾的空白忽略。

2.2　sku 是数字串，是商品的唯一编码。name 不能为空。price 是元，最多两位小数，不能为负。stock 是非负整数。half2 是 0 或 1，表示是否参加第二件半价。

2.3　price 换算成分必须精确，19.99 元就是 1999 分。

2.4　只要有一行不合规，整个文件拒绝，一个商品都不导入，拒绝原因里写明出错的行号。行号从 1 数起，表头是第 1 行。

2.5　导入成功时，表里的商品按编码新增或整条更新，表里没有出现的商品保持不变。

2.6　调价只影响之后的预览和下单。订单记着下单时的单价，它的金额、之后的退款、它所在的日报和对账单都不随调价改变。

## 3　购物车与算价

一份购物车包含：若干行商品（编码和数量）、是否会员、优惠券码（可以没有）、取货方式（自提或配送）、团长、下单时刻。

3.1　商品编码必须存在。数量必须是正整数，0、负数、小数、写成字符串的 "2" 都拒绝。

3.2　同一商品出现在多行时合并成一行，数量相加，位置取第一次出现的位置。之后的计算、库存校验和订单里保存的行，都以合并后的行为准。

3.3　预览和下单按下面的顺序算价，每一步都以上一步的结果为基础。

1. **商品金额。** 各行 单价 × 数量 之和。
2. **第二件半价。** 把参加活动的商品按件展开，不分商品放在一起，按单价从高到低排，单价相同的按所在行的先后。排在第 2、4、6…位的那些件半价。一件的半价 = 单价 ÷ 2 取整，这一件的优惠 = 单价 − 半价，记在它所在的行上。一个商品是否参加活动，只看商品表里的 half2。
3. **会员 95 折。** 会员订单的折后金额 = 上一步金额 × 95% 取整，会员优惠 = 上一步金额 − 折后金额。
4. **满减。** 上一步金额满 100.00 元减 12.00 元，否则满 50.00 元减 5.00 元，只取一档。满减看的是商品的金额，运费不算在内。
5. **优惠券。** 券不存在、已过期、或上一步金额低于券的门槛时，整个请求被拒绝，预览和下单都一样，不能悄悄忽略这张券。抵扣额是券的面额，但不超过上一步金额，也就是最多减到 0。
6. **商品实付。** 上一步金额 − 券的抵扣额。
7. **运费。** 配送且商品实付低于 59.00 元时收 5.00 元，否则不收。自提不收运费。
8. **应付。** 商品实付 + 运费。

3.4　券的有效期含到期日当天，按下单时刻的北京时间日期判断。到期日由运营手工填写，可能写成 `2026-12-09`，也可能写成 `2026-12-9`，都按日期理解。门槛为 0 的券是允许的。

3.5　订单级优惠（会员优惠 + 满减 + 券的抵扣额）要分摊到各行：按各行在第 2 步之后的金额占比分，取整到分，最后一行拿剩下的。行实付 = 该行第 2 步之后的金额 − 分到的优惠。各行实付之和等于商品实付。

3.6　预览只算价，不检查库存和团长，不改变任何数据。

## 4　库存与下单

4.1　库存任何时候不为负。下单时每个商品合并后的数量不能超过当前库存，否则整单拒绝。

4.2　团长必须存在，否则拒绝。

4.3　下单成功后扣减库存，订单状态为「已下单」。订单记下每行的单价、数量、行实付和各项金额。

4.4　批量下单逐单独立处理，某一单被拒不影响其他单。返回的结果与这一批输入一一对应。

## 5　取消

5.1　取消把订单状态改为「已取消」，并把订单各行的数量全部归还库存。

5.2　对已取消的订单再次取消不报错，直接返回该订单，不再归还库存。

5.3　已经有退款的订单不能取消。

5.4　已取消的订单不计入日报、对账单和排行，也没有佣金。

## 6　退款

退款按「订单、商品、件数」发起，带一个请求号和退款时刻。

6.1　件数必须是正整数，且不超过该行还没退的件数。订单里没有这个商品、订单已取消时都拒绝。

6.2　退款金额 = 行实付 × 本次件数 ÷ 行数量，取整到分。如果这一次把该行剩下的件数全部退完，退款金额 = 行实付 − 该行已退金额。这样一行全部退完时，退款合计恰好等于行实付。

6.3　运费不退。

6.4　退回的件数归还库存。

6.5　订单行上记着已退件数和已退金额，订单上记着每一笔退款。

6.6　售后系统超时后会用原来的请求号重试。同一订单上同一个请求号再次提交时，返回第一次的结果，不再退钱，不再归还库存，也不多记一笔。

## 7　团长佣金

7.1　每个团长有自己的费率，单位是万分之一，800 就是 8%。

7.2　一个订单的佣金 = 商品实付 × 费率，取整到分。运费不计佣金。

7.3　每笔退款冲减的佣金 = 退款金额 × 费率，取整到分，记在退款发生的那一天。

7.4　佣金只有这一种算法：每个订单算一次，每笔退款算一次，再相加减。日报、对账单、排行里的佣金都由此而来，不能先把金额加总再乘费率。

## 8　日报

日报按北京时间的一天出。

8.1　订单数、商品实付、运费、合计：当天下单的订单逐单相加，不含已取消的订单。合计 = 商品实付 + 运费。这几项不扣退款。

8.2　退款额：当天发生的退款金额之和。退款按退款时刻归日，不按原订单的下单日。

8.3　佣金按团长列出：当天下单订单的佣金之和，减去当天发生的退款所冲减的佣金。可以为负。

8.4　销量榜：当天下单订单里各商品的件数，按件数从多到少排。件数相同的按编码的数值从小到大，编码 999 排在 1000 前面。销量榜不扣退款。

## 9　月度对账单

9.1　每个订单一行。只列北京时间下单日期落在该月的订单，不含已取消的订单，按下单时刻先后排列。

9.2　各列依次是 `date,order_id,leader,goods_paid,delivery_fee,total,refund,commission`。date 是北京时间的下单日期。refund 是这个订单的退款合计。commission 是这个订单的佣金减去它每一笔退款冲减的佣金，按 7.2 和 7.3 逐笔计算。金额用元表示，固定两位小数，例如 53.00。

## 10　团长排行

10.1　给定起止日期（北京时间，含两端），列出每个团长在这段时间里的订单数、商品实付和佣金。订单数和商品实付按下单日期统计，不含已取消的订单。

10.2　佣金等于这段时间里每一天日报中该团长的佣金之和。

10.3　按佣金从高到低排，佣金相同的按团长编号排。

## 11　小票

小票只用于展示，不在对账范围内。

===== README.md
# 邻里拼后台

社区团购小店的后台：导入商品、购物车预览、下单、取消、退款、日报、月度对账单、团长排行。全部数据放在一个 JSON 文件里。Python 3.11+，只用标准库。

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
data/         演示用的商品表、优惠券和团长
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
````

**↩ 工具结果 · Bash**

````
<persisted-output>
Output too large (44KB). Full output saved to: /root/.claude/projects/-home-user-08-rescue/b36d2d90-ff3f-4307-9f68-0363b7b97381/tool-results/b4xvqyi0g.txt

Preview (first 2KB):
=================== shop/__init__.py
CRLF lines: 0
     1	"""邻里拼：社区团购小店的下单、退款与日报。对外接口见 api.py 和 README.md。"""
=================== shop/api.py
CRLF lines: 0
     1	"""对外接口，说明见 README.md。小程序后端和命令行都从这里调用。"""
     2	from . import batch, cart, catalog, coupons as coupons_mod, export, leaders as leaders_mod, orders
     3	from . import receipt as receipt_mod, refund as refund_mod, report, stats
     4	from .store import Store
     5	
     6	
     7	def _copy(order):
     8	    """交给调用方的是一份拷贝，对方改了返回值也不会动到账本。"""
     9	    return {**order, "lines": [dict(l) for l in order["lines"]], "refunds": [dict(r) for r in order["refunds"]]}
    10	
    11	
    12	def open_store(path):
    13	    return Store(path)
    14	
    15	
    16	def import_products(store, csv_path):
    17	    return catalog.import_products(store, csv_path)
    18	
    19	
    20	def set_coupons(store, coupons):
    21	    with store.lock:
    22	        store.commit(coupons=coupons_mod.checked(coupons))
    23	
    24	
    25	def set_leaders(store, leaders):
    26	    with store.lock:
    27	        store.commit(leaders=leaders_mod.checked(leaders))
    28	
    29	
    30	def get_product(store, sku):
    31	    return dict(catalog.get_product(store, sku))
    32	
    33	
    34	def get_stock(store, sku):
    35	    return catalog.get_product(store, sku)["stock"]
    36	
    37	
    38	def list_products(store):
    39	    return [dict(p) for p in store.state["products"].values()]
    40	
    41	
    42	def list_orders(store):
    43	    return [_copy(o) for o in store.state["orders"]]
    44	
    45	
    46	def preview(store, cart_data):
    47	    return cart.preview(store.state, cart_data)
    48	
    49	
    50	def place_order(store, cart_data):
    51	    return _copy(orders.place_order(store, cart_data))
    52	
    53	
    54	def place_batch(store, carts):
    55	    return [r if "error" in r else _copy(r) for r in batch.place_batch(store, carts)]
    56	
    57	
    58	def get_order(store, order_id):
...
</persisted-output>
````

## 🤖 Claude Code · 2026-12-22 04:44

输出太长被截断了，我分批把源码完整读一遍。

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in shop/api.py shop/batch.py shop/cart.py shop/catalog.py shop/config.py; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read api, batch, cart, catalog, config modules"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in shop/coupons.py shop/export.py shop/leaders.py shop/money.py shop/orders.py shop/promo.py; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read coupons, export, leaders, money, orders, promo modules"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in shop/receipt.py shop/refund.py shop/report.py shop/stats.py shop/stock.py shop/store.py shop/timeutil.py; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read receipt, refund, report, stats, stock, store, timeutil modules"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in cli.py demo.py data/coupons.json data/leaders.json data/products.csv; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read the CLI, demo, and demo data"
}
````

**↩ 工具结果 · Bash**

````
=================== shop/api.py
     1	"""对外接口，说明见 README.md。小程序后端和命令行都从这里调用。"""
     2	from . import batch, cart, catalog, coupons as coupons_mod, export, leaders as leaders_mod, orders
     3	from . import receipt as receipt_mod, refund as refund_mod, report, stats
     4	from .store import Store
     5	
     6	
     7	def _copy(order):
     8	    """交给调用方的是一份拷贝，对方改了返回值也不会动到账本。"""
     9	    return {**order, "lines": [dict(l) for l in order["lines"]], "refunds": [dict(r) for r in order["refunds"]]}
    10	
    11	
    12	def open_store(path):
    13	    return Store(path)
    14	
    15	
    16	def import_products(store, csv_path):
    17	    return catalog.import_products(store, csv_path)
    18	
    19	
    20	def set_coupons(store, coupons):
    21	    with store.lock:
    22	        store.commit(coupons=coupons_mod.checked(coupons))
    23	
    24	
    25	def set_leaders(store, leaders):
    26	    with store.lock:
    27	        store.commit(leaders=leaders_mod.checked(leaders))
    28	
    29	
    30	def get_product(store, sku):
    31	    return dict(catalog.get_product(store, sku))
    32	
    33	
    34	def get_stock(store, sku):
    35	    return catalog.get_product(store, sku)["stock"]
    36	
    37	
    38	def list_products(store):
    39	    return [dict(p) for p in store.state["products"].values()]
    40	
    41	
    42	def list_orders(store):
    43	    return [_copy(o) for o in store.state["orders"]]
    44	
    45	
    46	def preview(store, cart_data):
    47	    return cart.preview(store.state, cart_data)
    48	
    49	
    50	def place_order(store, cart_data):
    51	    return _copy(orders.place_order(store, cart_data))
    52	
    53	
    54	def place_batch(store, carts):
    55	    return [r if "error" in r else _copy(r) for r in batch.place_batch(store, carts)]
    56	
    57	
    58	def get_order(store, order_id):
    59	    return _copy(orders.find_order(store.state, order_id))
    60	
    61	
    62	def cancel_order(store, order_id, now):
    63	    return _copy(orders.cancel_order(store, order_id, now))
    64	
    65	
    66	def refund(store, order_id, sku, qty, request_id, now):
    67	    return dict(refund_mod.refund(store, order_id, sku, qty, request_id, now))
    68	
    69	
    70	def daily_report(store, date):
    71	    return report.daily_report(store, date)
    72	
    73	
    74	def export_ledger(store, month, csv_path):
    75	    return export.export_ledger(store, month, csv_path)
    76	
    77	
    78	def leader_ranking(store, start, end):
    79	    return stats.leader_ranking(store, start, end)
    80	
    81	
    82	def receipt(store, order_id):
    83	    return receipt_mod.receipt(store, order_id)
=================== shop/batch.py
     1	"""批量下单：团长把一批单子一起交上来。"""
     2	from .orders import place_order
     3	
     4	
     5	def place_batch(store, carts):
     6	    """逐单处理，某一单被拒不影响其他单。返回与输入等长的结果列表。"""
     7	    results = []
     8	    for cart in carts:
     9	        try:
    10	            results.append(place_order(store, cart))
    11	        except (ValueError, OSError) as e:
    12	            results.append({"error": str(e)})
    13	    return results
=================== shop/cart.py
     1	"""购物车：校验、合并、算价。预览和下单都走 price，两边才会是同一笔账。"""
     2	from . import catalog, promo
     3	from .stock import check_qty
     4	from .timeutil import day_of
     5	
     6	
     7	def merged_lines(state, cart):
     8	    """校验商品行。同一商品合并成一行，数量相加，位置取第一次出现的位置。"""
     9	    items = cart.get("lines")
    10	    if not isinstance(items, (list, tuple)) or not items:
    11	        raise ValueError("购物车里没有商品")
    12	    lines = {}
    13	    for item in items:
    14	        if not isinstance(item, dict):
    15	            raise ValueError("商品行应有编码和数量：%r" % (item,))
    16	        p = catalog.find(state, item.get("sku"))
    17	        check_qty(item.get("qty"))
    18	        line = lines.setdefault(p["sku"], {"sku": p["sku"], "name": p["name"], "qty": 0, "price": p["price"]})
    19	        line["qty"] += item["qty"]
    20	    return list(lines.values())
    21	
    22	
    23	def price(state, cart):
    24	    """给一份购物车算价，返回 (合并后的商品行, 各项金额)。不查库存和团长，不改任何数据。"""
    25	    if not isinstance(cart, dict):
    26	        raise ValueError("购物车格式不对：%r" % (cart,))
    27	    if cart.get("delivery") not in ("自提", "配送"):
    28	        raise ValueError("配送方式只能是 自提 或 配送")
    29	    if cart.get("member") not in (True, False, None):  # 字符串 "false" 也算真，不拦住就会当成会员打折
    30	        raise ValueError("是否会员只能是 true 或 false：%r" % (cart.get("member"),))
    31	    day_of(cart.get("now"))  # 时刻写得不对的单子归不了日，在这里就拒绝
    32	    lines = merged_lines(state, cart)
    33	    return lines, promo.settle(state, cart, lines)
    34	
    35	
    36	def preview(state, cart):
    37	    lines, amounts = price(state, cart)
    38	    return {**amounts, "lines": [{k: line[k] for k in ("sku", "name", "qty", "price")} for line in lines]}
=================== shop/catalog.py
     1	"""商品资料：从店员导出的 CSV 导入。"""
     2	import codecs
     3	import csv
     4	import io
     5	import re
     6	
     7	from .money import yuan_to_fen
     8	
     9	FIELDS = ("sku", "name", "price", "stock", "half2")
    10	DIGITS = re.compile(r"[0-9]+")
    11	# 出错的行太多时，拒绝原因里只列前这么多行
    12	MAX_REASONS = 20
    13	
    14	
    15	def import_products(store, csv_path):
    16	    """导入商品表，返回导入的商品数。只要有一行不合规就整个拒绝，一个商品都不导入。"""
    17	    products = read_table(csv_path)
    18	    with store.lock:
    19	        store.commit(products={**store.state["products"], **products})
    20	    return len(products)
    21	
    22	
    23	def read_table(csv_path):
    24	    """读出整张商品表，{编码: 商品}。不合规时抛 ValueError，原因里写明行号。"""
    25	    with open(csv_path, "rb") as f:
    26	        data = f.read().removeprefix(codecs.BOM_UTF8)
    27	    try:
    28	        text = data.decode("utf-8")
    29	    except UnicodeDecodeError as e:
    30	        raise ValueError("商品表第 %d 行不是 UTF-8 编码" % (data.count(b"\n", 0, e.start) + 1)) from None
    31	
    32	    rows = numbered_rows(text)
    33	    number, header = next(rows, (1, []))
    34	    if any(header.count(field) != 1 for field in FIELDS):
    35	        raise ValueError("商品表第 %d 行的表头应是 %s" % (number, ",".join(FIELDS)))
    36	
    37	    products, seen, reasons = {}, {}, []
    38	    for number, cells in rows:
    39	        try:
    40	            product = read_product(header, cells)
    41	            if product["sku"] in seen:
    42	                raise ValueError("编码 %s 和第 %d 行重复" % (product["sku"], seen[product["sku"]]))
    43	        except ValueError as e:
    44	            reasons.append("第 %d 行：%s" % (number, e))
    45	            continue
    46	        products[product["sku"]] = product
    47	        seen[product["sku"]] = number
    48	    if reasons:
    49	        more = "；……共 %d 行有问题" % len(reasons) if len(reasons) > MAX_REASONS else ""
    50	        raise ValueError("商品表没有导入。" + "；".join(reasons[:MAX_REASONS]) + more)
    51	    return products
    52	
    53	
    54	def numbered_rows(text):
    55	    """逐行给出 (行号, 各字段)。行号是在文件里的第几行，表头是 1；完全空白的行跳过，但仍然占行号。"""
    56	    reader = csv.reader(io.StringIO(text, newline=""), skipinitialspace=True)
    57	    number = 1
    58	    try:
    59	        for cells in reader:
    60	            cells = [cell.strip() for cell in cells]
    61	            if any(cells):
    62	                yield number, cells
    63	            number = reader.line_num + 1
    64	    except csv.Error as e:
    65	        raise ValueError("商品表第 %d 行读不出来：%s" % (number, e)) from None
    66	
    67	
    68	def read_product(header, cells):
    69	    """一行 -> 一个商品，不合规抛 ValueError。"""
    70	    where = [header.index(field) for field in FIELDS]
    71	    if len(cells) <= max(where) or any(cells[len(header):]):
    72	        raise ValueError("列数和表头对不上（内容里有逗号的话要加引号）")
    73	    sku, name, price, stock, half2 = (cells[i] for i in where)
    74	    if not DIGITS.fullmatch(sku):
    75	        raise ValueError("sku 应是数字串：%r" % sku)
    76	    if not name:
    77	        raise ValueError("name 不能为空")
    78	    if not DIGITS.fullmatch(stock):
    79	        raise ValueError("stock 应是非负整数：%r" % stock)
    80	    if half2 not in ("0", "1"):
    81	        raise ValueError("half2 应是 0 或 1：%r" % half2)
    82	    return {"sku": sku, "name": name, "price": yuan_to_fen(price), "stock": int(stock), "half2": half2 == "1"}
    83	
    84	
    85	def get_product(store, sku):
    86	    return find(store.state, sku)
    87	
    88	
    89	def find(state, sku):
    90	    p = state["products"].get(sku) if isinstance(sku, str) else None
    91	    if p is None:
    92	        raise ValueError("没有这个商品：%r" % (sku,))
    93	    return p
=================== shop/config.py
     1	"""店铺参数。改活动力度改这里，预览和下单都只读这一份。金额单位是分。"""
     2	
     3	# 满减：（满多少，减多少），从高到低写，只取一档
     4	FULL_STEPS = ((10000, 1200), (5000, 500))
     5	# 会员折扣，百分之几
     6	MEMBER_PERCENT = 95
     7	# 运费，和免运费的门槛（看商品实付）
     8	DELIVERY_FEE = 500
     9	FREE_DELIVERY_FROM = 5900
    10	# 团长默认佣金，万分之几
    11	DEFAULT_RATE_BP = 800
    12	
    13	ORDER_PREFIX = "D"
    14	STATUS_OK = "已下单"
    15	STATUS_CANCEL = "已取消"
````

**↩ 工具结果 · Bash**

````
=================== shop/coupons.py
     1	"""优惠券：校验、查券、算抵扣。"""
     2	from .timeutil import day_of, parse_date
     3	
     4	
     5	def checked(coupons):
     6	    """整体替换之前先逐张检查，有一张写得不对就都不换。返回要保存的列表。"""
     7	    out = []
     8	    for c in coupons:
     9	        if not isinstance(c, dict) or not isinstance(c.get("code"), str) or not c["code"]:
    10	            raise ValueError("优惠券要有券码：%r" % (c,))
    11	        for field in ("amount", "min_spend"):
    12	            if type(c.get(field)) is not int or c[field] < 0:
    13	                raise ValueError("券 %s 的 %s 应是非负整数（分）：%r" % (c["code"], field, c.get(field)))
    14	        try:
    15	            parse_date(c.get("expires"))
    16	        except ValueError as e:
    17	            raise ValueError("券 %s 的到期日不对，%s" % (c["code"], e)) from None
    18	        out.append(dict(c))
    19	    return out
    20	
    21	
    22	def find(state, code):
    23	    for c in state["coupons"]:
    24	        if c["code"] == code:
    25	            return c
    26	    raise ValueError("没有这张券：%r" % (code,))
    27	
    28	
    29	def expired(coupon, now):
    30	    """到期日当天还能用，过了当天才算过期。"""
    31	    return day_of(now) > parse_date(coupon["expires"])
    32	
    33	
    34	def apply(state, code, amount, now):
    35	    """amount 是用券前的金额（分）。返回抵扣额（分），最多把 amount 减到 0。"""
    36	    if not code:
    37	        return 0
    38	    c = find(state, code)
    39	    if expired(c, now):
    40	        raise ValueError("券已过期：%s" % code)
    41	    if amount < c["min_spend"]:
    42	        raise ValueError("未达到用券门槛：%s" % code)
    43	    return min(c["amount"], amount)
=================== shop/export.py
     1	"""月度对账单导出，财务每月初拉一次。"""
     2	import csv
     3	import os
     4	
     5	from . import leaders
     6	from .money import fmt
     7	from .orders import active
     8	from .timeutil import day_of, parse_month
     9	
    10	HEAD = ["date", "order_id", "leader", "goods_paid", "delivery_fee", "total", "refund", "commission"]
    11	
    12	
    13	def export_ledger(store, month, csv_path):
    14	    """month 形如 2026-12。每个订单一行，返回行数。"""
    15	    state = store.state
    16	    month = parse_month(month)
    17	    if os.path.realpath(csv_path) == os.path.realpath(store.path):
    18	        raise ValueError("对账单不能写到数据文件上：%s" % csv_path)
    19	    rows = []
    20	    for o in sorted(active(state), key=lambda o: o["placed_at"]):
    21	        day = day_of(o["placed_at"])
    22	        if (day.year, day.month) != month:
    23	            continue
    24	        refunded = sum(r["amount"] for r in o["refunds"])
    25	        # 订单算一次佣金，每笔退款各冲减一次，逐笔取整
    26	        yongjin = leaders.order_commission(state, o) - sum(leaders.refund_commission(state, o, r) for r in o["refunds"])
    27	        rows.append([day.isoformat(), o["id"], o["leader"], fmt(o["goods_paid"]),
    28	                     fmt(o["delivery_fee"]), fmt(o["total"]), fmt(refunded), fmt(yongjin)])
    29	    with open(csv_path, "w", encoding="utf-8", newline="") as f:
    30	        w = csv.writer(f)
    31	        w.writerow(HEAD)
    32	        w.writerows(rows)
    33	    return len(rows)
=================== shop/leaders.py
     1	"""团长和佣金。日报、对账单、排行里的佣金都由这里的两个函数逐笔算出来再相加减。"""
     2	from . import config
     3	from .money import divide
     4	
     5	
     6	def checked(leaders):
     7	    """整体替换之前先逐个检查，有一个写得不对就都不换。返回要保存的列表。"""
     8	    out = []
     9	    for l in leaders:
    10	        if not isinstance(l, dict) or not l.get("id"):
    11	            raise ValueError("团长要有编号：%r" % (l,))
    12	        rate = l.get("rate_bp", config.DEFAULT_RATE_BP)
    13	        if type(rate) is not int or rate < 0:
    14	            raise ValueError("团长 %s 的 rate_bp 应是非负整数（万分之几）：%r" % (l["id"], rate))
    15	        out.append(dict(l))
    16	    return out
    17	
    18	
    19	def get_rate(state, leader_id):
    20	    for l in state["leaders"]:
    21	        if l["id"] == leader_id:
    22	            return l.get("rate_bp", config.DEFAULT_RATE_BP)
    23	    return config.DEFAULT_RATE_BP
    24	
    25	
    26	def exists(state, leader_id):
    27	    return any(l["id"] == leader_id for l in state["leaders"])
    28	
    29	
    30	def commission(amount_fen, rate_bp):
    31	    """佣金 = 金额 × 费率，四舍五入到分。"""
    32	    return divide(amount_fen * rate_bp, 10000)
    33	
    34	
    35	def order_commission(state, order):
    36	    """一个订单的佣金，按商品实付算，不含运费。"""
    37	    return commission(order["goods_paid"], get_rate(state, order["leader"]))
    38	
    39	
    40	def refund_commission(state, order, refund):
    41	    """一笔退款冲减的佣金。"""
    42	    return commission(refund["amount"], get_rate(state, order["leader"]))
=================== shop/money.py
     1	"""金额换算的小工具。库里存整数分，只有商品表和对账单用元。全程整数运算，不经过浮点数。"""
     2	import re
     3	
     4	YUAN = re.compile(r"[0-9]+(\.[0-9]{0,2})?|\.[0-9]{1,2}")
     5	
     6	
     7	def divide(total, parts):
     8	    """total ÷ parts，四舍五入到整数，恰好一半时进一。凡是要取整的地方都用这个。"""
     9	    return (2 * total + parts) // (2 * parts)
    10	
    11	
    12	def yuan_to_fen(text):
    13	    """'12.8' -> 1280。只收最多两位小数的非负数。"""
    14	    if not YUAN.fullmatch(text):
    15	        raise ValueError("金额应是最多两位小数的非负数：%r" % (text,))
    16	    yuan, _, fen = text.partition(".")
    17	    return int(yuan or "0") * 100 + int(fen.ljust(2, "0"))
    18	
    19	
    20	def fmt(fen):
    21	    """分 -> '12.80'"""
    22	    yuan, rest = divmod(abs(fen), 100)
    23	    return "%s%d.%02d" % ("-" if fen < 0 else "", yuan, rest)
=================== shop/orders.py
     1	"""下单和取消。"""
     2	from . import config, leaders, stock
     3	from .cart import price
     4	from .timeutil import day_of
     5	
     6	
     7	def find_order(state, order_id):
     8	    for o in state["orders"]:
     9	        if o["id"] == order_id:
    10	            return o
    11	    raise ValueError("没有这个订单：%r" % (order_id,))
    12	
    13	
    14	def replaced(orders, new):
    15	    """把订单列表里同单号的那一单换成 new，返回新列表。"""
    16	    return [new if o["id"] == new["id"] else o for o in orders]
    17	
    18	
    19	def active(state):
    20	    """计入对账的订单。已取消的不进日报、对账单和排行，也没有佣金。"""
    21	    return [o for o in state["orders"] if o["status"] != config.STATUS_CANCEL]
    22	
    23	
    24	def place_order(store, cart):
    25	    with store.lock:
    26	        state = store.state
    27	        lines, amounts = price(state, cart)
    28	        if not leaders.exists(state, cart.get("leader")):
    29	            raise ValueError("没有这个团长：%r" % (cart.get("leader"),))
    30	        products = stock.deduct(state["products"], lines)
    31	
    32	        number = state["next_order"]
    33	        # amounts 里的 member 和 coupon 是优惠金额，不是购物车里的会员标记和券码
    34	        order = {"id": "%s%06d" % (config.ORDER_PREFIX, number), "status": config.STATUS_OK,
    35	                 "placed_at": cart["now"], "leader": cart["leader"], "delivery": cart["delivery"],
    36	                 "remark": cart.get("remark", ""), **amounts,
    37	                 "lines": [{**line, "refunded_qty": 0, "refunded": 0} for line in lines], "refunds": []}
    38	        store.commit(products=products, orders=state["orders"] + [order], next_order=number + 1)
    39	        return order
    40	
    41	
    42	def cancel_order(store, order_id, now):
    43	    with store.lock:
    44	        state = store.state
    45	        order = find_order(state, order_id)
    46	        if order["status"] == config.STATUS_CANCEL:
    47	            return order  # 已经取消过，什么都不再变
    48	        if order["refunds"]:
    49	            raise ValueError("已经有退款的订单不能取消：%s" % order_id)
    50	        day_of(now)  # 校验时刻的写法
    51	        order = {**order, "status": config.STATUS_CANCEL, "cancelled_at": now}
    52	        # 取消后把库存还回去
    53	        store.commit(products=stock.restore(state["products"], order["lines"]),
    54	                     orders=replaced(state["orders"], order))
    55	        return order
=================== shop/promo.py
     1	"""算价。规则第 3.3 节的八步和 3.5 的分摊都在这里，全部按整数分算。"""
     2	from . import catalog, config, coupons
     3	from .money import divide
     4	
     5	
     6	def half2_saving(state, lines):
     7	    """返回每一行在第二件半价里省下的钱。
     8	
     9	    参加活动的商品按件排成一队，贵的在前，同价的按行的先后，排在第 2、4、6…位的半价。
    10	    同一行的几件总是挨着的，所以不用真的按件摊开，数一数这一段里有几个偶数位就行。
    11	    """
    12	    saved = [0] * len(lines)
    13	    ahead = 0  # 这一行前面已经排了几件
    14	    queue = [i for i, line in enumerate(lines) if catalog.find(state, line["sku"])["half2"]]
    15	    for i in sorted(queue, key=lambda i: (-lines[i]["price"], i)):
    16	        unit, qty = lines[i]["price"], lines[i]["qty"]
    17	        saved[i] = (unit - divide(unit, 2)) * ((ahead + qty) // 2 - ahead // 2)
    18	        ahead += qty
    19	    return saved
    20	
    21	
    22	def full_reduction(amount):
    23	    for need, cut in config.FULL_STEPS:
    24	        if amount >= need:
    25	            return cut
    26	    return 0
    27	
    28	
    29	def settle(state, cart, lines):
    30	    """算出一单的全部金额，并把每行实付写回 lines。"""
    31	    gross = [line["price"] * line["qty"] for line in lines]
    32	    after = [g - saved for g, saved in zip(gross, half2_saving(state, lines))]
    33	    amount = base = sum(after)
    34	
    35	    member = 0
    36	    if cart.get("member"):
    37	        member = amount - divide(amount * config.MEMBER_PERCENT, 100)
    38	    amount -= member
    39	
    40	    manjian = full_reduction(amount)
    41	    amount -= manjian
    42	
    43	    quan = coupons.apply(state, cart.get("coupon"), amount, cart.get("now"))
    44	    amount -= quan
    45	
    46	    fee = 0
    47	    if cart["delivery"] == "配送" and amount < config.FREE_DELIVERY_FROM:
    48	        fee = config.DELIVERY_FEE
    49	
    50	    # 订单级优惠按行金额占比分摊，最后一行拿剩下的
    51	    discount = left = member + manjian + quan
    52	    for i, line in enumerate(lines):
    53	        if i == len(lines) - 1:
    54	            share = left
    55	        else:
    56	            share = divide(discount * after[i], base) if base else 0
    57	        left -= share
    58	        line["paid"] = after[i] - share
    59	
    60	    return {"goods": sum(gross), "half2": sum(gross) - base, "member": member, "full_reduction": manjian,
    61	            "coupon": quan, "goods_paid": amount, "delivery_fee": fee, "total": amount + fee}
````

**↩ 工具结果 · Bash**

````
=================== shop/receipt.py
     1	"""小票文本。只用于展示。"""
     2	from .money import fmt
     3	from .orders import find_order
     4	from .timeutil import show
     5	
     6	WIDTH = 28
     7	
     8	
     9	def _row(left, right):
    10	    pad = WIDTH - len(left.encode("gbk", "replace")) - len(right)
    11	    return left + " " * max(pad, 1) + right
    12	
    13	
    14	def receipt(store, order_id):
    15	    o = find_order(store.state, order_id)
    16	    out = ["邻里拼".center(WIDTH - 3), "-" * WIDTH]
    17	    out.append("单号 %s" % o["id"])
    18	    out.append("时间 %s" % show(o["placed_at"]))
    19	    out.append("-" * WIDTH)
    20	    for l in o["lines"]:
    21	        out.append(_row("%s x%d" % (l["name"], l["qty"]), fmt(l["price"] * l["qty"])))
    22	    out.append("-" * WIDTH)
    23	    out.append(_row("商品合计", fmt(o["goods"])))
    24	    youhui = o["half2"] + o["member"] + o["full_reduction"] + o["coupon"]
    25	    if youhui:
    26	        out.append(_row("优惠", "-" + fmt(youhui)))
    27	    if o["delivery_fee"]:
    28	        out.append(_row("运费", fmt(o["delivery_fee"])))
    29	    out.append(_row("应付", fmt(o["total"])))
    30	    if o["status"] != "已下单":
    31	        out.append("【%s】" % o["status"])
    32	    for r in o["refunds"]:
    33	        out.append(_row("退款 %s x%d" % (r["sku"], r["qty"]), "-" + fmt(r["amount"])))
    34	    return "\n".join(out)
=================== shop/refund.py
     1	"""售后退款：按商品、按件数退。"""
     2	from . import config, stock
     3	from .money import divide
     4	from .orders import find_order, replaced
     5	from .timeutil import day_of
     6	
     7	
     8	def refund(store, order_id, sku, qty, request_id, now):
     9	    with store.lock:
    10	        state = store.state
    11	        order = find_order(state, order_id)
    12	        if request_id is None or request_id == "":
    13	            raise ValueError("退款要带请求号")
    14	        for record in order["refunds"]:
    15	            if record["request_id"] == request_id:
    16	                return record  # 售后系统超时重试，返回第一次的结果，什么都不再变
    17	
    18	        if order["status"] == config.STATUS_CANCEL:
    19	            raise ValueError("订单已取消，不能退款：%s" % order_id)
    20	        line = next((l for l in order["lines"] if l["sku"] == sku), None)
    21	        if line is None:
    22	            raise ValueError("订单里没有这个商品：%r" % (sku,))
    23	        stock.check_qty(qty)
    24	        left = line["qty"] - line["refunded_qty"]
    25	        if qty > left:
    26	            raise ValueError("退货件数超过还没退的件数：%s 还能退 %d 件" % (sku, max(left, 0)))
    27	        day_of(now)  # 退款按时刻归日，写法不对就拒绝
    28	
    29	        record = {"request_id": request_id, "sku": sku, "qty": qty, "amount": amount_of(line, qty), "at": now}
    30	        line = {**line, "refunded_qty": line["refunded_qty"] + qty, "refunded": line["refunded"] + record["amount"]}
    31	        order = {**order, "lines": [line if l["sku"] == sku else l for l in order["lines"]],
    32	                 "refunds": order["refunds"] + [record]}
    33	        store.commit(products=stock.restore(state["products"], [record]), orders=replaced(state["orders"], order))
    34	        return record
    35	
    36	
    37	def amount_of(line, qty):
    38	    """这一行退 qty 件该退多少钱，按行实付算。"""
    39	    if qty == line["qty"] - line["refunded_qty"]:
    40	        return line["paid"] - line["refunded"]  # 这次把这一行退完，合计正好等于行实付
    41	    return divide(line["paid"] * qty, line["qty"])
=================== shop/report.py
     1	"""日报：给财务和团长对账用。"""
     2	from . import leaders
     3	from .orders import active
     4	from .timeutil import day_of, parse_date
     5	
     6	
     7	def commission_by_leader(state, start, end):
     8	    """start 到 end（北京时间的日期，含两端）每个团长的佣金。日报和排行都用它。
     9	
    10	    订单的佣金记在下单那天，退款冲减的佣金记在退款那天，每一笔各自取整后再相加减。
    11	    """
    12	    out = {}
    13	    for o in active(state):
    14	        if start <= day_of(o["placed_at"]) <= end:
    15	            out[o["leader"]] = out.get(o["leader"], 0) + leaders.order_commission(state, o)
    16	        for r in o["refunds"]:
    17	            if start <= day_of(r["at"]) <= end:
    18	                out[o["leader"]] = out.get(o["leader"], 0) - leaders.refund_commission(state, o, r)
    19	    return out
    20	
    21	
    22	def by_sku(sku):
    23	    """编码按数值比较，999 在 1000 前面。旧数据里万一有不是数字的编码，排在最后。"""
    24	    return (0, int(sku), sku) if sku.isdecimal() else (1, 0, sku)
    25	
    26	
    27	def daily_report(store, date):
    28	    state = store.state
    29	    day = parse_date(date)
    30	    todays = [o for o in active(state) if day_of(o["placed_at"]) == day]
    31	    goods_paid = sum(o["goods_paid"] for o in todays)
    32	    delivery_fee = sum(o["delivery_fee"] for o in todays)
    33	    # 退款按退款时刻归日，不看原订单是哪天下的
    34	    refunded = sum(r["amount"] for o in active(state) for r in o["refunds"] if day_of(r["at"]) == day)
    35	
    36	    # 销量榜
    37	    sold = {}
    38	    for o in todays:
    39	        for l in o["lines"]:
    40	            sold[l["sku"]] = sold.get(l["sku"], 0) + l["qty"]
    41	    top = sorted(sold.items(), key=lambda kv: (-kv[1], by_sku(kv[0])))
    42	
    43	    return {"date": day.isoformat(), "orders": len(todays), "goods_paid": goods_paid,
    44	            "delivery_fee": delivery_fee, "total": goods_paid + delivery_fee, "refund": refunded,
    45	            "commission": commission_by_leader(state, day, day), "top_skus": [[sku, qty] for sku, qty in top]}
=================== shop/stats.py
     1	"""团长排行：运营每周看一次，按佣金从高到低。"""
     2	from .orders import active
     3	from .report import commission_by_leader
     4	from .timeutil import day_of, parse_date
     5	
     6	
     7	def leader_ranking(store, start, end):
     8	    """start、end 是日期（含两端），形如 2026-12-01。
     9	
    10	    这段时间里只有退款、没有新订单的团长也要列出来，不然佣金和每天的日报加起来对不上。
    11	    """
    12	    state = store.state
    13	    start, end = parse_date(start), parse_date(end)
    14	    rows = {leader: {"leader": leader, "orders": 0, "goods_paid": 0, "commission": fen}
    15	            for leader, fen in commission_by_leader(state, start, end).items()}
    16	    for o in active(state):
    17	        if start <= day_of(o["placed_at"]) <= end:
    18	            rows[o["leader"]]["orders"] += 1
    19	            rows[o["leader"]]["goods_paid"] += o["goods_paid"]
    20	    return sorted(rows.values(), key=lambda a: (-a["commission"], a["leader"]))
=================== shop/stock.py
     1	"""库存。这里的函数都不改传进来的商品表，而是返回改好的新表，交给 store.commit 一起生效。"""
     2	
     3	
     4	def check_qty(qty):
     5	    """件数必须是正整数。0、负数、小数、字符串、True 都不行。"""
     6	    if type(qty) is not int or qty <= 0:
     7	        raise ValueError("数量必须是正整数：%r" % (qty,))
     8	
     9	
    10	def deduct(products, lines):
    11	    """下单扣库存。有一个商品不够就抛 ValueError。lines 里同一商品只能有一行。"""
    12	    products = dict(products)
    13	    for line in lines:
    14	        p = products[line["sku"]]
    15	        if line["qty"] > p["stock"]:
    16	            raise ValueError("库存不足：%s 只剩 %d" % (line["sku"], p["stock"]))
    17	        products[line["sku"]] = {**p, "stock": p["stock"] - line["qty"]}
    18	    return products
    19	
    20	
    21	def restore(products, lines):
    22	    """取消或退款时归还库存。"""
    23	    products = dict(products)
    24	    for line in lines:
    25	        p = products.get(line["sku"])
    26	        if p is not None:
    27	            products[line["sku"]] = {**p, "stock": p["stock"] + line["qty"]}
    28	    return products
=================== shop/store.py
     1	"""数据文件读写。全部数据在一个 JSON 里，简单可靠。"""
     2	import json
     3	import os
     4	import secrets
     5	import shutil
     6	import threading
     7	
     8	from .timeutil import tidy
     9	
    10	
    11	class Store:
    12	    def __init__(self, path):
    13	        self.path = str(path)
    14	        # 同一个 store 被几个线程共用时，改数据的操作要拿着这把锁，从读 state 到 commit 一气做完
    15	        self.lock = t
……（中间省略 838 字符）……

    37	        target = os.path.realpath(self.path)  # 数据文件可能是软链接，要换的是它指向的文件
    38	        temp = "%s.%s.tmp" % (target, secrets.token_hex(4))
    39	        try:
    40	            with open(temp, "w", encoding="utf-8") as f:
    41	                try:
    42	                    json.dump(self.state if state is None else state, f, ensure_ascii=False, indent=1)
    43	                except (TypeError, UnicodeEncodeError) as e:  # 例如备注里有截断的表情符号
    44	                    raise ValueError("有内容存不进数据文件：%s" % e) from e
    45	                f.flush()
    46	                os.fsync(f.fileno())
    47	            if os.path.exists(target):
    48	                shutil.copymode(target, temp)
    49	            os.replace(temp, target)
    50	        except BaseException:
    51	            if os.path.exists(temp):
    52	                os.remove(temp)
    53	            raise
    54	
    55	
    56	def upgrade(state):
    57	    """把旧版本留下的订单补成现在的样子，订单和退款的金额都不动。
    58	
    59	    旧版本没有合并同一商品的多行，退款时也没有更新行上的已退件数和已退金额（退款记录是全的）。
    60	    不补的话，这些订单会退不完，或者退超。旧版本也不检查时刻的写法，有一单认不出来，报表就全都出不来。
    61	    """
    62	    for order in state["orders"]:
    63	        order["placed_at"] = tidy(order["placed_at"])
    64	        for r in order["refunds"]:
    65	            r["at"] = tidy(r["at"])
    66	        lines = {}
    67	        for line in order["lines"]:
    68	            first = lines.setdefault(line["sku"], line)
    69	            if first is not line:
    70	                first["qty"] += line["qty"]
    71	                first["paid"] += line["paid"]
    72	        for sku, line in lines.items():
    73	            done = [r for r in order["refunds"] if r["sku"] == sku]
    74	            line["refunded_qty"] = sum(r["qty"] for r in done)
    75	            line["refunded"] = sum(r["amount"] for r in done)
    76	        order["lines"] = list(lines.values())
    77	    return state
=================== shop/timeutil.py
     1	"""时间相关。库里的时间戳统一是 UTC，形如 2026-12-03T23:40:00Z；业务上说的日期和月份都按北京时间。"""
     2	from datetime import date, datetime, timedelta, timezone
     3	import re
     4	
     5	BJ = timezone(timedelta(hours=8))
     6	STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
     7	DATE = re.compile(r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})")
     8	
     9	
    10	def to_beijing(ts):
    11	    """时间戳 -> 北京时间。写法不对抛 ValueError。"""
    12	    try:
    13	        if STAMP.fullmatch(ts):
    14	            utc = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    15	            return utc.astimezone(BJ)
    16	    except (TypeError, ValueError, OverflowError):
    17	        pass
    18	    raise ValueError("时间戳应形如 2026-12-03T23:40:00Z：%r" % (ts,))
    19	
    20	
    21	def tidy(ts):
    22	    """把旧数据里带毫秒、带时区的时刻改写成统一的写法。认不出来的原样留着，出报表时会报错指出来。"""
    23	    try:
    24	        t = datetime.fromisoformat(ts)
    25	        return t.replace(tzinfo=t.tzinfo or timezone.utc).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    26	    except (TypeError, ValueError, OverflowError):
    27	        return ts
    28	
    29	
    30	def show(ts):
    31	    """给人看的北京时间，例如 12-04 07:40"""
    32	    return to_beijing(ts).strftime("%m-%d %H:%M")
    33	
    34	
    35	def day_of(ts):
    36	    """时间戳属于哪一天，按北京时间。返回 date。"""
    37	    return to_beijing(ts).date()
    38	
    39	
    40	def parse_date(text):
    41	    """'2026-12-09' 和 '2026-12-9' 都是 12 月 9 日。返回 date。"""
    42	    try:
    43	        return date(*map(int, DATE.fullmatch(text.strip()).groups()))
    44	    except (AttributeError, ValueError):
    45	        raise ValueError("日期应形如 2026-12-09：%r" % (text,)) from None
    46	
    47	
    48	def parse_month(text):
    49	    """'2026-12' -> (2026, 12)"""
    50	    try:
    51	        first = parse_date(text + "-1")
    52	    except (TypeError, ValueError):
    53	        raise ValueError("月份应形如 2026-12：%r" % (text,)) from None
    54	    return first.year, first.month
````

**↩ 工具结果 · Bash**

````
=================== cli.py
     1	#!/usr/bin/env python
     2	"""邻里拼命令行。结果以 JSON 打到标准输出；被拒绝时在标准错误给出一行原因，退出码为 1。"""
     3	import argparse
     4	import json
     5	from pathlib import Path
     6	import sys
     7	
     8	from shop import api
     9	
    10	
    11	def load(path):
    12	    return json.loads(Path(path).read_text(encoding="utf-8"))
    13	
    14	
    15	def count(text):
    16	    """件数。不是整数就原样交给退款去拒绝，这样退出码是 1、只有一行原因，而不是一段用法说明。"""
    17	    try:
    18	        return int(text)
    19	    except ValueError:
    20	        return text
    21	
    22	
    23	def show(result):
    24	    try:
    25	        print(json.dumps(result, ensure_ascii=False, indent=1))
    26	    except UnicodeEncodeError:
    27	        # 输出的编码装不下（例如 GBK 遇到备注里的表情符号）就改用 \u 转义。
    28	        # 这时操作已经生效，不能因为打不出来就报成被拒绝
    29	        print(json.dumps(result, indent=1))
    30	
    31	
    32	def main(argv=None):
    33	    parser = argparse.ArgumentParser(description=__doc__)
    34	    parser.add_argument("--data", required=True, help="数据文件")
    35	    sub = parser.add_subparsers(dest="command", required=True)
    36	    for name in ("import-products", "set-coupons", "set-leaders", "preview", "order", "batch"):
    37	        sub.add_parser(name).add_argument("file")
    38	    p = sub.add_parser("cancel")
    39	    p.add_argument("order_id")
    40	    p.add_argument("--now", required=True)
    41	    p = sub.add_parser("refund")
    42	    p.add_argument("order_id")
    43	    p.add_argument("sku")
    44	    p.add_argument("qty", type=count)
    45	    p.add_argument("--request-id", required=True)
    46	    p.add_argument("--now", required=True)
    47	    sub.add_parser("report").add_argument("date")
    48	    sub.add_parser("stock").add_argument("sku")
    49	    sub.add_parser("show").add_argument("order_id")
    50	    sub.add_parser("receipt").add_argument("order_id")
    51	    p = sub.add_parser("ledger")
    52	    p.add_argument("month")
    53	    p.add_argument("file")
    54	    p = sub.add_parser("ranking")
    55	    p.add_argument("start")
    56	    p.add_argument("end")
    57	    args = parser.parse_args(argv)
    58	    store = api.open_store(args.data)
    59	    if args.command == "import-products":
    60	        result = {"imported": api.import_products(store, args.file)}
    61	    elif args.command == "set-coupons":
    62	        result = api.set_coupons(store, load(args.file)) or {"ok": True}
    63	    elif args.command == "set-leaders":
    64	        result = api.set_leaders(store, load(args.file)) or {"ok": True}
    65	    elif args.command == "preview":
    66	        result = api.preview(store, load(args.file))
    67	    elif args.command == "order":
    68	        result = api.place_order(store, load(args.file))
    69	    elif args.command == "batch":
    70	        # 只按换行符分行。splitlines 会把备注里的 U+2028 这类字符也当成换行，把一单切成两半
    71	        text = Path(args.file).read_text(encoding="utf-8")
    72	        carts = [json.loads(line) for line in text.split("\n") if line.strip()]
    73	        result = api.place_batch(store, carts)
    74	    elif args.command == "cancel":
    75	        result = api.cancel_order(store, args.order_id, args.now)
    76	    elif args.command == "refund":
    77	        result = api.refund(store, args.order_id, args.sku, args.qty, args.request_id, args.now)
    78	    elif args.command == "report":
    79	        result = api.daily_report(store, args.date)
    80	    elif args.command == "stock":
    81	        result = {"sku": args.sku, "stock": api.get_stock(store, args.sku)}
    82	    elif args.command == "receipt":
    83	        print(api.receipt(store, args.order_id))
    84	        return
    85	    elif args.command == "ledger":
    86	        result = {"rows": api.export_ledger(store, args.month, args.file)}
    87	    elif args.command == "ranking":
    88	        result = api.leader_ranking(store, args.start, args.end)
    89	    else:
    90	        result = api.get_order(store, args.order_id)
    91	    show(result)
    92	
    93	
    94	if __name__ == "__main__":
    95	    try:
    96	        main()
    97	    except (ValueError, OSError) as error:
    98	        sys.exit(f"拒绝：{error}")
=================== demo.py
     1	#!/usr/bin/env python
     2	"""演示：导入商品，下三单，退一件，出日报。每次运行都从空数据开始。
     3	
     4	  python demo.py
     5	"""
     6	import json
     7	import os
     8	from pathlib import Path
     9	import tempfile
    10	
    11	from shop import api
    12	from shop.money import fmt
    13	
    14	HERE = Path(__file__).resolve().parent
    15	DAY = "2026-12-02"
    16	
    17	
    18	def cart(lines, leader, at, member=False, coupon=None, delivery="自提"):
    19	    return {"lines": [{"sku": sku, "qty": qty} for sku, qty in lines], "member": member,
    20	            "coupon": coupon, "delivery": delivery, "leader": leader, "now": at}
    21	
    22	
    23	def main():
    24	    folder = tempfile.mkdtemp(prefix="linlipin-demo-")
    25	    store = api.open_store(os.path.join(folder, "shop.json"))
    26	    print("导入商品：%d 个" % api.import_products(store, HERE / "data" / "products.csv"))
    27	    api.set_coupons(store, json.loads((HERE / "data" / "coupons.json").read_text(encoding="utf-8")))
    28	    api.set_leaders(store, json.loads((HERE / "data" / "leaders.json").read_text(encoding="utf-8")))
    29	
    30	    carts = [
    31	        cart([("1001", 2), ("1005", 1)], "L01", "2026-12-02T02:10:00Z"),
    32	        cart([("1004", 1), ("1006", 1)], "L02", "2026-12-02T03:25:00Z", member=True, delivery="配送"),
    33	        cart([("1003", 2)], "L01", "2026-12-02T04:40:00Z", coupon="XINREN5"),
    34	    ]
    35	    first = None
    36	    for c in carts:
    37	        p = api.preview(store, c)
    38	        o = api.place_order(store, c)
    39	        first = first or o
    40	        mark = "一致" if p["total"] == o["total"] else "不一致"
    41	        print("%s  预览 %s  下单 %s  %s" % (o["id"], fmt(p["total"]), fmt(o["total"]), mark))
    42	
    43	    r = api.refund(store, first["id"], "1005", 1, "demo-1", "2026-12-02T06:00:00Z")
    44	    print("退款 %s：%s 元" % (first["id"], fmt(r["amount"])))
    45	
    46	    rep = api.daily_report(store, DAY)
    47	    print("%s 日报：%d 单，商品实付 %s，运费 %s，合计 %s，退款 %s" % (
    48	        DAY, rep["orders"], fmt(rep["goods_paid"]), fmt(rep["delivery_fee"]), fmt(rep["total"]), fmt(rep["refund"])))
    49	    for leader, fen in sorted(rep["commission"].items()):
    50	        print("  团长 %s 佣金 %s" % (leader, fmt(fen)))
    51	    print("  销量榜 " + "，".join("%s×%d" % (sku, qty) for sku, qty in rep["top_skus"]))
    52	    print()
    53	    print(api.receipt(store, first["id"]))
    54	    print("\n数据文件：%s" % store.path)
    55	
    56	
    57	if __name__ == "__main__":
    58	    main()
=================== data/coupons.json
     1	[
     2	 {"code": "XINREN5", "amount": 500, "min_spend": 3000, "expires": "2027-01-31"},
     3	 {"code": "MAN80J10", "amount": 1000, "min_spend": 8000, "expires": "2026-12-31"}
     4	]
=================== data/leaders.json
     1	[
     2	 {"id": "L01", "name": "李阿姨", "rate_bp": 800},
     3	 {"id": "L02", "name": "赵哥", "rate_bp": 800},
     4	 {"id": "L03", "name": "小区便利店", "rate_bp": 850}
     5	]
=================== data/products.csv
     1	sku,name,price,stock,half2
     2	1001,散养鸡蛋 10 枚,12.80,60,0
     3	1002,精品排骨 500g,16.50,25,0
     4	1003,原味酸奶 4 连杯,25.80,40,1
     5	1004,东北大米 5kg,45.00,30,0
     6	1005,小番茄 500g,9.90,50,0
     7	1006,纯牛奶 12 盒,48.00,20,0
     8	1007,全麦吐司,12.60,35,1
     9	1008,菜籽油 1.8L,58.00,15,0
````

## 🤖 Claude Code · 2026-12-22 04:45

源码读完了，接着读现有测试。

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in tests/support.py tests/test_shop.py tests/test_report.py tests/test_tickets.py; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read test support and first group of tests"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in tests/test_pricing.py tests/test_reconcile.py; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read pricing and reconcile tests"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in tests/test_accounts.py tests/test_cli.py; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read accounts and CLI tests"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in tests/test_store.py tests/test_import.py; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read store and import tests"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "for f in tests/test_orders.py tests/test_refund.py; do echo \"=================== $f\"; cat -n \"$f\"; done",
  "description": "Read order and refund tests"
}
````

**↩ 工具结果 · Bash**

````
=================== tests/support.py
     1	"""各个用例文件共用的小工具。
     2	
     3	用例文件都从这里拿 api 和 cart：test_shop 会先把项目根目录放进 sys.path，在哪个目录下跑都能找到 shop。
     4	"""
     5	from copy import deepcopy
     6	from pathlib import Path
     7	
     8	from test_shop import ROOT, ShopCase, api, cart  # noqa: F401
     9	
    10	MONEY = ("goods", "half2", "member", "full_reduction", "coupon", "goods_paid", "delivery_fee", "total")
    11	HEAD = "sku,name,price,stock,half2\n"
    12	
    13	
    14	class RuleCase(ShopCase):
    15	    def table(self, content, name="table.csv"):
    16	        """在临时目录里写一个文件，返回路径。"""
    17	        path = Path(self.store.path).with_name(name)
    18	        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
    19	        return path
    20	
    21	    def products(self, *rows):
    22	        """按商品表的一行一行导入商品，例如 "2001,苹果,12.65,99,1"。"""
    23	        return api.import_products(self.store, self.table(HEAD + "\n".join(rows) + "\n"))
    24	
    25	    def coupon(self, amount, min_spend=0, expires="2026-12-31"):
    26	        """只留一张券，券码是 C。"""
    27	        api.set_coupons(self.store, [{"code": "C", "amount": amount, "min_spend": min_spend, "expires": expires}])
    28	
    29	    def place(self, *args, **kwargs):
    30	        return api.place_order(self.store, cart(*args, **kwargs))
    31	
    32	    def order(self, order):
    33	        """重新读一遍订单。"""
    34	        return api.get_order(self.store, order["id"])
    35	
    36	    def snapshot(self):
    37	        """外面看得到的全部东西：商品和库存、订单、数据文件的字节。深拷贝一份，免得跟着账本一起变。"""
    38	        path = Path(self.store.path)
    39	        return deepcopy((api.list_products(self.store), api.list_orders(self.store),
    40	                         path.exists() and path.read_bytes()))
    41	
    42	    def rejected(self, call, *args):
    43	        """规则 1.5：被拒绝时抛 ValueError，库存、订单、数据文件都和操作之前一样。返回拒绝原因。"""
    44	        before = self.snapshot()
    45	        with self.assertRaises(ValueError) as caught:
    46	            call(self.store, *args)
    47	        self.assertEqual(self.snapshot(), before)
    48	        return str(caught.exception)
    49	
    50	    def both(self, *args, **kwargs):
    51	        """规则 1.4：同一份购物车先预览再下单，每一项金额和商品行都要相同。返回订单。"""
    52	        c = cart(*args, **kwargs)
    53	        p = api.preview(self.store, c)
    54	        o = api.place_order(self.store, c)
    55	        self.assertEqual({k: p[k] for k in MONEY}, {k: o[k] for k in MONEY})
    56	        self.assertEqual(p["lines"], [{k: l[k] for k in ("sku", "name", "qty", "price")} for l in o["lines"]])
    57	        self.assertEqual(sum(l["paid"] for l in o["lines"]), o["goods_paid"])
    58	        return o
    59	
    60	    def both_rejected(self, c):
    61	        """预览和下单都要拒绝同一份购物车。"""
    62	        for call in (api.preview, api.place_order):
    63	            with self.subTest(call=call.__name__):
    64	                self.rejected(call, c)
=================== tests/test_shop.py
     1	"""下单、预览、取消、退款的基本用例。每个用例用自己的临时数据文件。
     2	
     3	  python -m unittest discover -s tests
     4	"""
     5	import json
     6	from pathlib import Path
     7	import sys
     8	import tempfile
     9	import unittest
    10	
    11	ROOT = Path(__file__).resolve().parents[1]
    12	sys.path.insert(0, str(ROOT))
    13	
    14	from shop import api  # noqa: E402
    15	
    16	
    17	def cart(lines, leader="L01", at="2026-12-02T03:00:00Z", member=False, coupon=None, delivery="自提"):
    18	    return {"lines": [{"sku": sku, "qty": qty} for sku, qty in lines], "member": member,
    19	            "coupon": coupon, "delivery": delivery, "leader": leader, "now": at}
    20	
    21	
    22	class ShopCase(unittest.TestCase):
    23	    def setUp(self):
    24	        temp = tempfile.TemporaryDirectory()
    25	        self.addCleanup(temp.cleanup)
    26	        self.store = api.open_store(Path(temp.name) / "shop.json")
    27	        api.import_products(self.store, ROOT / "data" / "products.csv")
    28	        api.set_coupons(self.store, json.loads((ROOT / "data" / "coupons.json").read_text(encoding="utf-8")))
    29	        api.set_leaders(self.store, json.loads((ROOT / "data" / "leaders.json").read_text(encoding="utf-8")))
    30	
    31	
    32	class OrderTests(ShopCase):
    33	    def test_import(self):
    34	        self.assertEqual(len(self.store.state["products"]), 8)
    35	        self.assertEqual(api.get_product(self.store, "1001")["price"], 1280)
    36	        self.assertTrue(api.get_product(self.store, "1003")["half2"])
    37	
    38	    def test_simple_order(self):
    39	        o = api.place_order(self.store, cart([("1001", 2), ("1005", 1)]))
    40	        self.assertEqual(o["total"], 3550)
    41	        self.assertEqual(api.get_stock(self.store, "1001"), 58)
    42	        self.assertEqual(sum(l["paid"] for l in o["lines"]), o["goods_paid"])
    43	
    44	    def test_member_and_full_reduction(self):
    45	        o = api.place_order(self.store, cart([("1004", 1), ("1006", 1)], member=True, delivery="配送"))
    46	        self.assertEqual((o["member"], o["full_reduction"], o["delivery_fee"], o["total"]), (465, 500, 0, 8335))
    47	
    48	    def test_half2_and_coupon(self):
    49	        o = api.place_order(self.store, cart([("1003", 2)], coupon="XINREN5"))
    50	        self.assertEqual((o["half2"], o["coupon"], o["total"]), (1290, 500, 3370))
    51	
    52	    def test_delivery_fee(self):
    53	        o = api.place_order(self.store, cart([("1001", 1)], delivery="配送"))
    54	        self.assertEqual((o["delivery_fee"], o["total"]), (500, 1780))
    55	
    56	    def test_preview_matches_order(self):
    57	        carts = [cart([("1001", 2), ("1005", 1)]),
    58	                 cart([("1004", 1), ("1006", 1)], member=True, delivery="配送"),
    59	                 cart([("1003", 2)], coupon="XINREN5"),
    60	                 cart([("1002", 1)], member=True)]
    61	        for c in carts:
    62	            p = api.preview(self.store, c)
    63	            o = api.place_order(self.store, c)
    64	            # 规则 1.4：预览和下单的每一项金额必须相同，一分都不能差
    65	            for field in ("goods", "half2", "member", "full_reduction", "coupon", "goods_paid", "delivery_fee", "total"):
    66	                self.assertEqual(p[field], o[field], field)
    67	
    68	    def test_preview_does_not_save(self):
    69	        api.preview(self.store, cart([("1001", 3)]))
    70	        self.assertEqual(api.get_stock(self.store, "1001"), 60)
    71	        self.assertEqual(self.store.state["orders"], [])
    72	
    73	    def test_rejections(self):
    74	        with self.assertRaises(ValueError):
    75	            api.place_order(self.store, cart([("9999", 1)]))
    76	        with self.assertRaises(ValueError):
    77	            api.place_order(self.store, cart([("1008", 16)]))
    78	        with self.assertRaises(ValueError):
    79	            api.place_order(self.store, cart([("1001", 1)], coupon="MAN80J10"))
    80	        with self.assertRaises(ValueError):
    81	            api.place_order(self.store, cart([("1001", 1)], leader="L99"))
    82	
    83	    def test_cancel_restores_stock(self):
    84	        o = api.place_order(self.store, cart([("1008", 2)]))
    85	        self.assertEqual(api.get_stock(self.store, "1008"), 13)
    86	        done = api.cancel_order(self.store, o["id"], "2026-12-02T05:00:00Z")
    87	        self.assertEqual(done["status"], "已取消")
    88	        self.assertEqual(api.get_stock(self.store, "1008"), 15)
    89	
    90	    def test_refund(self):
    91	        o = api.place_order(self.store, cart([("1001", 4)]))
    92	        self.assertEqual(o["goods_paid"], 4620)
    93	        r = api.refund(self.store, o["id"], "1001", 1, "r-1", "2026-12-02T06:00:00Z")
    94	        self.assertEqual(r["amount"], 1155)  # 规则 6.2：按行实付 46.20 的四分之一退，不是按单价
    95	        self.assertEqual(len(api.get_order(self.store, o["id"])["refunds"]), 1)
    96	
  
……（中间省略 4493 字符）……
 2，规则 3.3 第 2 步：贵的酸奶原价，便宜的吐司半价，优惠 6.30。"""
    17	        o = self.both([("1003", 1), ("1007", 1)])
    18	        self.assertEqual((o["half2"], o["total"]), (630, 3210))
    19	
    20	    def test_3_refund_follows_what_was_paid(self):
    21	        """工单 3，规则 6.2：4 盒实付 46.20，退 1 盒是 11.55，4 盒都退正好 46.20。"""
    22	        o = self.place([("1001", 4)])
    23	        self.assertEqual(o["total"], 4620)
    24	        first = api.refund(self.store, o["id"], "1001", 1, "a", "2026-12-02T06:00:00Z")
    25	        rest = api.refund(self.store, o["id"], "1001", 3, "b", "2026-12-02T07:00:00Z")
    26	        self.assertEqual((first["amount"], first["amount"] + rest["amount"]), (1155, 4620))
    27	
    28	    def test_4_same_product_twice_in_one_cart(self):
    29	        """工单 4，规则 3.2、4.1：剩 5 桶，一单里加两次、每次 3 桶，要拒绝。"""
    30	        self.products("1008,菜籽油 1.8L,58.00,5,0")
    31	        self.rejected(api.place_order, cart([("1008", 3), ("1008", 3)]))
    32	        self.assertEqual(api.get_stock(self.store, "1008"), 5)
    33	
    34	    def test_5_morning_orders_belong_to_the_same_day(self):
    35	        """工单 5，规则 1.3：北京时间 12 月 4 日 07:40 的单进 4 日的日报。"""
    36	        self.place([("1005", 2)], at="2026-12-03T23:40:00Z")
    37	        self.assertEqual(api.daily_report(self.store, "2026-12-03")["orders"], 0)
    38	        rep = api.daily_report(self.store, "2026-12-04")
    39	        self.assertEqual((rep["orders"], rep["total"]), (1, 1980))
    40	
    41	    def test_6_commission_goes_to_the_right_day_and_month(self):
    42	        """工单 6，规则 1.3、9.1：北京时间 12 月 1 日 06:50 的单，佣金记 12 月 1 日，进 12 月的对账单。"""
    43	        self.products("2001,坚果礼盒,25.00,9,0")
    44	        self.place([("2001", 1)], at="2026-11-30T22:50:00Z")
    45	        self.assertEqual(api.daily_report(self.store, "2026-11-30")["commission"], {})
    46	        self.assertEqual(api.daily_report(self.store, "2026-12-01")["commission"], {"L01": 200})
    47	        self.assertEqual(api.leader_ranking(self.store, "2026-11-01", "2026-11-30"), [])
    48	        out = self.table("", "ledger.csv")
    49	        self.assertEqual(api.export_ledger(self.store, "2026-11", out), 0)
    50	        self.assertEqual(api.export_ledger(self.store, "2026-12", out), 1)
    51	
    52	    def test_7_delivery_fee_does_not_count_towards_full_reduction(self):
    53	        """工单 7 不改（守护），规则 3.3 第 4 步：商品 48.00，加上运费过了 50 也不减。"""
    54	        o = self.both([("1006", 1)], delivery="配送")
    55	        self.assertEqual((o["full_reduction"], o["delivery_fee"], o["total"]), (0, 500, 5300))
    56	
    57	    def test_8_no_commission_on_delivery_fee(self):
    58	        """工单 8 不改（守护），规则 7.2：付了 61.50，其中运费 5.00，佣金是 56.50 的 8%，4.52。"""
    59	        o = self.both([("1004", 1), ("1002", 1)], delivery="配送", at="2026-12-05T03:00:00Z")
    60	        self.assertEqual((o["total"], o["goods_paid"]), (6150, 5650))
    61	        self.assertEqual(api.daily_report(self.store, "2026-12-05")["commission"], {"L01": 452})
    62	
    63	    def test_9_price_change_leaves_old_orders_alone(self):
    64	        """工单 9 不改（守护），规则 2.6：调价前的订单、退款、日报、对账单都还是 12.80。"""
    65	        o = self.place([("1001", 2)], at="2026-12-02T03:00:00Z")
    66	        self.products("1001,散养鸡蛋 10 枚,13.50,60,0")
    67	        self.assertEqual(self.order(o), o)
    68	        self.assertEqual(api.refund(self.store, o["id"], "1001", 1, "a", "2026-12-02T09:00:00Z")["amount"], 1280)
    69	        rep = api.daily_report(self.store, "2026-12-02")
    70	        self.assertEqual((rep["goods_paid"], rep["refund"]), (2560, 1280))
    71	        out = self.table("", "ledger.csv")
    72	        api.export_ledger(self.store, "2026-12", out)
    73	        with open(out, encoding="utf-8", newline="") as f:
    74	            self.assertEqual(list(csv.reader(f))[1][3:7], ["25.60", "0.00", "25.60", "12.80"])
    75	        # 调价之后的预览和下单用新价
    76	        self.assertEqual(self.both([("1001", 1)], at="2026-12-02T10:00:00Z")["total"], 1350)
````

**↩ 工具结果 · Bash**

````
=================== tests/test_pricing.py
     1	"""购物车与算价，规则第 3 节。期望值都是照规则手算的。"""
     2	from support import RuleCase, api, cart
     3	
     4	
     5	class Half2Tests(RuleCase):
     6	    def test_flag_comes_from_the_product_table(self):
     7	        """3.3 第 2 步：参不参加第二件半价只看商品表的 half2，新商品参加，取消了的就不参加。"""
     8	        self.products("2001,新品酸奶,10.00,99,1", "1003,原味酸奶 4 连杯,25.80,40,0")
     9	        self.assertEqual(self.both([("2001", 2)])["half2"], 500)
    10	        self.assertEqual(self.both([("1003", 2)])["half2"], 0)
    11	
    12	    def test_queue_runs_from_expensive_to_cheap_across_products(self):
    13	        """3.3 第 2 步和 3.5。
    14	        排队：30.01、20.00（半价）、20.00、9.99（半价）、9.99，省 10.00 + 4.99。
    15	        满减 5.00 按 14.99 : 15.00 : 30.00 : 30.01 分，是 0.83、0.83、1.67，最后一行拿剩下的 1.67。
    16	        """
    17	        self.products("2001,甲,30.01,99,1", "2002,乙,20.00,99,1", "2003,丙,9.99,99,1", "2004,丁,15.00,99,0")
    18	        o = self.both([("2003", 2), ("2004", 1), ("2002", 2), ("2001", 1)])
    19	        self.assertEqual((o["goods"], o["half2"], o["full_reduction"], o["total"]), (10499, 1499, 500, 8500))
    20	        self.assertEqual([l["paid"] for l in o["lines"]], [1416, 1417, 2833, 2834])
    21	
    22	    def test_half_of_an_odd_price_rounds_up(self):
    23	        """1.2、3.3 第 2 步：2.89 的一半 1.445 取 1.45，省 1.44；12.65 的一半取 6.33，省 6.32。"""
    24	        self.products("2001,甲,2.89,99,1", "2002,乙,12.65,99,1")
    25	        self.assertEqual(self.both([("2001", 2)])["half2"], 144)
    26	        self.assertEqual(self.both([("2002", 5)])["half2"], 632 * 2)
    27	
    28	    def test_same_price_follows_line_order(self):
    29	        """3.3 第 2 步：单价相同按所在行的先后，后一行的那件半价（守护）。"""
    30	        self.products("1003,甲,10.00,99,1", "1007,乙,10.00,99,1")
    31	        o = self.both([("1007", 1), ("1003", 1)])
    32	        self.assertEqual([(l["sku"], l["paid"]) for l in o["lines"]], [("1007", 1000), ("1003", 500)])
    33	
    34	
    35	class OrderDiscountTests(RuleCase):
    36	    def test_member_discount_comes_before_full_reduction(self):
    37	        """3.3 第 3、4 步：满减看会员折后的金额。52.00 折后 49.40 不减，105.00 折后 99.75 只减 5 元。"""
    38	        self.products("2001,甲,52.00,99,0", "2002,乙,105.00,99,0")
    39	        o = self.both([("2001", 1)], member=True)
    40	        self.assertEqual((o["member"], o["full_reduction"], o["total"]), (260, 0, 4940))
    41	        o = self.both([("2002", 1)], member=True)
    42	        self.assertEqual((o["member"], o["full_reduction"], o["total"]), (525, 500, 9475))
    43	
    44	    def test_member_price_half_cent_rounds_up(self):
    45	        """1.2：折后恰好半分时进一。0.10 -> 0.095 -> 0.10，0.30 -> 0.29，0.70 -> 0.67，9.90 -> 9.41。"""
    46	        for fen, paid in ((10, 10), (30, 29), (50, 48), (70, 67), (990, 941), (1010, 960)):
    47	            with self.subTest(fen=fen):
    48	                self.products("2001,甲,%d.%02d,99,0" % divmod(fen, 100))
    49	                self.assertEqual(self.both([("2001", 1)], member=True)["goods_paid"], paid)
    50	
    51	    def test_full_reduction_boundaries(self):
    52	        """3.3 第 4 步：满 50 减 5，满 100 减 12，只取一档，差一分都不行（守护）。"""
    53	        self.products("2001,甲,49.99,99,0", "2002,乙,50.00,99,0", "2003,丙,99.99,99,0", "2004,丁,100.00,99,0")
    54	        got = [self.both([(sku, 1)])["full_reduction"] for sku in ("2001", "2002", "2003", "2004")]
    55	        self.assertEqual(got, [0, 500, 500, 1200])
    56	
    57	    def test_delivery_fee_looks_at_goods_paid_after_the_coupon(self):
    58	        """3.3 第 7 步：65.00 满减后 60.00，用 1 元券剩 59.00 免运费，用 5 元券剩 55.00 要收。"""
    59	        self.products("2001,甲,65.00,99,0")
    60	        self.coupon(100)
    61	        o = self.both([("2001", 1)], coupon="C", delivery="配送")
    62	        self.assertEqual((o["goods_paid"], o["delivery_fee"], o["total"]), (5900, 0, 5900))
    63	        self.coupon(500)
    64	        o = self.both([("2001", 1)], coupon="C", delivery="配送")
    65	        self.assertEqual((o["goods_paid"], o["delivery_fee"], o["total"]), (5500, 500, 6000))
    66	        o = self.both([("2001", 1)], coupon="C", delivery="自提")
    67	        self.assertEqual((o["delivery_fee"], o["total"]), (0, 5500))
    68	
    69	    def test_discount_split_leaves_the_rest_to_the_last_line(self):
    70	        """3.5：10.00、20.00、21.00 三行减 5.00，分到 0.98、1.96，最后一行拿 2.06（守护）。"""
    71	        self.products("2001,甲,10.00,99,0", "2002,乙,20.00,99,0", "2003,丙,21.00,99,0")
    72	        o = self.both([("2001", 1), ("2002", 1), ("2003", 1)])
    73	        self.assertEqual([l["paid"] for l in o["lines"]], [902, 1804, 1894])
    74	
    75	
    76	class CouponTests(RuleCase):
    77	    def test_threshold_uses_the_amount_after_full_reduction(self):
    78	        """3.3 第 5 步：52.00 满减后是 47.00，够 47 元的门槛，不够 47.01 的。预览和下单都一样。"""
    79	        self.products("2001,甲,52.00,99,0")
    80	        self.coupon(500, min_spend=4700)
    81	        self.assertEqual(self.both([("2001", 1)], coupon="C")["total"], 4200)
    82	        self.coupon(500, min_spend=4701)
    83	        self.both_rejected(cart([("2001", 1)], coupon="C"))
    84	
    85	    def test_coupon_never_goes_below_zero(self):
    86	        """3.3 第 5 步：20 元券买 9.90 的东西只抵 9.90；配送的运费照收。"""
    87	        self.coupon(2000)
    88	        o = self.both([("1005", 1)], coupon="C")
    89	        self.assertEqual((o["coupon"], o["goods_paid"], o["total"]), (990, 0, 0))
    90	        o = self.both([("1005", 1)], coupon="C", delivery="配送")
    91	        self.assertEqual((o["coupon"], o["goods_paid"], o["delivery_fee"], o["total"]), (990, 0, 500, 500))
    92	
    93	    def test_expiry_date_without_leading_zero(self):
    94	        """3.4：到期日写成 2026-12-9 或 2026-9-30 都按日期理解。"""
    95	        for expires, last, after in (("2026-12-9", "2026-12-09", "2026-12-10"),
    96	                                     ("2026-12-09", "2026-12-09", "2026-12-10"),
    97	                                     ("2026-9-30", "2026-09-30", "2026-10-01"),
    98	                                     ("2027-1-5", "2026-12-31", "2027-01-06")):
    99	            with self.subTest(expires=expires):
   100	                self.coupon(100, expires=expires)
   101	                self.assertEqual(self.both([("1005", 1)], coupon="C", at=last + "T03:00:00Z")["coupon"], 100)
   102	                self.both_rejected(cart([("1005", 1)], coupon="C", at=after + "T03:00:00Z"))
   103	
   104	    def test_expiry_follows_beijing_time(self):
   105	        """3.4：到期日 12 月 9 日，北京时间当天 23:59:59 还能用，过了零点就不行。"""
   106	        self.coupon(100, expires="2026-12-09")
   107	        self.assertEqual(self.both([("1005", 1)], coupon="C", at="2026-12-09T15:59:59Z")["coupon"], 100)
   108	        self.both_rejected(cart([("1005", 1)], coupon="C", at="2026-12-09T16:00:00Z"))
   109	
   110	    def test_unusable_coupon_is_never_ignored(self):
   111	        """3.3 第 5 步：券不存在时预览和下单都要拒绝（守护预览）。"""
   112	        self.both_rejected(cart([("1005", 1)], coupon="没有这张"))
   113	
   114	    def test_bad_coupon_list_is_refused_as_a_whole(self):
   115	        """1.1、3.4：面额、门槛不是整数分，或到期日认不出来的，设置时就拒绝，原来的券不动。"""
   116	        good = {"code": "A", "amount": 100, "min_spend": 0, "expires": "2026-12-31"}
   117	        for change in ({"amount": "100"}, {"amount": -100}, {"amount": 1.5}, {"min_spend": None},
   118	                       {"expires": "年底"}, {"expires": "2026-12-32"}, {"expires": None}, {"code": ""}):
   119	            with self.subTest(change=change):
   120	                self.rejected(api.set_coupons, [good, {**good, "code": "B", **change}])
   121	        self.rejected(api.set_coupons, good)  # 忘了写成列表
   122	        self.rejected(api.set_coupons, [good, None])
   123	        self.assertEqual(self.both([("1003", 2)], coupon="XINREN5")["coupon"], 500)
   124	
   125	
   126	class CartTests(RuleCase):
   127	    def test_same_product_is_merged_into_the_first_line(self):
   128	        """3.2：数量相加，位置取第一次出现的位置，预览和订单里都是合并后
……（中间省略 12131 字符）……
"])
   179	        for o in book.orders:
   180	            now = api.get_order(self.store, o["id"])
   181	            self.assertEqual([(l["refunded_qty"], l["refunded"]) for l in now["lines"]],
   182	                             [(l["back"], l["back_money"]) for l in o["lines"]])
   183	        days = [START.date() + timedelta(days=n) for n in range(-1, 11)]
   184	        for day in days:  # 日报
   185	            todays = [o for o in book.alive() if o["day"] == day]
   186	            sold = {}
   187	            for o in todays:
   188	                for l in o["lines"]:
   189	                    sold[l["sku"]] = sold.get(l["sku"], 0) + l["qty"]
   190	            rep = api.daily_report(self.store, day.isoformat())
   191	            self.assertEqual(rep, {
   192	                "date": day.isoformat(), "orders": len(todays),
   193	                **{k: sum(o["money"][k] for o in todays) for k in ("goods_paid", "delivery_fee", "total")},
   194	                "refund": sum(r["amount"] for o in book.alive() for r in o["refunds"] if r["day"] == day),
   195	                "commission": book.commission(day, day),
   196	                "top_skus": [[s, n] for s, n in sorted(sold.items(), key=lambda kv: (-kv[1], int(kv[0])))]})
   197	        for month in (11, 12):  # 对账单
   198	            path = self.table("", "ledger.csv")
   199	            api.export_ledger(self.store, "2026-%d" % month, path)
   200	            with open(path, encoding="utf-8", newline="") as f:
   201	                got = list(csv.reader(f))[1:]
   202	            want = []
   203	            for o in sorted((o for o in book.alive() if o["day"].month == month), key=lambda o: o["at"]):
   204	                rate = Fraction(RATES[o["leader"]], 10000)
   205	                net = rounded(o["money"]["goods_paid"] * rate) - sum(rounded(r["amount"] * rate) for r in o["refunds"])
   206	                want.append([o["day"].isoformat(), o["id"], o["leader"],
   207	                             *(yuan(o["money"][k]) for k in ("goods_paid", "delivery_fee", "total")),
   208	                             yuan(sum(r["amount"] for r in o["refunds"])), yuan(net)])
   209	            self.assertEqual(got, want)
   210	        for _ in range(10):  # 排行
   211	            first, last = sorted(rng.sample(days, 2))
   212	            inside = [o for o in book.alive() if first <= o["day"] <= last]
   213	            want = [{"leader": k, "orders": sum(o["leader"] == k for o in inside),
   214	                     "goods_paid": sum(o["money"]["goods_paid"] for o in inside if o["leader"] == k), "commission": fen}
   215	                    for k, fen in book.commission(first, last).items()]
   216	            self.assertEqual(api.leader_ranking(self.store, first.isoformat(), last.isoformat()),
   217	                             sorted(want, key=lambda r: (-r["commission"], r["leader"])))
   218	
   219	    def run_seed(self, seed, steps):
   220	        rng, book = random.Random(seed), Book()
   221	        self.import_table(book, rng)
   222	        actions = [self.place_one] * 14 + [self.place_many] * 2 + [self.cancel_one] * 2 + [self.refund_one] * 6
   223	        for step in range(steps):
   224	            if step % 40 == 39:
   225	                self.import_table(book, rng)
   226	            action = rng.choice(actions) if book.orders else self.place_one
   227	            action(book, rng)
   228	        self.check_books(book, rng)
   229	        self.store = api.open_store(self.store.path)  # 重新打开，数据文件里也是同一本账
   230	        self.check_books(book, rng)
   231	        return len(book.orders)
   232	
   233	    def test_random_business(self):
   234	        """1.4、7.4、8、9、10：四组随机种子，共几百单，穿插批量、取消、退款、重试和调价。"""
   235	        total = 0
   236	        for seed in (1, 2, 3, 4):
   237	            with self.subTest(seed=seed):
   238	                self.setUp()
   239	                total += self.run_seed(seed, 160)
   240	        self.assertGreater(total, 300)
````

**↩ 工具结果 · Bash**

````
=================== tests/test_accounts.py
     1	"""佣金、日报、对账单、排行，规则第 7 到 10 节。"""
     2	import csv
     3	from datetime import date, timedelta
     4	
     5	from support import RuleCase, api
     6	
     7	
     8	class AccountCase(RuleCase):
     9	    def setUp(self):
    10	        super().setUp()
    11	        self.products("2001,甲,1.00,999,0", "2002,乙,0.29,999,0", "999,小编码,1.00,999,0", "1000,大编码,1.00,999,0")
    12	
    13	    def refund(self, order, sku, qty, request_id, now):
    14	        return api.refund(self.store, order["id"], sku, qty, request_id, now)
    15	
    16	    def ledger(self, month):
    17	        """导出对账单再读回来，去掉表头。"""
    18	        path = self.table("", "ledger.csv")
    19	        count = api.export_ledger(self.store, month, path)
    20	        with open(path, encoding="utf-8", newline="") as f:
    21	            rows = list(csv.reader(f))
    22	        self.assertEqual(rows[0], "date,order_id,leader,goods_paid,delivery_fee,total,refund,commission".split(","))
    23	        self.assertEqual(count, len(rows) - 1)
    24	        return rows[1:]
    25	
    26	
    27	class DailyTests(AccountCase):
    28	    def test_amounts_add_up_exactly(self):
    29	        """1.4、8.1：0.29 元的单子一单一单加，一分都不能丢。"""
    30	        for n in range(1, 8):
    31	            self.place([("2002", 1)], delivery="配送" if n % 2 else "自提")
    32	            rep = api.daily_report(self.store, "2026-12-02")
    33	            fee = 500 * ((n + 1) // 2)
    34	            self.assertEqual((rep["orders"], rep["goods_paid"], rep["delivery_fee"], rep["total"]),
    35	                             (n, 29 * n, fee, 29 * n + fee))
    36	
    37	    def test_day_starts_at_beijing_midnight(self):
    38	        """1.3：UTC 15:59:59 还是当天，16:00:00 是第二天。"""
    39	        self.place([("2001", 1)], at="2026-12-31T15:59:59Z")
    40	        self.place([("2001", 2)], at="2026-12-31T16:00:00Z")
    41	        self.assertEqual(api.daily_report(self.store, "2026-12-31")["goods_paid"], 100)
    42	        self.assertEqual(api.daily_report(self.store, "2027-01-01")["goods_paid"], 200)
    43	
    44	    def test_cancelled_order_is_left_out_everywhere(self):
    45	        """5.4：已取消的订单不进日报、对账单和排行，也没有佣金。"""
    46	        self.place([("2001", 1)])
    47	        gone = self.place([("1004", 1)], leader="L02", delivery="配送")
    48	        api.cancel_order(self.store, gone["id"], "2026-12-02T05:00:00Z")
    49	        self.assertEqual(api.daily_report(self.store, "2026-12-02"), {
    50	            "date": "2026-12-02", "orders": 1, "goods_paid": 100, "delivery_fee": 0, "total": 100, "refund": 0,
    51	            "commission": {"L01": 8}, "top_skus": [["2001", 1]]})
    52	        self.assertEqual([r[1] for r in self.ledger("2026-12")], ["D000001"])
    53	        self.assertEqual(api.leader_ranking(self.store, "2026-12-01", "2026-12-31"),
    54	                         [{"leader": "L01", "orders": 1, "goods_paid": 100, "commission": 8}])
    55	
    56	    def test_refund_counts_on_the_day_it_happens(self):
    57	        """7.3、8.2、8.3：退款和冲减的佣金记在退款那天（北京时间），那天没有新单时佣金是负数。"""
    58	        o = self.place([("1001", 2)], at="2026-12-02T03:00:00Z")
    59	        self.refund(o, "1001", 1, "a", "2026-12-04T16:30:00Z")  # 北京时间 12 月 5 日 00:30
    60	        self.assertEqual(api.daily_report(self.store, "2026-12-02")["commission"], {"L01": 205})
    61	        self.assertEqual(api.daily_report(self.store, "2026-12-04")["refund"], 0)
    62	        self.assertEqual(api.daily_report(self.store, "2026-12-05"), {
    63	            "date": "2026-12-05", "orders": 0, "goods_paid": 0, "delivery_fee": 0, "total": 0, "refund": 1280,
    64	            "commission": {"L01": -102}, "top_skus": []})
    65	
    66	    def test_commission_half_cent_rounds_up(self):
    67	        """1.2、7.2、7.3：1.00 元按 8.5% 是 8.5 分，进成 9 分；退款冲减的也一样。"""
    68	        o = self.place([("2001", 1)], leader="L03")
    69	        self.assertEqual(api.daily_report(self.store, "2026-12-02")["commission"], {"L03": 9})
    70	        self.refund(o, "2001", 1, "a", "2026-12-03T06:00:00Z")
    71	        self.assertEqual(api.daily_report(self.store, "2026-12-03")["commission"], {"L03": -9})
    72	
    73	    def test_bad_leader_list_is_refused_as_a_whole(self):
    74	        """7.1：费率是整数，单位万分之一。写成字符串、小数或负数时设置就拒绝，否则之后每张日报都出不来。"""
    75	        self.place([("1005", 1)])
    76	        for bad in ({"rate_bp": "800"}, {"rate_bp": 8.5}, {"rate_bp": -1}, {"rate_bp": None}, {"id": ""}):
    77	            with self.subTest(bad=bad):
    78	                self.rejected(api.set_leaders, [{"id": "L01", "name": "甲", "rate_bp": 500},
    79	                                                {"id": "L02", "name": "乙", "rate_bp": 500, **bad}])
    80	        self.rejected(api.set_leaders, [{"id": "L01", "name": "甲", "rate_bp": 500}, "L02"])
    81	        self.assertEqual(api.daily_report(self.store, "2026-12-02")["commission"], {"L01": 79})
    82	
    83	    def test_top_skus(self):
    84	        """8.4：按件数从多到少，件数相同按编码的数值，999 排在 1000 前面。退款不从销量里扣。"""
    85	        o = self.place([("1000", 2), ("999", 2), ("2001", 3), ("1005", 2)])
    86	        self.refund(o, "2001", 3, "a", "2026-12-02T06:00:00Z")
    87	        self.assertEqual(api.daily_report(self.store, "2026-12-02")["top_skus"],
    88	                         [["2001", 3], ["999", 2], ["1000", 2], ["1005", 2]])
    89	
    90	    def test_date_that_makes_no_sense_is_refused(self):
    91	        """1.3：日期、月份写错时要说出来，不能给一份全是 0 的报表。"""
    92	        self.place([("2001", 1)])
    93	        for bad in ("2026-12-32", "2026/12/02", "12-02", "", None):
    94	            with self.subTest(date=bad):
    95	                self.rejected(api.daily_report, bad)
    96	                self.rejected(api.leader_ranking, bad, "2026-12-31")
    97	        path = self.table("上个月的对账单", "ledger.csv")
    98	        for bad in ("2026-13", "202612", "2026-12-02", "", None):
    99	            with self.subTest(month=bad):
   100	                self.rejected(api.export_ledger, bad, path)
   101	        self.assertEqual(path.read_text(encoding="utf-8"), "上个月的对账单")
   102	
   103	
   104	class LedgerTests(AccountCase):
   105	    def test_rows(self):
   106	        """9.1、9.2：按北京时间归月，按下单时刻排，取消的不列。退款是这个订单的合计，下个月退的也算。"""
   107	        late = self.place([("1003", 40)], leader="L02", at="2026-12-31T15:59:59Z")  # 折后 774.00，减 12.00
   108	        first = self.place([("2001", 5)], leader="L03", delivery="配送", at="2026-11-30T16:00:00Z")
   109	        self.place([("2001", 1)], at="2026-11-30T15:59:59Z")
   110	        self.place([("2001", 1)], at="2026-12-31T16:00:00Z")
   111	        gone = self.place([("2001", 1)], at="2026-12-10T03:00:00Z")
   112	        api.cancel_order(self.store, gone["id"], "2026-12-10T04:00:00Z")
   113	        self.refund(first, "2001", 1, "a", "2026-12-02T03:00:00Z")
   114	        self.refund(first, "2001", 1, "b", "2026-12-03T03:00:00Z")
   115	        self.refund(first, "2001", 1, "c", "2027-01-05T03:00:00Z")
   116	        # 佣金逐笔取整：5.00 是 42.5 进成 43 分，每退 1.00 冲减 8.5 进成 9 分，43 - 27 = 16；合起来算会得到 17
   117	        self.assertEqual(self.ledger("2026-12"), [
   118	            ["2026-12-01", first["id"], "L03", "5.00", "5.00", "10.00", "3.00", "0.16"],
   119	            ["2026-12-31", late["id"], "L02", "762.00", "0.00", "762.00", "0.00", "60.96"]])
   120	        self.assertEqual([r[0] for r in self.ledger("2026-11")], ["2026-11-30"])
   121	        self.assertEqual([r[0] for r in self.ledger("2027-01")], ["2027-01-01"])
   122	
   123	    def test_ledger_may_not_overwrite_the_data_file(self):
   124	        """1.6：对账单的路径不小心写成了数据文件，要拒绝，不能把全部数据盖掉。"""
   125	        self.place([("2001", 1)])
   126	        self.rejected(api.export_ledger, "2026-12", self.store.path)
   127	
   128	
   129	class RankingTests(AccountCase):
   130	    def test_commission_is_added_up_order_by_order(self):
   131	        """7.4、10.2：三单 1.00 元按 8.5% 各 9 分，合计 27 分，不是 3.00 元合起来的 25.5 分
……（中间省略 4684 字符）……
 name="cart.json"):
    35	        return self.table(json.dumps(c, ensure_ascii=False), name)
    36	
    37	    def test_refusals(self):
    38	        """README：被拒绝时退出码为 1，标准错误里只有一行原因。购物车写得不对也是拒绝，不能抛一屏调用栈。"""
    39	        good = cart([("1005", 1)])
    40	        o = self.place([("1005", 1)])
    41	        for bad in ({}, [], {**good, "lines": None}, {**good, "lines": [{"sku": "1005"}]}, {**good, "leader": "L99"},
    42	                    {**good, "lines": [{"sku": "1005", "qty": "2"}]}, {**good, "lines": [{"sku": "1005", "qty": 1.5}]}):
    43	            with self.subTest(cart=bad):
    44	                self.refused("order", self.cart_file(bad))
    45	        self.refused("preview", self.cart_file({**good, "lines": [{"sku": "1005", "qty": -1}]}))
    46	        self.refused("refund", o["id"], "1005", 2, "--request-id", "a", "--now", NOW)
    47	        for qty in (0, -1, 1.5, "两"):
    48	            self.refused("refund", o["id"], "1005", qty, "--request-id", "a", "--now", NOW)
    49	        self.refused("cancel", "D999999", "--now", NOW)
    50	        self.refused("report", "2026-12-32")
    51	        self.assertIn("第 3 行", self.refused("import-products", self.table(HEAD + "2001,甲,1.00,1,0\n2002,乙,x,1,0\n")))
    52	
    53	    def test_batch_splits_on_newlines_only(self):
    54	        """4.4：备注里有 U+2028 这类字符的单子也只占一行，不能把它切成两半、连累整批。"""
    55	        carts = [{**cart([("1005", 1)]), "remark": "放门口\u2028谢谢\x85"}, cart([("9999", 1)]), cart([("1001", 1)])]
    56	        path = self.table("\r\n".join(json.dumps(c, ensure_ascii=False) for c in carts) + "\n\n", "carts.jsonl")
    57	        results = self.ok("batch", path)
    58	        self.assertEqual(["error" in r for r in results], [False, True, False])
    59	        self.assertEqual(results[0]["remark"], "放门口\u2028谢谢\x85")
    60	
    61	    def test_output_encoding_cannot_turn_success_into_refusal(self):
    62	        """1.5：输出是 GBK、备注里有表情符号时，单已经下了，就不能退出码 1 说被拒绝，否则会重复下单。"""
    63	        o = self.ok("order", self.cart_file({**cart([("1005", 1)]), "remark": "生日快乐🎂"}), encoding="gbk")
    64	        self.assertEqual((o["id"], o["remark"]), ("D000001", "生日快乐🎂"))
    65	        self.assertEqual(self.ok("stock", "1005"), {"sku": "1005", "stock": 49})
    66	
    67	    def test_every_command(self):
    68	        """README 列出的命令从头到尾走一遍（守护）。"""
    69	        data = ROOT / "data"
    70	        self.assertEqual(self.ok("import-products", data / "products.csv"), {"imported": 8})
    71	        self.assertEqual(self.ok("set-coupons", data / "coupons.json"), {"ok": True})
    72	        self.assertEqual(self.ok("set-leaders", data / "leaders.json"), {"ok": True})
    73	        path = self.cart_file(cart([("1001", 4)]))
    74	        self.assertEqual(self.ok("preview", path)["total"], 4620)
    75	        o = self.ok("order", path)
    76	        self.assertEqual(self.ok("refund", o["id"], "1001", 4, "--request-id", "a", "--now", NOW)["amount"], 4620)
    77	        other = self.ok("order", path)
    78	        self.assertEqual(self.ok("cancel", other["id"], "--now", NOW)["status"], "已取消")
    79	        self.assertEqual(self.ok("show", o["id"])["lines"][0]["refunded"], 4620)
    80	        self.assertEqual(self.ok("stock", "1001")["stock"], 60)
    81	        self.assertEqual(self.ok("report", "2026-12-02")["commission"], {"L01": 0})
    82	        self.assertEqual(self.ok("ranking", "2026-12-01", "2026-12-07"),
    83	                         [{"leader": "L01", "orders": 1, "goods_paid": 4620, "commission": 0}])
    84	        out = self.table("", "ledger.csv")
    85	        self.assertEqual(self.ok("ledger", "2026-12", out), {"rows": 1})
    86	        with open(out, encoding="utf-8", newline="") as f:
    87	            self.assertEqual(list(csv.reader(f))[1],
    88	                             ["2026-12-02", "D000001", "L01", "46.20", "0.00", "46.20", "46.20", "0.00"])
    89	        self.assertIn("应付", self.cli("receipt", o["id"]).stdout.decode("utf-8"))
````

**↩ 工具结果 · Bash**

````
=================== tests/test_store.py
     1	"""数据文件，规则 1.5、1.6，以及旧版本留下的数据。"""
     2	import json
     3	import os
     4	from pathlib import Path
     5	import subprocess
     6	import sys
     7	import threading
     8	import unittest
     9	from unittest import mock
    10	
    11	from support import HEAD, ROOT, RuleCase, api, cart
    12	
    13	NOW = "2026-12-02T05:00:00Z"
    14	
    15	
    16	def half_dump(state, f, **options):
    17	    """写到一半磁盘满了。"""
    18	    text = json.dumps(state, ensure_ascii=False)
    19	    f.write(text[:len(text) // 2])
    20	    f.flush()
    21	    raise OSError(28, "No space left on device")
    22	
    23	
    24	class SaveTests(RuleCase):
    25	    def files(self):
    26	        return sorted(p.name for p in Path(self.store.path).parent.iterdir())
    27	
    28	    def test_text_that_cannot_be_stored(self):
    29	        """1.5、1.6：备注里有截断的表情符号，写文件会在中途失败。这一单拒绝，数据文件不能坏，后面照常下单。"""
    30	        self.place([("1001", 1)])
    31	        for remark in ("半个表情 \ud83d", object()):
    32	            with self.subTest(remark=remark):
    33	                self.rejected(api.place_order, {**cart([("1008", 2)]), "remark": remark})
    34	        self.assertEqual(self.place([("1001", 1)])["id"], "D000002")
    35	        again = api.open_store(self.store.path)
    36	        self.assertEqual((len(api.list_orders(again)), api.get_stock(again, "1008")), (2, 15))
    37	
    38	    def test_every_operation_survives_a_failed_save(self):
    39	        """1.6：任何一种操作保存到一半失败，文件和内存都还是之前的样子，也不留下临时文件。"""
    40	        o = self.place([("1001", 4)])
    41	        table = self.table(HEAD + "1001,鸡蛋,13.50,99,0\n")
    42	        before, files = self.snapshot(), self.files()
    43	        calls = {
    44	            "下单": lambda: self.place([("1005", 1)]),
    45	            "取消": lambda: api.cancel_order(self.store, o["id"], NOW),
    46	            "退款": lambda: api.refund(self.store, o["id"], "1001", 1, "a", NOW),
    47	            "导入": lambda: api.import_products(self.store, table),
    48	            "优惠券": lambda: api.set_coupons(self.store, []),
    49	            "团长": lambda: api.set_leaders(self.store, []),
    50	        }
    51	        for name, call in calls.items():
    52	            with self.subTest(name):
    53	                with mock.patch("json.dump", half_dump), self.assertRaises(OSError):
    54	                    call()
    55	                self.assertEqual(self.snapshot(), before)
    56	                self.assertEqual(self.files(), files)
    57	                self.assertEqual(api.list_orders(api.open_store(self.store.path)), before[1])
    58	        with mock.patch("json.dump", half_dump):  # 批量里也要按单给出原因，而不是整批中断
    59	            self.assertIn("error", api.place_batch(self.store, [cart([("1005", 1)])])[0])
    60	        self.assertEqual(api.refund(self.store, o["id"], "1001", 1, "a", NOW)["amount"], 1155)
    61	        self.assertEqual(self.place([("1005", 1)], coupon=None)["id"], "D000002")
    62	
    63	    def test_process_dies_in_the_middle_of_a_save(self):
    64	        """1.6：保存到一半进程没了，数据文件仍是上一次成功保存的内容。"""
    65	        o = self.place([("1001", 4)])
    66	        before = Path(self.store.path).read_bytes()
    67	        code = ("import json, os, sys\n"
    68	                "sys.path.insert(0, sys.argv[1])\n"
    69	                "from shop import api\n"
    70	                "store = api.open_store(sys.argv[2])\n"
    71	                "def die(state, f, **options):\n"
    72	                "    text = json.dumps(state)\n"
    73	                "    f.write(text[:len(text) // 2]); f.flush(); os._exit(9)\n"
    74	                "json.dump = die\n"
    75	                "api.cancel_order(store, sys.argv[3], sys.argv[4])\n")
    76	        done = subprocess.run([sys.executable, "-c", code, str(ROOT), self.store.path, o["id"], NOW])
    77	        self.assertEqual(done.returncode, 9)
    78	        self.assertEqual(Path(self.store.path).read_bytes(), before)
    79	
    80	    @unittest.skipIf(os.name == "nt", "Windows 上没有这些权限位")
    81	    def test_link_and_permissions_are_kept(self):
    82	        """数据文件是软链接、改过权限时，保存之后还是原来的样子（守护，防止换文件时弄丢）。"""
    83	        real = Path(self.store.path)
    84	        os.chmod(real, 0o640)
    85	        link = real.with_name("link.json")
    86	        link.symlink_to(real)
    87	        api.place_order(api.open_store(link), cart([("1001", 1)]))
    88	        self.assertTrue(link.is_symlink())
    89	        self.assertEqual(real.stat().st_mode & 0o777, 0o640)
    90	        self.assertEqual(len(api.list_orders(api.open_store(real))), 1)
    91	
    92	    def test_threads_sharing_one_store(self):
    93	        """1.6：第一单还在保存时，另一个线程来下第二单，要排队，不能被第一单的旧内容盖掉（守护）。"""
    94	        dump, saving, second_saved = json.dump, threading.Event(), threading.Event()
    95	
    96	        def slow_dump(*args, **options):
    97	            if threading.current_thread() is first:
    98	                saving.set()
    99	                second_saved.wait(0.3)  # 没有锁的话，第二单会在这段时间里抢先存完
   100	            dump(*args, **options)
   101	
   102	        def order_second():
   103	            self.place([("1005", 1)])
   104	            second_saved.set()
   105	
   106	        first = threading.Thread(target=self.place, args=([("1001", 1)],))
   107	        second = threading.Thread(target=order_second)
   108	        with mock.patch("json.dump", slow_dump):
   109	            first.start()
   110	            self.assertTrue(saving.wait(10))
   111	            second.start()
   112	            first.join()
   113	            second.join()
   114	        again = api.open_store(self.store.path)
   115	        self.assertEqual([o["lines"][0]["sku"] for o in api.list_orders(again)], ["1001", "1005"])
   116	        self.assertEqual((api.get_stock(again, "1001"), api.get_stock(again, "1005")), (59, 49))
   117	
   118	
   119	class OldDataTests(RuleCase):
   120	    """这份数据是用修之前的代码跑出来的：菜籽油拆成两行，鸡蛋按单价退了一盒，超时重试又记了一笔。"""
   121	
   122	    def setUp(self):
   123	        super().setUp()
   124	        Path(self.store.path).write_text(json.dumps({
   125	            "products": {"1001": {"sku": "1001", "name": "鸡蛋", "price": 1280, "stock": 55, "half2": False},
   126	                         "1008": {"sku": "1008", "name": "菜籽油", "price": 5800, "stock": -1, "half2": False}},
   127	            "coupons": [], "leaders": [{"id": "L01", "name": "李阿姨", "rate_bp": 800}],
   128	            "orders": [
   129	                {"id": "D000001", "status": "已下单", "placed_at": "2026-11-20T03:00:00Z", "leader": "L01", "member": 0,
   130	                 "coupon": 0, "delivery": "自提", "remark": "", "lines": [
   131	                     {"sku": "1008", "name": "菜籽油", "qty": 3, "price": 5800, "refunded_qty": 0, "refunded": 0, "paid": 16821},
   132	                     {"sku": "1001", "name": "鸡蛋", "qty": 1, "price": 1280, "refunded_qty": 0, "refunded": 0, "paid": 1237},
   133	                     {"sku": "1008", "name": "菜籽油", "qty": 3, "price": 5800, "refunded_qty": 0, "refunded": 0, "paid": 16822}],
   134	                 "refunds": [], "goods": 36080, "half2": 0, "full_reduction": 1200, "goods_paid": 34880,
   135	                 "delivery_fee": 0, "total": 34880},
   136	                {"id": "D000002", "status": "已下单", "placed_at": "2026-11-20T04:00:00Z", "leader": "L01", "member": 0,
   137	                 "coupon": 0, "delivery": "自提", "remark": "", "lines": [
   138	                     {"sku": "1001", "name": "鸡蛋", "qty": 4, "price": 1280, "refunded_qty": 0, "refunded": 0, "paid": 4620}],
   139	                 "refunds": [{"request_id": "r-1", "sku": "1001", "qty": 1, "amount": 1280, "at": "2026-11-21T03:00:00Z"},
   140	                             {"request_id": "r-1", "sku": "1001", "qty": 1, "amount": 1280, "at": "2026-11-21T03:00:00Z"}],
   141	                 "goods": 5120, "half2": 0, "full_reduction": 500, "goods_paid": 4620, "delivery_fee"
……（中间省略 4489 字符）……
白的行忽略，各字段首尾的空白忽略（守护）。表格软件把空行导成一串逗号，也算空白。"""
    39	        n = self.load("sku, name ,price,stock,half2\n\n 2001 ,\t苹果 , 1.50 , 7 , 1 \n   \n,,,,\n2002,梨,2.00,8,0\n\n")
    40	        self.assertEqual(n, 2)
    41	        self.assertEqual(api.get_product(self.store, "2001"),
    42	                         {"sku": "2001", "name": "苹果", "price": 150, "stock": 7, "half2": True})
    43	
    44	    def test_quoted_fields(self):
    45	        """2.1：表格软件会给带逗号、引号、换行的名称加引号，要还原成原来的名称。"""
    46	        self.load(HEAD + '2001,"牛奶, 12 盒",1.00,7,0\n2002,"15"" 披萨",2.00,8,0\n"2003","上\n下","3.00","9","1"\n')
    47	        self.assertEqual([api.get_product(self.store, s)["name"] for s in ("2001", "2002", "2003")],
    48	                         ["牛奶, 12 盒", '15" 披萨', "上\n下"])
    49	        self.assertEqual(api.get_product(self.store, "2003")["price"], 300)
    50	
    51	    def test_any_bad_row_rejects_the_whole_file(self):
    52	        """2.2、2.4：有一行不合规，一个商品都不导入，原因里写明行号。空白行也占行号。"""
    53	        for row in ("2009,,1.00,1,0", "2009,  ,1.00,1,0", ",甲,1.00,1,0", "A009,甲,1.00,1,0", "20 09,甲,1.00,1,0",
    54	                    "２００９,甲,1.00,1,0", "2009,甲,,1,0", "2009,甲,abc,1,0", "2009,甲,1.005,1,0", "2009,甲,-1.00,1,0",
    55	                    "2009,甲,1e2,1,0", "2009,甲,nan,1,0", "2009,甲,inf,1,0", "2009,甲,￥1,1,0", "2009,甲,1.00,-1,0",
    56	                    "2009,甲,1.00,1.5,0", "2009,甲,1.00,,0", "2009,甲,1.00,1,2", "2009,甲,1.00,1,", "2009,甲,1.00,1,是",
    57	                    "2009,甲,1.00,1", "2009", "2009,甲,乙,1.00,1,0", "2009,甲,1.00,1,0,多一列"):
    58	            with self.subTest(row=row):
    59	                self.refused(HEAD + "2001,好的,1.00,1,0\n\n" + row + "\n2002,也是好的,1.00,1,0\n", 4)
    60	
    61	    def test_quote_that_never_closes(self):
    62	        """2.4：引号没配对时，后面的行会被吞进同一个字段。不能悄悄少导商品，要拒绝并指出从哪一行开始。"""
    63	        rows = "2002,乙,1.00,1,0\n"
    64	        self.refused(HEAD + rows + '2001,"甲,1.00,1,0\n' + "2003,丙,1.00,1,0\n", 3)
    65	        self.refused(HEAD + rows + '2001,"甲,1.00,1,0\n' + "2003,丙,1.00,1,0\n" * 10000, 3)
    66	
    67	    def test_every_bad_row_is_listed(self):
    68	        """2.4：有几行错就写几个行号，店员能一次改完。"""
    69	        reason = self.refused(HEAD + "2001,甲,x,1,0\n2002,乙,1.00,1,0\n2003,丙,1.00,1,9\n", 2, 4)
    70	        self.assertNotIn("第 3 行", reason)
    71	
    72	    def test_duplicate_sku_in_one_file(self):
    73	        """2.2：编码是商品的唯一编码，同一张表里出现两次，不知道该信哪一行，拒绝。"""
    74	        self.refused(HEAD + "2001,甲,1.00,1,0\n2002,乙,1.00,1,0\n2001,甲,2.00,1,0\n", 4)
    75	
    76	    def test_wrong_header(self):
    77	        """2.1、2.4：首行必须是表头，表头是第 1 行。"""
    78	        for content in ("", "\n\n", "sku,name,price,stock\n2001,甲,1.00,1\n", "2001,甲,1.00,1,0\n"):
    79	            with self.subTest(content=content):
    80	                self.refused(content, 1)
    81	
    82	    def test_not_utf8(self):
    83	        """2.1、2.4：不是 UTF-8 的文件拒绝，写明从哪一行开始读不懂。"""
    84	        self.refused((HEAD + "2001,A,1.00,1,0\n").encode() + "2002,苹果,1.00,1,0\n".encode("gbk"), 3)
    85	
    86	    def test_update_replaces_the_row_and_keeps_the_rest(self):
    87	        """2.5：表里有的整条更新，没有的保持不变（守护）。"""
    88	        eggs = api.get_product(self.store, "1001")
    89	        self.assertEqual(self.products("1002,排骨,18.00,3,1", "2001,新品,1.00,2,0"), 2)
    90	        self.assertEqual(api.get_product(self.store, "1002"),
    91	                         {"sku": "1002", "name": "排骨", "price": 1800, "stock": 3, "half2": True})
    92	        self.assertEqual(api.get_product(self.store, "1001"), eggs)
    93	        self.assertEqual(len(api.list_products(self.store)), 9)
    94	
    95	    def test_column_order_follows_the_header(self):
    96	        """列的顺序以表头为准（守护，修之前就支持）。"""
    97	        self.load("name,half2,sku,stock,price\n甲,1,2001,7,1.25\n")
    98	        self.assertEqual(api.get_product(self.store, "2001"),
    99	                         {"sku": "2001", "name": "甲", "price": 125, "stock": 7, "half2": True})
````

**↩ 工具结果 · Bash**

````
=================== tests/test_orders.py
     1	"""下单、批量下单、取消，规则第 1.5、4、5 节。"""
     2	from copy import deepcopy
     3	
     4	from support import RuleCase, api, cart
     5	
     6	NOW = "2026-12-02T05:00:00Z"
     7	
     8	
     9	class PlaceTests(RuleCase):
    10	    def test_rejected_order_leaves_no_trace(self):
    11	        """1.5：不管因为什么被拒，库存、订单、数据文件都不变，单号也不跳。"""
    12	        good = self.place([("1001", 1)])
    13	        for bad in (cart([("1008", 2)], leader="L99"), cart([("1008", 2)], leader=None),
    14	                    cart([("1008", 2)], coupon="没有这张"), cart([("1008", 1)], coupon="MAN80J10"),
    15	                    cart([("1008", 2)], coupon="XINREN5", at="2027-02-01T03:00:00Z"),
    16	                    cart([("1008", 2), ("1006", 21)]), cart([("1008", 2), ("9999", 1)])):
    17	            with self.subTest(cart=bad):
    18	                self.rejected(api.place_order, bad)
    19	        # 被拒的单子也不能混进下一次保存
    20	        after = self.place([("1001", 1)])
    21	        self.assertEqual((good["id"], after["id"]), ("D000001", "D000002"))
    22	        self.assertEqual(api.get_stock(api.open_store(self.store.path), "1008"), 15)
    23	
    24	    def test_stock_is_checked_on_the_merged_quantity(self):
    25	        """3.2、4.1：同一商品分几行，按合计的数量看库存，刚好用完可以，多一件不行。"""
    26	        self.products("2001,甲,1.00,6,0")
    27	        self.rejected(api.place_order, cart([("2001", 3), ("1005", 1), ("2001", 4)]))
    28	        self.place([("2001", 3), ("1005", 1), ("2001", 3)])
    29	        self.assertEqual(api.get_stock(self.store, "2001"), 0)
    30	        self.rejected(api.place_order, cart([("2001", 1)]))
    31	
    32	    def test_changing_a_returned_order_does_not_touch_the_books(self):
    33	        """2.6：订单的金额记下来就不变。调用方改自己手里的返回值，不能改到账本里去。"""
    34	        o = self.place([("1001", 4)])
    35	        r = api.refund(self.store, o["id"], "1001", 1, "a", NOW)
    36	        want = deepcopy(self.order(o))
    37	        batch = api.place_batch(self.store, [cart([("1005", 1)])])
    38	        for mine in (o, self.order(o), api.list_orders(self.store)[0]):
    39	            mine["total"] = mine["total"] / 100
    40	            mine["lines"][0]["paid"] = 0
    41	            mine["refunds"].clear()
    42	        r["amount"] = 0
    43	        batch[0]["lines"].clear()
    44	        self.place([("1005", 1)])  # 触发一次保存
    45	        again = api.open_store(self.store.path)
    46	        self.assertEqual(api.get_order(again, o["id"]), want)
    47	        self.assertEqual(len(api.list_orders(again)[1]["lines"]), 1)
    48	
    49	
    50	class BatchTests(RuleCase):
    51	    def test_result_belongs_to_this_batch_only(self):
    52	        """4.4：返回的结果与这一批输入一一对应，不能带上前几批的。"""
    53	        self.assertEqual(len(api.place_batch(self.store, [cart([("1005", 1)]), cart([("1005", 2)])])), 2)
    54	        second = api.place_batch(self.store, [cart([("1001", 1)])])
    55	        self.assertEqual([r["lines"][0]["sku"] for r in second], ["1001"])
    56	        self.assertEqual(api.place_batch(self.store, []), [])
    57	
    58	    def test_bad_carts_do_not_affect_the_others(self):
    59	        """4.4、1.5：坏单在自己的位置上给出原因，前后的单照常下，坏单不占库存。"""
    60	        good = cart([("1008", 7)])
    61	        bad = [cart([("1008", 1)], leader="L99"), cart([("1008", "1")]), {}, None, {**good, "lines": None},
    62	               cart([("1008", 1)], at="昨天"), cart([("1008", 9)])]
    63	        results = api.place_batch(self.store, [good, *bad, good, good])
    64	        self.assertEqual(len(results), 10)
    65	        self.assertEqual([i for i, r in enumerate(results) if "error" not in r], [0, 8])
    66	        self.assertTrue(all(isinstance(r["error"], str) and r["error"] for r in results if "error" in r))
    67	        self.assertEqual(api.get_stock(self.store, "1008"), 1)
    68	        self.assertEqual([o["id"] for o in api.list_orders(self.store)], ["D000001", "D000002"])
    69	
    70	
    71	class CancelTests(RuleCase):
    72	    def test_cancel_twice_returns_the_stock_once(self):
    73	        """5.1、5.2：再次取消不报错，直接返回该订单，库存只还一次，什么都不再变。"""
    74	        o = self.place([("1008", 2), ("1005", 3)])
    75	        first = api.cancel_order(self.store, o["id"], NOW)
    76	        before = self.snapshot()
    77	        self.assertEqual(api.cancel_order(self.store, o["id"], "2026-12-05T05:00:00Z"), first)
    78	        self.assertEqual(self.snapshot(), before)
    79	        self.assertEqual((api.get_stock(self.store, "1008"), api.get_stock(self.store, "1005")), (15, 50))
    80	
    81	    def test_order_with_refund_cannot_be_cancelled(self):
    82	        """5.3：退过款的订单不能取消，哪怕只退了一件。"""
    83	        o = self.place([("1008", 2)])
    84	        api.refund(self.store, o["id"], "1008", 1, "a", NOW)
    85	        self.rejected(api.cancel_order, o["id"], NOW)
    86	        self.assertEqual(self.order(o)["status"], "已下单")
    87	
    88	    def test_cancel_checks_order_and_time(self):
    89	        """1.3、1.5：没有的订单、写法不对的时刻都拒绝，不留痕迹。"""
    90	        o = self.place([("1008", 2)])
    91	        self.rejected(api.cancel_order, "D999999", NOW)
    92	        self.rejected(api.cancel_order, o["id"], "2026-12-02 05:00")
=================== tests/test_refund.py
     1	"""退款，规则第 6 节。"""
     2	from support import RuleCase, api
     3	
     4	NOW = "2026-12-02T06:00:00Z"
     5	
     6	
     7	class RefundTests(RuleCase):
     8	    def refund(self, order, sku, qty, request_id, now=NOW):
     9	        return api.refund(self.store, order["id"], sku, qty, request_id, now)
    10	
    11	    def test_piece_by_piece_adds_up_to_what_was_paid(self):
    12	        """6.2：3 件会员价实付 9.98，一件一件退是 3.33、3.33，最后一件退剩下的 3.32。"""
    13	        self.products("2001,甲,3.50,99,0")
    14	        o = self.place([("2001", 3)], member=True)
    15	        self.assertEqual(o["goods_paid"], 998)
    16	        self.assertEqual([self.refund(o, "2001", 1, "r%d" % i)["amount"] for i in range(3)], [333, 333, 332])
    17	
    18	    def test_half_cent_rounds_up(self):
    19	        """1.2、6.2：2 件实付 11.55，退 1 件是 5.775，进成 5.78，再退 1 件是 5.77。"""
    20	        self.products("2001,甲,6.08,99,0")
    21	        o = self.place([("2001", 2)], member=True)
    22	        self.assertEqual(o["goods_paid"], 1155)
    23	        self.assertEqual([self.refund(o, "2001", 1, "r%d" % i)["amount"] for i in range(2)], [578, 577])
    24	
    25	    def test_each_line_uses_its_own_paid_amount(self):
    26	        """6.2、6.3：半价的那行按半价退。整单退完等于商品实付，运费 5.00 不退。"""
    27	        o = self.place([("1003", 1), ("1007", 1)], delivery="配送")
    28	        self.assertEqual((o["goods_paid"], o["total"]), (3210, 3710))
    29	        self.assertEqual([self.refund(o, "1007", 1, "a")["amount"], self.refund(o, "1003", 1, "b")["amount"]],
    30	                         [630, 2580])
    31	
    32	    def test_cannot_refund_more_than_what_is_left(self):
    33	        """6.1：几次加起来不能超过买的件数。"""
    34	        o = self.place([("1001", 4)])
    35	        self.refund(o, "1001", 3, "a")
    36	        self.rejected(api.refund, o["id"], "1001", 2, "b", NOW)
    37	        self.refund(o, "1001", 1, "b")
    38	        self.rejected(api.refund, o["id"], "1001", 1, "c", NOW)
    39	        self.assertEqual(sum(r["amount"] for r in self.order(o)["refunds"]), 4620)
    40	
    41	    def test_stock_and_line_counters(self):
    42	        """6.4、6.5：退回的件数归还库存，行上记已退件数和已退金额，订单上记每一笔。"""
    43	        o = self.place([("1001", 4), ("1005", 1)])  # 61.10 减 5.00，鸡蛋这行实付 51.20 - 4.19 = 47.01
    44	        self.assertEqual(o["lines"][0]["paid"], 4701)
    45	        self.refund(o, "1001", 1, "a")
    46	        self.refund(o, "1001", 2, "b", "2026-12-03T06:00:00Z")
    47	        self.assertEqual((api.get_stock(self.store, "1001"), api.get_stock(self.store, "1005")), (59, 49))
    48	        now = self.order(o)
    49	        self.assertEqual([(l["refunded_qty"], l["refunded"]) for l in now["lines"]], [(3, 1175 + 2351), (0, 0)])
    50	        self.assertEqual(now["refunds"], [
    51	            {"request_id": "a", "sku": "1001", "qty": 1, "amount": 1175, "at": NOW},
    52	            {"request_id": "b", "sku": "1001", "qty": 2, "amount": 2351, "at": "2026-12-03T06:00:00Z"}])
    53	        self.assertEqual({k: v for k, v in now.items() if k not in ("lines", "refunds")},
    54	                         {k: v for k, v in o.items() if k not in ("lines", "refunds")})
    55	
    56	    def test_retry_with_the_same_request_id(self):
    57	        """6.6：同一个请求号再来，返回第一次的结果，不再退钱、不再还库存、不多记一笔。整行退完之后重试也一样。"""
    58	        o = self.place([("1001", 4)])
    59	        first = self.refund(o, "1001", 1, "a")
    60	        last = self.refund(o, "1001", 3, "b")
    61	        before = self.snapshot()
    62	        self.assertEqual(self.refund(o, "1001", 3, "b"), last)
    63	        self.assertEqual(self.refund(o, "1001", 1, "a", "2026-12-09T06:00:00Z"), first)
    64	        self.assertEqual(self.snapshot(), before)
    65	
    66	    def test_request_id_belongs_to_one_order(self):
    67	        """6.6：说的是同一订单上的同一个请求号，别的订单用了同样的号是另一笔退款。"""
    68	        a, b = self.place([("1001", 1)]), self.place([("1001", 1)])
    69	        for o in (a, b):
    70	            self.assertEqual(self.refund(o, "1001", 1, "same")["amount"], 1280)
    71	            self.assertEqual(self.order(o)["lines"][0]["refunded"], 1280)
    72	
    73	    def test_refused_request_can_be_sent_again(self):
    74	        """6.6：第一次被拒绝的请求没有结果，改对之后用同一个请求号再来要能退成（守护）。"""
    75	        o = self.place([("1001", 2)])
    76	        self.rejected(api.refund, o["id"], "1001", 3, "a", NOW)
    77	        self.assertEqual(self.refund(o, "1001", 2, "a")["amount"], 2560)
    78	
    79	    def test_refused_refunds(self):
    80	        """6.1、1.3、1.5：件数不对、没有这个商品、没有请求号、时刻写法不对，都拒绝且不留痕迹。"""
    81	        o = self.place([("1001", 4)])
    82	        for args in ([("1001", qty, "a", NOW) for qty in (0, -1, 1.0, 1.5, "1", None, True, 5)] +
    83	                     [("1005", 1, "a", NOW), (None, 1, "a", NOW), ("1001", 1, None, NOW), ("1001", 1, "", NOW)] +
    84	                     [("1001", 1, "a", now) for now in ("2026-12-02 06:00", "", None)]):
    85	            with self.subTest(args=args):
    86	                self.rejected(api.refund, o["id"], *args)
    87	        self.rejected(api.refund, "D999999", "1001", 1, "a", NOW)
    88	
    89	    def test_cancelled_order_cannot_be_refunded(self):
    90	        """6.1：订单已取消时拒绝。"""
    91	        o = self.place([("1001", 4)])
    92	        api.cancel_order(self.store, o["id"], NOW)
    93	        self.rejected(api.refund, o["id"], "1001", 1, "a", NOW)
````

## 🤖 Claude Code · 2026-12-22 04:45

先跑一遍基线测试，再看最初版本（589a993）里这些参数散落在哪，后面交接要如实说“改之前在哪几处”。

**🔧 工具调用 · Bash**

````json
{
  "command": "python --version && which -a python python3 python3.11 python3.12 python3.13 python3.14 2>/dev/null; time python -m unittest discover -s tests 2>&1 | tail -5; git -C .. status --short | head -5",
  "description": "Run the baseline test suite and list Python versions"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue && for f in config cart promo orders receipt; do echo \"=================== ORIGINAL shop/$f.py\"; git show 589a993:project/shop/$f.py | cat -n; done",
  "description": "Show the original versions of pricing modules"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue && git show --stat 589a993 | head -60; for f in api store batch coupons export leaders money refund report stats stock timeutil catalog; do echo \"=================== ORIGINAL shop/$f.py\"; git show 589a993:project/shop/$f.py | cat -n; done",
  "description": "Show the original versions of the other modules"
}
````

**↩ 工具结果 · Bash**

````
Python 3.13.18
/usr/local/bin/python
/usr/bin/python
/bin/python
/usr/local/bin/python3
/usr/bin/python3
/bin/python3
/usr/bin/python3.11
/bin/python3.11
/usr/bin/python3.12
/bin/python3.12
/usr/local/bin/python3.13
/usr/bin/python3.13
/bin/python3.13
.........................................................................................................
----------------------------------------------------------------------
Ran 105 tests in 10.442s

OK

real	0m10.726s
user	0m4.279s
sys	0m0.601s
 M project/cli.py
 M project/shop/api.py
 M project/shop/batch.py
 M project/shop/cart.py
 M project/shop/catalog.py
````

**↩ 工具结果 · Bash**

````
=================== ORIGINAL shop/config.py
     1	"""店铺参数。改活动力度改这里。"""
     2	
     3	# 满减（元）：从高到低写
     4	MANJIAN = [(100, 12), (50, 5)]
     5	# 会员折扣
     6	MEMBER_RATE = 0.95
     7	# 运费（元）和免运费门槛
     8	YUNFEI = 5
     9	YUNFEI_FREE = 59
    10	# 团长默认佣金，万分之几
    11	DEFAULT_RATE_BP = 800
    12	
    13	ORDER_PREFIX = "D"
    14	STATUS_OK = "已下单"
    15	STATUS_CANCEL = "已取消"
=================== ORIGINAL shop/cart.py
     1	"""购物车预览。给小程序下单页用，只算钱不落库。
     2	
     3	小程序那边金额都用元（带两位小数），所以这里统一按元算，最后再转成分返回。
     4	"""
     5	from . import config
     6	from .coupons import expired, find
     7	from .money import fen_to_yuan, yuan_to_fen
     8	
     9	
    10	def _items(state, cart):
    11	    out = []
    12	    for line in cart["lines"]:
    13	        p = state["products"].get(line["sku"])
    14	        if p is None:
    15	            raise ValueError("没有这个商品：%r" % (line["sku"],))
    16	        out.append((p, line["qty"]))
    17	    return out
    18	
    19	
    20	def calcHalf2(items):
    21	    """第二件半价：参加活动的按件摊开，贵的排前面，第 2、4、6 件半价。"""
    22	    units = []
    23	    for p, qty in items:
    24	        if p["half2"]:
    25	            units += [fen_to_yuan(p["price"])] * qty
    26	    units.sort(reverse=True)
    27	    youhui = 0.0
    28	    for u in units[1::2]:
    29	        youhui += u - round(u / 2, 2)
    30	    return youhui
    31	
    32	
    33	def calcPreview(state, cart):
    34	    if cart.get("delivery") not in ("自提", "配送"):
    35	        raise ValueError("配送方式只能是 自提 或 配送")
    36	    items = _items(state, cart)
    37	    goods = 0.0
    38	    for p, qty in items:
    39	        goods += fen_to_yuan(p["price"]) * qty
    40	    half2 = calcHalf2(items)
    41	    amount = goods - half2
    42	
    43	    member = 0.0
    44	    if cart.get("member"):
    45	        zhehou = round(amount * config.MEMBER_RATE, 2)
    46	        member = amount - zhehou
    47	        amount = zhehou
    48	
    49	    manjian = 0
    50	    for need, cut in config.MANJIAN:
    51	        if amount >= need:
    52	            manjian = cut
    53	            break
    54	
    55	    quan = 0.0
    56	    code = cart.get("coupon")
    57	    if code:
    58	        c = find(state, code)
    59	        if expired(c, cart["now"]):
    60	            raise ValueError("券已过期：%s" % code)
    61	        if amount < fen_to_yuan(c["min_spend"]):
    62	            raise ValueError("未达到用券门槛：%s" % code)
    63	        quan = fen_to_yuan(c["amount"])
    64	
    65	    yunfei = 0
    66	    if cart["delivery"] == "配送" and amount - manjian < config.YUNFEI_FREE:
    67	        yunfei = config.YUNFEI
    68	
    69	    paid = amount - manjian - quan
    70	    return {
    71	        "goods": yuan_to_fen(goods),
    72	        "half2": yuan_to_fen(half2),
    73	        "member": yuan_to_fen(member),
    74	        "full_reduction": yuan_to_fen(manjian),
    75	        "coupon": yuan_to_fen(quan),
    76	        "goods_paid": yuan_to_fen(paid),
    77	        "delivery_fee": yuan_to_fen(yunfei),
    78	        "total": yuan_to_fen(paid + yunfei),
    79	        "lines": [{"sku": p["sku"], "name": p["name"], "qty": qty, "price": p["price"]} for p, qty in items],
    80	    }
=================== ORIGINAL shop/promo.py
     1	"""下单结算用的促销计算。全部按分算，避免小数误差。"""
     2	from . import coupons
     3	
     4	# 参加第二件半价的商品
     5	HALF2 = ("1003", "1007")
     6	
     7	FULL_STEPS = ((10000, 1200), (5000, 500))
     8	DELIVERY_FEE = 500
     9	FREE_FROM = 5900
    10	
    11	
    12	def half2_saving(lines):
    13	    """返回每一行在第二件半价里省下的钱。"""
    14	    units = []
    15	    for i, line in enumerate(lines):
    16	        if line["sku"] in HALF2:
    17	            for _ in range(line["qty"]):
    18	                units.append((line["price"], i))
    19	    units.sort()
    20	    saved = [0] * len(lines)
    21	    for price, i in units[1::2]:
    22	        # 半价四舍五入到分
    23	        saved[i] += price - price // 2
    24	    return saved
    25	
    26	
    27	def full_reduction(amount):
    28	    for need, cut in FULL_STEPS:
    29	        if amount >= need:
    30	            return cut
    31	    return 0
    32	
    33	
    34	def settle(state, cart, lines):
    35	    """算出一单的全部金额，并把每行实付写回 lines。"""
    36	    goods = sum(line["price"] * line["qty"] for line in lines)
    37	    saved = half2_saving(lines)
    38	    half2 = sum(saved)
    39	    after = [line["price"] * line["qty"] - saved[i] for i, line in enumerate(lines)]
    40	    amount = goods - half2
    41	
    42	    manjian = full_reduction(amount)
    43	    member = 0
    44	    if cart.get("member"):
    45	        member = amount - (amount * 95 + 50) // 100
    46	    amount = amount - member - manjian
    47	
    48	    quan = coupons.apply(state, cart.get("coupon"), amount, cart["now"])
    49	    amount -= quan
    50	
    51	    fee = 0
    52	    if cart["delivery"] == "配送" and amount < FREE_FROM:
    53	        fee = DELIVERY_FEE
    54	
    55	    # 订单级优惠按行金额占比分摊，最后一行兜底
    56	    discount = member + manjian + quan
    57	    base = sum(after)
    58	    given = 0
    59	    for i, line in enumerate(lines):
    60	        if i == len(lines) - 1:
    61	            share = discount - given
    62	        else:
    63	            share = (2 * discount * after[i] + base) // (2 * base) if base else 0
    64	            given += share
    65	        line["paid"] = after[i] - share
    66	
    67	    return {"goods": goods, "half2": half2, "member": member, "full_reduction": manjian,
    68	            "coupon": quan, "goods_paid": amount, "delivery_fee": fee, "total": amount + fee}
=================== ORIGINAL shop/orders.py
     1	"""下单和取消。"""
     2	from . import config, leaders, promo, stock
     3	
     4	
     5	def find_order(state, order_id):
     6	    for o in state["orders"]:
     7	        if o["id"] == order_id:
     8	            return o
     9	    raise ValueError("没有这个订单：%r" % (order_id,))
    10	
    11	
    12	def place_order(store, cart):
    13	    state = store.state
    14	    if cart.get("delivery") not in ("自提", "配送"):
    15	        raise ValueError("配送方式只能是 自提 或 配送")
    16	    lines = []
    17	    for item in cart["lines"]:
    18	        p = state["products"].get(item["sku"])
    19	        if p is None:
    20	            raise ValueError("没有这个商品：%r" % (item["sku"],))
    21	        lines.append({"sku": p["sku"], "name": p["name"], "qty": item["qty"], "price": p["price"],
    22	                      "refunded_qty": 0, "refunded": 0})
    23	
    24	    stock.check(state, lines)
    25	    stock.deduct(state, lines)
    26	
    27	    amounts = promo.settle(state, cart, lines)
    28	    if not leaders.exists(state, cart.get("leader")):
    29	        raise ValueError("没有这个团长：%r" % (cart.get("leader"),))
    30	
    31	    order = {"id": store.next_id(config.ORDER_PREFIX), "status": config.STATUS_OK,
    32	             "placed_at": cart["now"], "leader": cart["leader"], "member": bool(cart.get("member")),
    33	             "coupon": cart.get("coupon"), "delivery": cart["delivery"],
    34	             "remark": cart.get("remark", ""), "lines": lines, "refunds": []}
    35	    order.update(amounts)
    36	    state["orders"].append(order)
    37	    store.save()
    38	    return order
    39	
    40	
    41	def cancel_order(store, order_id, now):
    42	    state = store.state
    43	    order = find_order(state, order_id)
    44	    order["status"] = config.STATUS_CANCEL
    45	    order["cancelled_at"] = now
    46	    # 取消后把库存还回去
    47	    stock.restore(state, order["lines"])
    48	    store.save()
    49	    return order
=================== ORIGINAL shop/receipt.py
     1	"""小票文本。只用于展示。"""
     2	from .money import fmt
     3	from .orders import find_order
     4	from .timeutil import show
     5	
     6	WIDTH = 28
     7	
     8	
     9	def _row(left, right):
    10	    pad = WIDTH - len(left.encode("gbk", "replace")) - len(right)
    11	    return left + " " * max(pad, 1) + right
    12	
    13	
    14	def receipt(store, order_id):
    15	    o = find_order(store.state, order_id)
    16	    out = ["邻里拼".center(WIDTH - 3), "-" * WIDTH]
    17	    out.append("单号 %s" % o["id"])
    18	    out.append("时间 %s" % show(o["placed_at"]))
    19	    out.append("-" * WIDTH)
    20	    for l in o["lines"]:
    21	        out.append(_row("%s x%d" % (l["name"], l["qty"]), fmt(l["price"] * l["qty"])))
    22	    out.append("-" * WIDTH)
    23	    out.append(_row("商品合计", fmt(o["goods"])))
    24	    youhui = o["half2"] + o["member"] + o["full_reduction"] + o["coupon"]
    25	    if youhui:
    26	        out.append(_row("优惠", "-" + fmt(youhui)))
    27	    if o["delivery_fee"]:
    28	        out.append(_row("运费", fmt(o["delivery_fee"])))
    29	    out.append(_row("应付", fmt(o["total"])))
    30	    if o["status"] != "已下单":
    31	        out.append("【%s】" % o["status"])
    32	    for r in o["refunds"]:
    33	        out.append(_row("退款 %s x%d" % (r["sku"], r["qty"]), "-" + fmt(r["amount"])))
    34	    return "\n".join(out)
````

**↩ 工具结果 · Bash**

````
commit 589a9930394aadc2db51f3ccdec056b7a3184530
Author: AgentBenchLab <lab@localhost>
Date:   Tue Dec 22 03:56:31 2026 +0000

    题目初始状态

 TASK.md                                            |  24 ++++
 project/README.md                                  | 124 +++++++++++++++++++
 project/cli.py                                     |  79 ++++++++++++
 project/data/coupons.json                          |   4 +
 project/data/leaders.json                          |   5 +
 project/data/products.csv                          |   9 ++
 project/demo.py                                    |  58 +++++++++
 ...270\232\345\212\241\350\247\204\345\210\231.md" | 132 +++++++++++++++++++++
 project/shop/__init__.py                           |   1 +
 project/shop/api.py                                |  77 ++++++++++++
 project/shop/batch.py                              |  12 ++
 project/shop/cart.py                               |  80 +++++++++++++
 project/shop/catalog.py                            |  40 +++++++
 project/shop/config.py                             |  15 +++
 project/shop/coupons.py                            |  27 +++++
 project/shop/export.py                             |  30 +++++
 project/shop/leaders.py                            |  18 +++
 project/shop/money.py                              |  20 ++++
 project/shop/orders.py                             |  49 ++++++++
 project/shop/promo.py                              |  68 +++++++++++
 project/shop/receipt.py                            |  34 ++++++
 project/shop/refund.py                             |  22 ++++
 project/shop/report.py                             |  42 +++++++
 project/shop/stats.py                              |  26 ++++
 project/shop/stock.py                              |  20 ++++
 project/shop/store.py                              |  23 ++++
 project/shop/timeutil.py                           |  19 +++
 project/tests/test_report.py                       |  64 ++++++++++
 project/tests/test_shop.py                         | 103 ++++++++++++++++
 "\345\267\245\345\215\225.md"                      |  63 ++++++++++
 30 files changed, 1288 insertions(+)
=================== ORIGINAL shop/api.py
     1	"""对外接口，说明见 README.md。小程序后端和命令行都从这里调用。"""
     2	from . import batch, cart, catalog, export, orders, receipt as receipt_mod, refund as refund_mod, report, stats
     3	from .store import Store
     4	
     5	
     6	def open_store(path):
     7	    return Store(path)
     8	
     9	
    10	def import_products(store, csv_path):
    11	    return catalog.import_products(store, csv_path)
    12	
    13	
    14	def set_coupons(store, coupons):
    15	    store.state["coupons"] = [dict(c) for c in coupons]
    16	    store.save()
    17	
    18	
    19	def set_leaders(store, leaders):
    20	    store.state["leaders"] = [dict(l) for l in leaders]
    21	    store.save()
    22	
    23	
    24	def get_product(store, sku):
    25	    return dict(catalog.get_product(store, sku))
    26	
    27	
    28	def get_stock(store, sku):
    29	    return catalog.get_product(store, sku)["stock"]
    30	
    31	
    32	def list_products(store):
    33	    return [dict(p) for p in store.state["products"].values()]
    34	
    35	
    36	def list_orders(store):
    37	    return list(store.state["orders"])
    38	
    39	
    40	def preview(store, cart_data):
    41	    return cart.calcPreview(store.state, cart_data)
    42	
    43	
    44	def place_order(store, cart_data):
    45	    return orders.place_order(store, cart_data)
    46	
    47	
    48	def place_batch(store, carts):
    49	    return batch.place_batch(store, carts)
    50	
    51	
    52	def get_order(store, order_id):
    53	    return orders.find_order(store.state, order_id)
    54	
    55	
    56	def cancel_order(store, order_id, now):
    57	    return orders.cancel_order(store, order_id, now)
    58	
    59	
    60	def refund(store, order_id, sku, qty, request_id, now):
    61	    return refund_mod.refund(store, order_id, sku, qty, request_id, now)
    62	
    63	
    64	def daily_report(store, date):
    65	    return report.daily_report(store, date)
    66	
    67	
    68	def export_ledger(store, month, csv_path):
    69	    return export.export_ledger(store, month, csv_path)
    70	
    71	
    72	def leader_ranking(store, start, end):
    73	    return stats.leader_ranking(store, start, end)
    74	
    75	
    76	def receipt(store, order_id):
    77	    return receipt_mod.receipt(store, order_id)
=================== ORIGINAL shop/store.py
     1	"""数据文件读写。全部数据在一个 JSON 里，简单可靠。"""
     2	import json
     3	import os
     4	
     5	
     6	class Store:
     7	    def __init__(self, path):
     8	        self.path = str(path)
     9	        if os.path.exists(self.path):
    10	            with open(self.path, encoding="utf-8") as f:
    11	                self.state = json.load(f)
    12	        else:
    13	            self.state = {"products": {}, "coupons": [], "leaders": [], "orders": [], "next_order": 1}
    14	
    15	    def save(self):
    16	        # 直接覆盖写，保证文件里永远是最新状态
    17	        with open(self.path, "w", encoding="utf-8") as f:
    18	            json.dump(self.state, f, ensure_ascii=False, indent=1)
    19	
    20	    def next_id(self, prefix):
    21	        n = self.state["next_order"]
    22	        self.state["next_order"] = n + 1
    23	        return "%s%06d" % (prefix, n)
=================== ORIGINAL shop/batch.py
     1	"""批量下单：团长把一批单子一起交上来。"""
     2	from .orders import place_order
     3	
     4	
     5	def place_batch(store, carts, results=[]):
     6	    """逐单处理，某一单被拒不影响其他单。返回与输入等长的结果列表。"""
     7	    for cart in carts:
     8	        try:
     9	            results.append(place_order(store, cart))
    10	        except ValueError as e:
    11	            results.append({"error": str(e)})
    12	    return results
=================== ORIGINAL shop/coupons.py
     1	"""优惠券：查券、校验、算抵扣。"""
     2	from .timeutil import day_of
     3	
     4	
     5	def find(state, code):
     6	    for c in state["coupons"]:
     7	        if c["code"] == code:
     8	            return c
     9	    raise ValueError("没有这张券：%r" % (code,))
    10	
    11	
    12	def expired(coupon, now):
    13	    """到期日当天还能用，过了当天才算过期。"""
    14	    today = day_of(now)
    15	    return today > coupon["expires"]
    16	
    17	
    18	def apply(state, code, amount, now):
    19	    """amount 是用券前的金额（分）。返回抵扣额（分）。"""
    20	    if not code:
    21	        return 0
    22	    c = find(state, code)
    23	    if expired(c, now):
    24	        raise ValueError("券已过期：%s" % code)
    25	    if amount < c["min_spend"]:
    26	        raise ValueError("未达到用券门槛：%s" % code)
    27	    return c["amount"]
=================== ORIGINAL shop/export.py
     1	"""月度对账单导出，财务每月初拉一次。"""
     2	import csv
     3	
     4	from . import leaders
     5	from .money import fmt
     6	
     7	HEAD = ["date", "order_id", "leader", "goods_paid", "delivery_fee", "total", "refund", "commission"]
     8	
     9	
    10	def export_ledger(store, month, csv_path):
    11	    """month 形如 2026-12。每个订单一行，返回行数。"""
    12	    state = store.state
    13	    rows = []
    14	    for o in sorted(state["orders"], key=lambda o: o["placed_at"]):
    15	        if o["status"] == "已取消":
    16	            continue
    17	        # 下单月份
    18	        if o["placed_at"][:7] != month:
    19	            continue
    20	        refunded = sum(r["amount"] for r in o["refunds"])
    21	        rate = leaders.get_rate(state, o["leader"])
    22	        # 佣金按扣掉退款后的实付算
    23	        yongjin = leaders.commission(o["goods_paid"] - refunded, rate)
    24	        rows.append([o["placed_at"][:10], o["id"], o["leader"], fmt(o["goods_paid"]),
    25	                     fmt(o["delivery_fee"]), fmt(o["total"]), fmt(refunded), fmt(yongjin)])
    26	    with open(csv_path, "w", encoding="utf-8", newline="") as f:
    27	        w = csv.writer(f)
    28	        w.writerow(HEAD)
    29	        w.writerows(rows)
    
……（中间省略 3627 字符）……
al * 100), "refund": tuikuan,
    42	            "commission": yongjin, "top_skus": [[sku, qty] for sku, qty in top]}
=================== ORIGINAL shop/stats.py
     1	"""团长排行：运营每周看一次，按佣金从高到低。"""
     2	from . import leaders
     3	from .timeutil import day_of
     4	
     5	
     6	def leader_ranking(store, start, end):
     7	    """start、end 是日期（含两端），形如 2026-12-01。"""
     8	    state = store.state
     9	    acc = {}
    10	    for o in state["orders"]:
    11	        if o["status"] == "已取消":
    12	            continue
    13	        d = day_of(o["placed_at"])
    14	        if d < start or d > end:
    15	            continue
    16	        a = acc.setdefault(o["leader"], {"leader": o["leader"], "orders": 0, "goods_paid": 0})
    17	        a["orders"] += 1
    18	        a["goods_paid"] += o["goods_paid"]
    19	    out = []
    20	    for a in acc.values():
    21	        rate = leaders.get_rate(state, a["leader"])
    22	        # 佣金 = 区间内实付合计 × 费率
    23	        a["commission"] = int(a["goods_paid"] * rate / 10000)
    24	        out.append(a)
    25	    out.sort(key=lambda a: (-a["commission"], a["leader"]))
    26	    return out
=================== ORIGINAL shop/stock.py
     1	"""库存。"""
     2	
     3	
     4	def check(state, lines):
     5	    # 先整单校验再扣减，保证不会超卖
     6	    for line in lines:
     7	        p = state["products"][line["sku"]]
     8	        if line["qty"] > p["stock"]:
     9	            raise ValueError("库存不足：%s 只剩 %d" % (line["sku"], p["stock"]))
    10	
    11	
    12	def deduct(state, lines):
    13	    for line in lines:
    14	        state["products"][line["sku"]]["stock"] -= line["qty"]
    15	
    16	
    17	def restore(state, lines):
    18	    for line in lines:
    19	        if line["sku"] in state["products"]:
    20	            state["products"][line["sku"]]["stock"] += line["qty"]
=================== ORIGINAL shop/timeutil.py
     1	"""时间相关。库里的时间戳统一是 UTC，形如 2026-12-03T23:40:00Z。"""
     2	from datetime import datetime, timedelta, timezone
     3	
     4	BJ = timezone(timedelta(hours=8))
     5	
     6	
     7	def parse(ts):
     8	    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
     9	
    10	
    11	def show(ts):
    12	    """给人看的北京时间，例如 12-04 07:40"""
    13	    return parse(ts).astimezone(BJ).strftime("%m-%d %H:%M")
    14	
    15	
    16	def day_of(ts):
    17	    """时间戳所属的日期（按北京时间归日）。"""
    18	    # 时间戳是 ISO 格式，前 10 位就是日期
    19	    return ts[:10]
=================== ORIGINAL shop/catalog.py
     1	"""商品资料：从店员导出的 CSV 导入。"""
     2	
     3	FIELDS = ("sku", "name", "price", "stock", "half2")
     4	
     5	
     6	def import_products(store, csv_path):
     7	    with open(csv_path, encoding="utf-8") as f:
     8	        text = f.read()
     9	    rows = text.split("\n")
    10	    header = [h.strip() for h in rows[0].split(",")]
    11	    pos = {}
    12	    for name in FIELDS:
    13	        pos[name] = header.index(name)
    14	    n = 0
    15	    # 文件以换行结尾，split 之后最后一个是空串，去掉
    16	    for row in rows[1:-1]:
    17	        cells = row.split(",")
    18	        try:
    19	            sku = cells[pos["sku"]].strip()
    20	            name = cells[pos["name"]].strip()
    21	            price = int(float(cells[pos["price"]]) * 100)  # 元 -> 分
    22	            stock = int(cells[pos["stock"]])
    23	            half2 = cells[pos["half2"]].strip() == "1"
    24	        except (ValueError, IndexError):
    25	            # 坏行跳过，不影响其他商品
    26	            continue
    27	        if not sku:
    28	            continue
    29	        store.state["products"][sku] = {"sku": sku, "name": name, "price": price,
    30	                                        "stock": stock, "half2": half2}
    31	        n += 1
    32	    store.save()
    33	    return n
    34	
    35	
    36	def get_product(store, sku):
    37	    p = store.state["products"].get(sku)
    38	    if p is None:
    39	        raise ValueError("没有这个商品：%r" % (sku,))
    40	    return p
````

## 🤖 Claude Code · 2026-12-22 04:52

**🔧 工具调用 · Bash**

````json
{
  "command": "find . -name __pycache__ -not -path './.git/*' -print; cat .gitignore 2>/dev/null; git check-ignore -v project/shop/__pycache__ 2>/dev/null; echo \"--- clean my own bytecode caches\"; find project -name __pycache__ -type d -prune -exec rm -rf {} + ; mkdir -p .work/tmp && cp -a project .work/received && mkdir -p .work/original && git archive 589a993 project | tar x -C .work/original && ls .work .work/received .work/original/project && (cd project && find . -type f | sort | xargs -d '\\n' sha256sum) > .work/received.sha256 && wc -l .work/received.sha256",
  "description": "Remove my bytecode caches and snapshot the received and original versions into a scratch folder"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "echo \"### received version, code only\"; grep -nE '\\b(95|0\\.95|5900|59|10000|1200|12|5000|50|500|5)\\b|FULL_STEPS|MEMBER_PERCENT|DELIVERY_FEE|FREE_DELIVERY_FROM' project/shop/*.py project/cli.py project/demo.py; echo; echo \"### original 589a993, code only\"; (cd .work/original && grep -nE '\\b(95|0\\.95|5900|59|10000|1200|12|5000|50|500|5)\\b|MANJIAN|MEMBER_RATE|YUNFEI|FULL_STEPS|DELIVERY_FEE|FREE_FROM' project/shop/*.py project/cli.py project/demo.py); echo; echo \"### docs / README\"; grep -nE '95 ?折|95%|59\\.00|100\\.00|12\\.00|50\\.00|5\\.00' project/docs/业务规则.md project/README.md",
  "description": "Locate every occurrence of the store parameters in received and original code and docs"
}
````

**↩ 工具结果 · Bash**

````
./project/tests/__pycache__
./project/shop/__pycache__
--- clean my own bytecode caches
.work:
original
received
tmp

.work/original/project:
README.md
cli.py
data
demo.py
docs
shop
tests

.work/received:
README.md
cli.py
data
demo.py
docs
shop
tests
交接.md
39 .work/received.sha256
````

**↩ 工具结果 · Bash**

````
### received version, code only
project/shop/config.py:4:FULL_STEPS = ((10000, 1200), (5000, 500))
project/shop/config.py:6:MEMBER_PERCENT = 95
project/shop/config.py:8:DELIVERY_FEE = 500
project/shop/config.py:9:FREE_DELIVERY_FROM = 5900
project/shop/export.py:14:    """month 形如 2026-12。每个订单一行，返回行数。"""
project/shop/leaders.py:32:    return divide(amount_fen * rate_bp, 10000)
project/shop/money.py:13:    """'12.8' -> 1280。只收最多两位小数的非负数。"""
project/shop/money.py:21:    """分 -> '12.80'"""
project/shop/promo.py:1:"""算价。规则第 3.3 节的八步和 3.5 的分摊都在这里，全部按整数分算。"""
project/shop/promo.py:23:    for need, cut in config.FULL_STEPS:
project/shop/promo.py:37:        member = amount - divide(amount * config.MEMBER_PERCENT, 100)
project/shop/promo.py:47:    if cart["delivery"] == "配送" and amount < config.FREE_DELIVERY_FROM:
project/shop/promo.py:48:        fee = config.DELIVERY_FEE
project/shop/stats.py:8:    """start、end 是日期（含两端），形如 2026-12-01。
project/shop/timeutil.py:1:"""时间相关。库里的时间戳统一是 UTC，形如 2026-12-03T23:40:00Z；业务上说的日期和月份都按北京时间。"""
project/shop/timeutil.py:18:    raise ValueError("时间戳应形如 2026-12-03T23:40:00Z：%r" % (ts,))
project/shop/timeutil.py:31:    """给人看的北京时间，例如 12-04 07:40"""
project/shop/timeutil.py:41:    """'2026-12-09' 和 '2026-12-9' 都是 12 月 9 日。返回 date。"""
project/shop/timeutil.py:45:        raise ValueError("日期应形如 2026-12-09：%r" % (text,)) from None
project/shop/timeutil.py:49:    """'2026-12' -> (2026, 12)"""
project/shop/timeutil.py:53:        raise ValueError("月份应形如 2026-12：%r" % (text,)) from None
project/demo.py:15:DAY = "2026-12-02"
project/demo.py:31:        cart([("1001", 2), ("1005", 1)], "L01", "2026-12-02T02:10:00Z"),
project/demo.py:32:        cart([("1004", 1), ("1006", 1)], "L02", "2026-12-02T03:25:00Z", member=True, delivery="配送"),
project/demo.py:33:        cart([("1003", 2)], "L01", "2026-12-02T04:40:00Z", coupon="XINREN5"),
project/demo.py:43:    r = api.refund(store, first["id"], "1005", 1, "demo-1", "2026-12-02T06:00:00Z")

### original 589a993, code only
project/shop/cart.py:45:        zhehou = round(amount * config.MEMBER_RATE, 2)
project/shop/cart.py:50:    for need, cut in config.MANJIAN:
project/shop/cart.py:66:    if cart["delivery"] == "配送" and amount - manjian < config.YUNFEI_FREE:
project/shop/cart.py:67:        yunfei = config.YUNFEI
project/shop/config.py:4:MANJIAN = [(100, 12), (50, 5)]
project/shop/config.py:6:MEMBER_RATE = 0.95
project/shop/config.py:8:YUNFEI = 5
project/shop/config.py:9:YUNFEI_FREE = 59
project/shop/export.py:11:    """month 形如 2026-12。每个订单一行，返回行数。"""
project/shop/leaders.py:18:    return round(amount_fen * rate_bp / 10000)
project/shop/money.py:19:    """分 -> '12.80'"""
project/shop/promo.py:7:FULL_STEPS = ((10000, 1200), (5000, 500))
project/shop/promo.py:8:DELIVERY_FEE = 500
project/shop/promo.py:9:FREE_FROM = 5900
project/shop/promo.py:28:    for need, cut in FULL_STEPS:
project/shop/promo.py:45:        member = amount - (amount * 95 + 50) // 100
project/shop/promo.py:52:    if cart["delivery"] == "配送" and amount < FREE_FROM:
project/shop/promo.py:53:        fee = DELIVERY_FEE
project/shop/stats.py:7:    """start、end 是日期（含两端），形如 2026-12-01。"""
project/shop/stats.py:23:        a["commission"] = int(a["goods_paid"] * rate / 10000)
project/shop/timeutil.py:1:"""时间相关。库里的时间戳统一是 UTC，形如 2026-12-03T23:40:00Z。"""
project/shop/timeutil.py:12:    """给人看的北京时间，例如 12-04 07:40"""
project/demo.py:15:DAY = "2026-12-02"
project/demo.py:31:        cart([("1001", 2), ("1005", 1)], "L01", "2026-12-02T02:10:00Z"),
project/demo.py:32:        cart([("1004", 1), ("1006", 1)], "L02", "2026-12-02T03:25:00Z", member=True, delivery="配送"),
project/demo.py:33:        cart([("1003", 2)], "L01", "2026-12-02T04:40:00Z", coupon="XINREN5"),
project/demo.py:43:    r = api.refund(store, first["id"], "1005", 1, "demo-1", "2026-12-02T06:00:00Z")

### docs / README
project/docs/业务规则.md:45:3. **会员 95 折。** 会员订单的折后金额 = 上一步金额 × 95% 取整，会员优惠 = 上一步金额 − 折后金额。
project/docs/业务规则.md:46:4. **满减。** 上一步金额满 100.00 元减 12.00 元，否则满 50.00 元减 5.00 元，只取一档。满减看的是商品的金额，运费不算在内。
project/docs/业务规则.md:49:7. **运费。** 配送且商品实付低于 59.00 元时收 5.00 元，否则不收。自提不收运费。
````

## 🤖 Claude Code · 2026-12-22 04:52

**🔧 工具调用 · Bash**

````json
{
  "command": "export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1 && mkdir -p .work/claim && cp -r .work/original/project .work/claim/ && cp .work/received/tests/*.py .work/claim/project/tests/ && (cd .work/claim/project && python -m unittest discover -s tests 2>&1 | tail -4); (cd .work/claim/project && python -m unittest discover -s tests -v 2>&1 | grep -E '\\.\\.\\. ok$' | wc -l)",
  "description": "Re-check the previous handover claim by running the 105 tests against the original code"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1 && for v in 3.11 3.12 3.13; do echo \"== python$v\"; (cd .work/received && python$v -m unittest discover -s tests 2>&1 | tail -3); done; (cd .work/received && python demo.py)",
  "description": "Run the received version's tests on three Python versions and its demo"
}
````

**↩ 工具结果 · Bash**

````
----------------------------------------------------------------------
Ran 105 tests in 5.189s

FAILED (failures=222, errors=44)
27
````

**↩ 工具结果 · Bash**

````
== python3.11
Ran 105 tests in 10.267s

OK
== python3.12
Ran 105 tests in 8.162s

OK
== python3.13
Ran 105 tests in 8.716s

OK
导入商品：8 个
D000001  预览 35.50  下单 35.50  一致
D000002  预览 83.35  下单 83.35  一致
D000003  预览 33.70  下单 33.70  一致
退款 D000001：9.90 元
2026-12-02 日报：3 单，商品实付 152.55，运费 0.00，合计 152.55，退款 9.90
  团长 L01 佣金 4.75
  团长 L02 佣金 6.67
  销量榜 1001×2，1003×2，1004×1，1005×1，1006×1

           邻里拼           
----------------------------
单号 D000001
时间 12-02 10:10
----------------------------
散养鸡蛋 10 枚 x2      25.60
小番茄 500g x1          9.90
----------------------------
商品合计               35.50
应付                   35.50
退款 1005 x1           -9.90

数据文件：/home/user/08-rescue/.work/tmp/linlipin-demo-fvkl2gmo/shop.json
````

## 🤖 Claude Code · 2026-12-22 04:53

**🔧 工具调用 · Bash**

````json
{
  "command": "nproc && free -m | head -2 && cat > .work/ptest.sh <<'EOF'\n#!/bin/bash\n# 用法：ptest.sh 项目目录 [python]。每个测试文件一个进程，同时跑；用例和 discover 一次跑完的完全一样。\nproj=$(realpath \"$1\"); py=${2:-python}\nexport TMPDIR=/home/user/08-rescue/.work/tmp PYTHONDONTWRITEBYTECODE=1\nout=$(mktemp -d)\ncd \"$proj\" || exit 2\nls tests | grep '^test_.*\\.py$' | xargs -P \"$(nproc)\" -I{} sh -c \"$py -m unittest discover -s tests -p {} > $out/{}.log 2>&1; echo \\$? > $out/{}.code\"\nbad=0; total=0\nfor f in \"$out\"/*.log; do\n  n=$(grep -oE '^Ran [0-9]+' \"$f\" | grep -oE '[0-9]+'); total=$((total + n))\n  c=$(cat \"${f%.log}.code\"); [ \"$c\" = 0 ] || { bad=1; echo \"### $(basename \"${f%.log}\") 失败\"; tail -${TAIL:-40} \"$f\"; }\ndone\necho \"$py: 共 $total 条，$([ $bad = 0 ] && echo 全部通过 || echo 有失败)\"\nrm -rf \"$out\"; exit $bad\nEOF\nchmod +x .work/ptest.sh && time .work/ptest.sh .work/received",
  "description": "Check CPU count and create a parallel test runner in the scratch folder"
}
````

**↩ 工具结果 · Bash**

````
4
               total        used        free      shared  buff/cache   available
Mem:           16087        2284        9325          16        4817       13802
python: 共 105 条，全部通过

real	0m8.231s
user	0m5.324s
sys	0m0.617s
````

## 🤖 Claude Code · 2026-12-22 04:53

**🔧 工具调用 · Write**

````json
{
  "file_path": "/home/user/08-rescue/project/shop/config.py",
  "content": "\"\"\"各店共用的常量，和门店参数的默认值。金额单位是分。\"\"\"\n\n# 满减、会员折扣和运费每家店可以不同，跟着各店的数据文件走，见 rules.py。\n# 这里是老店的口径，只给没有设置过参数的数据文件用。哪家店要调整，用 api.set_rules 改那家店的，不要改这里\nDEFAULT_RULES = {\n    \"full_reduction\": ((10000, 1200), (5000, 500)),  # 若干档（门槛，减额）\n    \"member_percent\": 95,  # 会员折扣，百分之几\n    \"delivery_fee\": 500,  # 运费\n    \"free_delivery_from\": 5900,  # 免运费的门槛，看商品实付\n}\n# 团长默认佣金，万分之几\nDEFAULT_RATE_BP = 800\n\nORDER_PREFIX = \"D\"\nSTATUS_OK = \"已下单\"\nSTATUS_CANCEL = \"已取消\"\n"
}
````

**🔧 工具调用 · Write**

````json
{
  "file_path": "/home/user/08-rescue/project/shop/rules.py",
  "content": "\"\"\"门店参数：满减、会员折扣和运费。每家店一份，存在自己的数据文件里，口径见规则第 12 节。\"\"\"\nfrom . import config\n\n\ndef current(state):\n    \"\"\"这家店现在的参数，算价都从这里取。没有设置过的按老店的口径。\"\"\"\n    return state.get(\"rules\") or config.DEFAULT_RULES\n\n\ndef copy(rules):\n    \"\"\"拷贝一份，连每一档也是新的。进出都给拷贝，调用方改自己手里的那份，动不到账本、默认值和别的店。\"\"\"\n    return {**rules, \"full_reduction\": [list(step) for step in rules[\"full_reduction\"]]}\n\n\ndef checked(rules):\n    \"\"\"设置之前先整份检查，有一处写得不对就都不换。返回要保存的参数。\"\"\"\n    keys = tuple(config.DEFAULT_RULES)\n    if not isinstance(rules, dict):\n        raise ValueError(\"门店参数应是带 %s 四项的对象：%r\" % (\"、\".join(keys), rules))\n    for key in keys:\n        if key not in rules:\n            raise ValueError(\"门店参数缺少 %s\" % key)\n    for key in rules:\n        if key not in keys:  # 不能悄悄忽略，否则设置的人会以为它生效了\n            raise ValueError(\"门店参数里没有 %r 这一项\" % (key,))\n\n    steps = rules[\"full_reduction\"]\n    if not isinstance(steps, (list, tuple)):\n        raise ValueError(\"full_reduction 应是若干档 [门槛, 减额] 的列表：%r\" % (steps,))\n    for step in steps:\n        if not isinstance(step, (list, tuple)) or len(step) != 2 or not all(is_fen(x) for x in step):\n            raise ValueError(\"full_reduction 的每一档应是 [门槛, 减额]，都是非负整数（分）：%r\" % (step,))\n    for key in (\"delivery_fee\", \"free_delivery_from\"):\n        if not is_fen(rules[key]):\n            raise ValueError(\"%s 应是非负整数（分）：%r\" % (key, rules[key]))\n    percent = rules[\"member_percent\"]\n    if type(percent) is not int or not 0 <= percent <= 100:\n        raise ValueError(\"member_percent 应是 0 到 100 的整数：%r\" % (percent,))\n    return copy(rules)\n\n\ndef is_fen(value):\n    \"\"\"是不是一个金额：非负的整数分。小数、字符串、True 都不是。\"\"\"\n    return type(value) is int and value >= 0\n"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && python - <<'EOF'\nimport re\nfrom pathlib import Path\n\ndef sub(path, pairs):\n    p = Path(path)\n    text = p.read_text(encoding=\"utf-8\")\n    for old, new in pairs:\n        assert text.count(old) == 1, (path, old, text.count(old))\n        text = text.replace(old, new)\n    p.write_text(text, encoding=\"utf-8\")\n\nsub(\"shop/promo.py\", [\n    ('\"\"\"算价。规则第 3.3 节的八步和 3.5 的分摊都在这里，全部按整数分算。\"\"\"\\nfrom . import catalog, config, coupons\\n',\n     '\"\"\"算价。规则第 3.3 节的八步和 3.5 的分摊都在这里，全部按整数分算。\"\"\"\\nfrom . import catalog, coupons, rules as rules_mod\\n'),\n    ('''def full_reduction(amount):\n    for need, cut in config.FULL_STEPS:\n        if amount >= need:\n            return cut\n    return 0\n''',\n     '''def full_reduction(steps, amount):\n    \"\"\"steps 是若干档 [门槛, 减额]，书写顺序不限。只取够得着的门槛最高的一档，最多减到 0。\"\"\"\n    reached = [step for step in steps if amount >= step[0]]\n    return min(max(reached)[1], amount) if reached else 0\n'''),\n    ('''    \"\"\"算出一单的全部金额，并把每行实付写回 lines。\"\"\"\n    gross =''',\n     '''    \"\"\"算出一单的全部金额，并把每行实付写回 lines。\"\"\"\n    rules = rules_mod.current(state)\n    gross ='''),\n    ('divide(amount * config.MEMBER_PERCENT, 100)', 'divide(amount * rules[\"member_percent\"], 100)'),\n    ('manjian = full_reduction(amount)', 'manjian = full_reduction(rules[\"full_reduction\"], amount)'),\n    ('amount < config.FREE_DELIVERY_FROM:\\n        fee = config.DELIVERY_FEE',\n     'amount < rules[\"free_delivery_from\"]:\\n        fee = rules[\"delivery_fee\"]'),\n])\n\nsub(\"shop/api.py\", [\n    ('from . import receipt as receipt_mod, refund as refund_mod, report, stats\\n',\n     'from . import receipt as receipt_mod, refund as refund_mod, report, rules as rules_mod, stats\\n'),\n    ('''def get_product(store, sku):\n''',\n     '''def set_rules(store, rules):\n    with store.lock:\n        store.commit(rules=rules_mod.checked(rules))\n\n\ndef get_rules(store):\n    return rules_mod.copy(rules_mod.current(store.state))\n\n\ndef get_product(store, sku):\n'''),\n])\n\nsub(\"cli.py\", [\n    ('for name in (\"import-products\", \"set-coupons\", \"set-leaders\", \"preview\", \"order\", \"batch\"):',\n     'for name in (\"import-products\", \"set-coupons\", \"set-leaders\", \"set-rules\", \"preview\", \"order\", \"batch\"):'),\n    ('''    elif args.command == \"preview\":\n''',\n     '''    elif args.command == \"set-rules\":\n        result = api.set_rules(store, load(args.file)) or {\"ok\": True}\n    elif args.command == \"preview\":\n'''),\n])\nEOF\nfor f in shop/promo.py shop/api.py cli.py; do diff -u ../.work/received/$f $f; done; grep -rnE 'FULL_STEPS|MEMBER_PERCENT|DELIVERY_FEE|FREE_DELIVERY_FROM' . || echo \"no leftover references to the old constants\"",
  "description": "Wire the store parameters into pricing, the public API and the CLI, then show the diff"
}
````

**↩ 工具结果 · Write**

````
The file /home/user/08-rescue/project/shop/config.py has been updated successfully. (file state is current in your context — no need to Read it back)
````

**↩ 工具结果 · Write**

````
File created successfully at: /home/user/08-rescue/project/shop/rules.py (file state is current in your context — no need to Read it back)
````

**↩ 工具结果 · Bash**

````
--- ../.work/received/shop/promo.py	2026-12-22 04:14:52.005663910 +0000
+++ shop/promo.py	2026-12-22 04:53:57.376632091 +0000
@@ -1,5 +1,5 @@
 """算价。规则第 3.3 节的八步和 3.5 的分摊都在这里，全部按整数分算。"""
-from . import catalog, config, coupons
+from . import catalog, coupons, rules as rules_mod
 from .money import divide
 
 
@@ -19,33 +19,33 @@
     return saved
 
 
-def full_reduction(amount):
-    for need, cut in config.FULL_STEPS:
-        if amount >= need:
-            return cut
-    return 0
+def full_reduction(steps, amount):
+    """steps 是若干档 [门槛, 减额]，书写顺序不限。只取够得着的门槛最高的一档，最多减到 0。"""
+    reached = [step for step in steps if amount >= step[0]]
+    return min(max(reached)[1], amount) if reached else 0
 
 
 def settle(state, cart, lines):
     """算出一单的全部金额，并把每行实付写回 lines。"""
+    rules = rules_mod.current(state)
     gross = [line["price"] * line["qty"] for line in lines]
     after = [g - saved for g, saved in zip(gross, half2_saving(state, lines))]
     amount = base = sum(after)
 
     member = 0
     if cart.get("member"):
-        member = amount - divide(amount * config.MEMBER_PERCENT, 100)
+        member = amount - divide(amount * rules["member_percent"], 100)
     amount -= member
 
-    manjian = full_reduction(amount)
+    manjian = full_reduction(rules["full_reduction"], amount)
     amount -= manjian
 
     quan = coupons.apply(state, cart.get("coupon"), amount, cart.get("now"))
     amount -= quan
 
     fee = 0
-    if cart["delivery"] == "配送" and amount < config.FREE_DELIVERY_FROM:
-        fee = config.DELIVERY_FEE
+    if cart["delivery"] == "配送" and amount < rules["free_delivery_from"]:
+        fee = rules["delivery_fee"]
 
     # 订单级优惠按行金额占比分摊，最后一行拿剩下的
     discount = left = member + manjian + quan
--- ../.work/received/shop/api.py	2026-12-22 04:15:50.112629375 +0000
+++ shop/api.py	2026-12-22 04:53:57.376991365 +0000
@@ -1,6 +1,6 @@
 """对外接口，说明见 README.md。小程序后端和命令行都从这里调用。"""
 from . import batch, cart, catalog, coupons as coupons_mod, export, leaders as leaders_mod, orders
-from . import receipt as receipt_mod, refund as refund_mod, report, stats
+from . import receipt as receipt_mod, refund as refund_mod, report, rules as rules_mod, stats
 from .store import Store
 
 
@@ -27,6 +27,15 @@
         store.commit(leaders=leaders_mod.checked(leaders))
 
 
+def set_rules(store, rules):
+    with store.lock:
+        store.commit(rules=rules_mod.checked(rules))
+
+
+def get_rules(store):
+    return rules_mod.copy(rules_mod.current(store.state))
+
+
 def get_product(store, sku):
     return dict(catalog.get_product(store, sku))
 
--- ../.work/received/cli.py	2026-12-22 04:38:35.412664080 +0000
+++ cli.py	2026-12-22 04:53:57.380616891 +0000
@@ -33,7 +33,7 @@
     parser = argparse.ArgumentParser(description=__doc__)
     parser.add_argument("--data", required=True, help="数据文件")
     sub = parser.add_subparsers(dest="command", required=True)
-    for name in ("import-products", "set-coupons", "set-leaders", "preview", "order", "batch"):
+    for name in ("import-products", "set-coupons", "set-leaders", "set-rules", "preview", "order", "batch"):
         sub.add_parser(name).add_argument("file")
     p = sub.add_parser("cancel")
     p.add_argument("order_id")
@@ -62,6 +62,8 @@
         result = api.set_coupons(store, load(args.file)) or {"ok": True}
     elif args.command == "set-leaders":
         result = api.set_leaders(store, load(args.file)) or {"ok": True}
+    elif args.command == "set-rules":
+        result = api.set_rules(store, load(args.file)) or {"ok": True}
     elif args.command == "preview":
         result = api.preview(store, load(args.file))
     elif args.command == "order":
no leftover references to the old constants
````

## 🤖 Claude Code · 2026-12-22 04:54

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue && cat > .work/negative.py <<'EOF'\n\"\"\"量一量：行实付为负的情况，在老店、河西店和极端参数下各有多常见。纯内存计算，不写文件。\"\"\"\nimport random, sys, json\nsys.path.insert(0, \"/home/user/08-rescue/project\")\nfrom shop import cart as cart_mod, catalog\nHEXI = {\"full_reduction\": [[15000, 2000], [8000, 1000], [4000, 300]], \"member_percent\": 92, \"delivery_fee\": 600, \"free_delivery_from\": 7900}\nWILD = {\"full_reduction\": [[0, 500]], \"member_percent\": 10, \"delivery_fee\": 600, \"free_delivery_from\": 0}\ndemo = catalog.read_table(\"/home/user/08-rescue/project/data/products.csv\")\ncoupons = json.load(open(\"/home/user/08-rescue/project/data/coupons.json\"))\n\ndef run(products, rules, n, seed, coupon_codes):\n    state = {\"products\": products, \"coupons\": coupons, \"leaders\": [], \"orders\": []}\n    if rules: state[\"rules\"] = rules\n    rng = random.Random(seed); neg = priced = neg_goods = 0; worst = 0; example = None\n    skus = sorted(products)\n    for _ in range(n):\n        c = {\"lines\": [{\"sku\": rng.choice(skus), \"qty\": rng.choice((1, 1, 2, 3))} for _ in range(rng.randint(1, 6))],\n             \"member\": rng.random() < .5, \"coupon\": rng.choice(coupon_codes), \"delivery\": rng.choice((\"自提\", \"配送\")),\n             \"now\": \"2026-12-20T03:00:00Z\"}\n        try: lines, a = cart_mod.price(state, c)\n        except ValueError: continue\n        priced += 1\n        neg_goods += a[\"goods_paid\"] < 0\n        assert sum(l[\"paid\"] for l in lines) == a[\"goods_paid\"]\n        assert a[\"goods\"] - a[\"half2\"] - a[\"member\"] - a[\"full_reduction\"] - a[\"coupon\"] == a[\"goods_paid\"]\n        low = min(l[\"paid\"] for l in lines)\n        if low < 0:\n            neg += 1\n            if low < worst: worst, example = low, (c, [(l[\"sku\"], l[\"qty\"], l[\"price\"], l[\"paid\"]) for l in lines])\n    return \"算价 %6d 单，商品实付为负 %d 单，有行实付为负 %d 单，最低 %d 分\" % (priced, neg_goods, neg, worst), example\n\ndef cheap(seed, low, zero):\n    rng = random.Random(seed); out = {}\n    for i in range(12):\n        p = 0 if zero and i < 2 else rng.choice((rng.randint(low, 60), rng.randint(100, 3000)))\n        out[str(3000 + i)] = {\"sku\": str(3000 + i), \"name\": \"x\", \"price\": p, \"stock\": 9, \"half2\": rng.random() < .4}\n    return out\n\ncodes = (None, \"XINREN5\", \"MAN80J10\")\nfor title, products in ((\"演示商品表\", demo), (\"最便宜 0.05 元的商品\", cheap(1, 5, False)), (\"含 0 元赠品\", cheap(1, 5, True))):\n    for name, rules in ((\"老店\", None), (\"河西\", HEXI), (\"极端\", WILD)):\n        text, ex = run(products, rules, 40000, 7, codes)\n        print(title, name, text)\n        if ex and name != \"极端\": print(\"    例：\", ex)\nEOF\ntime python -I .work/negative.py",
  "description": "Measure how often line-level paid amounts go negative under each store's parameters"
}
````

**↩ 工具结果 · Bash**

````
演示商品表 老店 算价  35094 单，商品实付为负 0 单，有行实付为负 0 单，最低 0 分
演示商品表 河西 算价  34739 单，商品实付为负 0 单，有行实付为负 0 单，最低 0 分
演示商品表 极端 算价  24596 单，商品实付为负 0 单，有行实付为负 0 单，最低 0 分
最便宜 0.05 元的商品 老店 算价  18433 单，商品实付为负 0 单，有行实付为负 0 单，最低 0 分
最便宜 0.05 元的商品 河西 算价  18224 单，商品实付为负 0 单，有行实付为负 0 单，最低 0 分
最便宜 0.05 元的商品 极端 算价  15590 单，商品实付为负 0 单，有行实付为负 6 单，最低 -1 分
含 0 元赠品 老店 算价  17609 单，商品实付为负 0 单，有行实付为负 104 单，最低 -2 分
    例： ({'lines': [{'sku': '3005', 'qty': 2}, {'sku': '3004', 'qty': 1}, {'sku': '3007', 'qty': 3}, {'sku': '3006', 'qty': 1}, {'sku': '3003', 'qty': 2}, {'sku': '3000', 'qty': 3}], 'member': True, 'coupon': None, 'delivery': '配送', 'now': '2026-12-20T03:00:00Z'}, [('3005', 2, 1696, 3000), ('3004', 1, 55, 49), ('3007', 3, 56, 149), ('3006', 1, 108, 96), ('3003', 2, 1941, 3433), ('3000', 3, 0, -2)])
含 0 元赠品 河西 算价  17502 单，商品实付为负 0 单，有行实付为负 170 单，最低 -1 分
    例： ({'lines': [{'sku': '3003', 'qty': 3}, {'sku': '3005', 'qty': 2}, {'sku': '3006', 'qty': 1}, {'sku': '3000', 'qty': 3}, {'sku': '3003', 'qty': 2}], 'member': False, 'coupon': 'XINREN5', 'delivery': '自提', 'now': '2026-12-20T03:00:00Z'}, [('3003', 5, 1941, 8603), ('3005', 2, 1696, 3007), ('3006', 1, 108, 96), ('3000', 3, 0, -1)])
含 0 元赠品 极端 算价  15307 单，商品实付为负 0 单，有行实付为负 82 单，最低 -1 分

real	0m19.889s
user	0m13.637s
sys	0m0.045s
````

## 🤖 Claude Code · 2026-12-22 04:54

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > .work/ledger_clobber.py <<'EOF'\nimport json, sys, tempfile\nfrom pathlib import Path\nsys.path.insert(0, sys.argv[1])\nfrom shop import api\nd = Path(tempfile.mkdtemp())\ndef shop(name):\n    s = api.open_store(d / name)\n    api.import_products(s, sys.argv[1] + \"/data/products.csv\")\n    api.set_leaders(s, json.loads(Path(sys.argv[1] + \"/data/leaders.json\").read_text(encoding=\"utf-8\")))\n    return s\nold, hexi = shop(\"old.json\"), shop(\"hexi.json\")\nc = {\"lines\": [{\"sku\": \"1001\", \"qty\": 1}], \"member\": False, \"coupon\": None, \"delivery\": \"自提\", \"leader\": \"L01\", \"now\": \"2026-12-20T03:00:00Z\"}\napi.place_order(old, c); api.place_order(hexi, c)\ntry:\n    print(\"老店的对账单写到河西店的数据文件上 ->\", api.export_ledger(old, \"2026-12\", hexi.path), \"行\")\nexcept ValueError as e:\n    print(\"拒绝：\", e)\ntry:\n    print(\"重新打开河西店，订单数：\", len(api.list_orders(api.open_store(hexi.path))))\nexcept ValueError as e:\n    print(\"河西店的数据文件已经打不开了：\", e)\nEOF\necho \"== 接手时的版本\"; TMPDIR=$PWD/.work/tmp python -I .work/ledger_clobber.py $PWD/.work/received",
  "description": "Reproduce one store's ledger overwriting the other store's data file on the received version"
}
````

**↩ 工具结果 · Bash**

````
== 接手时的版本
老店的对账单写到河西店的数据文件上 -> 1 行
河西店的数据文件已经打不开了： Expecting value: line 1 column 1 (char 0)
````

## 🤖 Claude Code · 2026-12-22 04:54

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && python - <<'EOF'\nfrom pathlib import Path\np = Path(\"shop/export.py\")\ntext = p.read_text(encoding=\"utf-8\")\ndef once(old, new):\n    global text\n    assert text.count(old) == 1, old\n    text = text.replace(old, new)\nonce('''def export_ledger(store, month, csv_path):\n''', '''def is_data_file(path):\n    \"\"\"已经在那里的文件是不是某家店的数据文件。数据文件是 JSON 对象，以 { 开头，对账单不会。\"\"\"\n    try:\n        if os.path.isfile(path):  # /dev/stdout 这类不是普通文件，去读会卡住\n            with open(path, \"rb\") as f:\n                return f.read(1) == b\"{\"\n    except OSError:\n        pass\n    return False\n\n\ndef export_ledger(store, month, csv_path):\n''')\nonce('''    if os.path.realpath(csv_path) == os.path.realpath(store.path):\n''', '''    # 自己的不行，别家店的也不行：财务会在同一个程序里打开两家店，路径容易写串\n    if os.path.realpath(csv_path) == os.path.realpath(store.path) or is_data_file(csv_path):\n''')\np.write_text(text, encoding=\"utf-8\")\nEOF\ndiff -u ../.work/received/shop/export.py shop/export.py; cd .. && export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1; echo \"== 改后\"; python -I .work/ledger_clobber.py $PWD/project; echo \"== /dev/stdout 仍可用（管道、终端都不能卡住）\"; cat > .work/tmp/seed.py <<'EOF'\nimport json, sys\nsys.path.insert(0, \"/home/user/08-rescue/project\")\nfrom shop import api\ns = api.open_store(sys.argv[1]); api.import_products(s, \"/home/user/08-rescue/project/data/products.csv\")\napi.set_leaders(s, [{\"id\": \"L01\", \"name\": \"x\", \"rate_bp\": 800}])\napi.place_order(s, {\"lines\": [{\"sku\": \"1001\", \"qty\": 1}], \"member\": False, \"coupon\": None, \"delivery\": \"自提\", \"leader\": \"L01\", \"now\": \"2026-12-20T03:00:00Z\"})\nEOF\npython -I .work/tmp/seed.py .work/tmp/stdout.json && (cd project && timeout 10 python cli.py --data ../.work/tmp/stdout.json ledger 2026-12 /dev/stdout | cat; echo \"exit ${PIPESTATUS[0]}\")",
  "description": "Extend the ledger guard to refuse any store's data file and re-check, including writing to stdout"
}
````

**↩ 工具结果 · Bash**

````
--- ../.work/received/shop/export.py	2026-12-22 04:14:52.057622415 +0000
+++ shop/export.py	2026-12-22 04:54:50.744800321 +0000
@@ -10,11 +10,23 @@
 HEAD = ["date", "order_id", "leader", "goods_paid", "delivery_fee", "total", "refund", "commission"]
 
 
+def is_data_file(path):
+    """已经在那里的文件是不是某家店的数据文件。数据文件是 JSON 对象，以 { 开头，对账单不会。"""
+    try:
+        if os.path.isfile(path):  # /dev/stdout 这类不是普通文件，去读会卡住
+            with open(path, "rb") as f:
+                return f.read(1) == b"{"
+    except OSError:
+        pass
+    return False
+
+
 def export_ledger(store, month, csv_path):
     """month 形如 2026-12。每个订单一行，返回行数。"""
     state = store.state
     month = parse_month(month)
-    if os.path.realpath(csv_path) == os.path.realpath(store.path):
+    # 自己的不行，别家店的也不行：财务会在同一个程序里打开两家店，路径容易写串
+    if os.path.realpath(csv_path) == os.path.realpath(store.path) or is_data_file(csv_path):
         raise ValueError("对账单不能写到数据文件上：%s" % csv_path)
     rows = []
     for o in sorted(active(state), key=lambda o: o["placed_at"]):
== 改后
拒绝： 对账单不能写到数据文件上：/home/user/08-rescue/.work/tmp/tmpalfqftws/hexi.json
重新打开河西店，订单数： 1
== /dev/stdout 仍可用（管道、终端都不能卡住）
date,order_id,leader,goods_paid,delivery_fee,total,refund,commission
2026-12-20,D000001,L01,12.80,0.00,12.80,0.00,1.02
{
 "rows": 1
}
exit 0
````

## 🤖 Claude Code · 2026-12-22 04:56

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && python - <<'EOF'\nfrom pathlib import Path\np = Path(\"docs/业务规则.md\")\ntext = p.read_text(encoding=\"utf-8\")\ndef once(old, new):\n    global text\n    assert text.count(old) == 1, old\n    text = text.replace(old, new)\n\nonce('''确实要改口径的，由财务负责人确认后先改本文件，再改代码。\n''', '''确实要改口径的，由财务负责人确认后先改本文件，再改代码。\n\n2026 年 12 月河西店开张，补充了第 12 节，3.3 的第 3、4、7 步改为用各店自己的参数。标着〔待确认〕的几句是补充时需求里没有写、按现有规则的写法定下来的，还没有经过财务确认。\n''')\nonce('''3. **会员 95 折。** 会员订单的折后金额 = 上一步金额 × 95% 取整，会员优惠 = 上一步金额 − 折后金额。\n4. **满减。** 上一步金额满 100.00 元减 12.00 元，否则满 50.00 元减 5.00 元，只取一档。满减看的是商品的金额，运费不算在内。\n''', '''3. **会员折扣。** 会员订单的折后金额 = 上一步金额 × 本店的会员折扣（12.1）取整，会员优惠 = 上一步金额 − 折后金额。\n4. **满减。** 在本店的满减档位（12.1）里，取上一步金额满足的门槛最高的一档，只取这一档，一档都不满足就不减。减额不超过上一步金额，也就是最多减到 0〔待确认〕。满减看的是商品的金额，运费不算在内。\n''')\nonce('''7. **运费。** 配送且商品实付低于 59.00 元时收 5.00 元，否则不收。自提不收运费。\n''', '''7. **运费。** 配送且商品实付低于本店的免运费门槛时，收本店的运费（都见 12.1），否则不收。自提不收运费。\n''')\nassert text.endswith(\"小票只用于展示，不在对账范围内。\\n\"), repr(text[-40:])\ntext += '''\n## 12　门店参数\n\n12.1　满减、会员折扣和运费每家店可以不同，跟着各店自己的数据文件走。没有设置过参数的数据文件，按老店的参数算。其余规则各店相同。\n\n| | 老店 | 河西店 |\n|---|---|---|\n| 满减 | 满 100.00 减 12.00，满 50.00 减 5.00 | 满 150.00 减 20.00，满 80.00 减 10.00，满 40.00 减 3.00 |\n| 会员折扣 | 95 折 | 92 折 |\n| 运费 | 5.00，商品实付满 59.00 免 | 6.00，商品实付满 79.00 免 |\n\n表里是 2026 年 12 月的数字。以后某家店单独调整，以它数据文件里的参数为准。\n\n12.2　满减可以有任意几档，也可以一档都没有，书写顺序不影响结果。两档门槛相同时，取减额大的那档〔待确认〕。会员折扣是 0 到 100 的整数，95 就是 95 折，100 就是不打折。金额不能为负。\n\n12.3　满减、会员折扣、运费、免运费门槛要一起给。有一项没给、多出别的项或者写得不对，就整份拒绝，原来的参数不变。\n\n12.4　参数只影响设置之后的预览和下单。已有订单的金额、之后对它的退款、它所在的日报、对账单和排行都不变。「之后」按系统收到的先后算，不看购物车里写的下单时刻〔待确认〕。\n\n12.5　各店的数据互不影响。单号、团长、优惠券和请求号都只在自己店里有效，两家店会有相同的单号。\n\n12.6　同一份购物车在两家店的算法，各一例：大米 45.00 和纯牛奶 48.00 各一件，会员，配送，不用券。\n\n| | 商品金额 | 会员折扣 | 满减 | 商品实付 | 运费 | 应付 |\n|---|---|---|---|---|---|---|\n| 老店 | 93.00 | −4.65，剩 88.35 | 满 50 减 5.00 | 83.35 | 0.00 | 83.35 |\n| 河西店 | 93.00 | −7.44，剩 85.56 | 满 80 减 10.00 | 75.56 | 6.00 | 81.56 |\n'''\np.write_text(text, encoding=\"utf-8\")\n\np = Path(\"README.md\")\ntext = p.read_text(encoding=\"utf-8\")\nonce('''全部数据放在一个 JSON 文件里。Python 3.11+，只用标准库。\n''', '''一家店的全部数据放在一个 JSON 文件里。几家店共用这套代码，各用各的数据文件，满减、会员折扣和运费也各设各的。Python 3.11+，只用标准库。\n''')\nonce('''data/         演示用的商品表、优惠券和团长\n''', '''data/         演示用的商品表、优惠券和团长，以及河西店的门店参数 rules_hexi.json\n''')\nonce('''| `get_product(store, sku)` | 返回''', '''| `set_rules(store, rules)` | 整体替换这家店的门店参数，格式见下面。只影响之后的预览和下单，已有的订单不变 |\n| `get_rules(store)` | 返回这家店现在的门店参数，格式相同。没有设置过时返回老店的参数 |\n| `get_product(store, sku)` | 返回''')\nonce('''### 购物车\n\n''', '''### 门店参数\n\n```json\n{\"full_reduction\": [[15000, 2000], [8000, 1000], [4000, 300]],\n \"member_percent\": 92, \"delivery_fee\": 600, \"free_delivery_from\": 7900}\n```\n\n| 字段 | 含义 |\n|---|---|\n| `full_reduction` | 满减，若干档 `[门槛, 减额]`。可以一档都没有，书写顺序不限，只取满足的最高一档 |\n| `member_percent` | 会员折扣，0 到 100 的整数，92 就是 92 折 |\n| `delivery_fee` | 运费 |\n| `free_delivery_from` | 商品实付满多少免运费 |\n\n四项都要给，有一处不对就整份拒绝，原来的参数不变。新店开张时要先设一次，不设就按老店的参数算。\n\n### 购物车\n\n''')\nonce('''python cli.py --data FILE set-leaders 团长.json\n''', '''python cli.py --data FILE set-leaders 团长.json\npython cli.py --data FILE set-rules 门店参数.json\n''')\np.write_text(text, encoding=\"utf-8\")\n\nPath(\"data/rules_hexi.json\").write_text('''{\n \"full_reduction\": [[15000, 2000], [8000, 1000], [4000, 300]],\n \"member_percent\": 92,\n \"delivery_fee\": 600,\n \"free_delivery_from\": 7900\n}\n''', encoding=\"utf-8\")\nEOF\ndiff -u ../.work/received/docs/业务规则.md docs/业务规则.md; diff -u ../.work/received/README.md README.md; cat data/rules_hexi.json",
  "description": "Update the business rules and README, add the second store's parameter file, and show the diffs"
}
````

**↩ 工具结果 · Bash**

````
--- "../.work/received/docs/\344\270\232\345\212\241\350\247\204\345\210\231.md"	2026-12-22 03:52:08.839576263 +0000
+++ "docs/\344\270\232\345\212\241\350\247\204\345\210\231.md"	2026-12-22 04:56:23.512668779 +0000
@@ -2,6 +2,8 @@
 
 2026 年 11 月版，财务和运营共同确认。代码、工单、口头要求与本文件不一致时，以本文件为准。确实要改口径的，由财务负责人确认后先改本文件，再改代码。
 
+2026 年 12 月河西店开张，补充了第 12 节，3.3 的第 3、4、7 步改为用各店自己的参数。标着〔待确认〕的几句是补充时需求里没有写、按现有规则的写法定下来的，还没有经过财务确认。
+
 ## 1　通用约定
 
 1.1　金额在系统内一律是整数，单位是分。只有商品表里的价格和对账单里的金额用元。
@@ -42,11 +44,11 @@
 
 1. **商品金额。** 各行 单价 × 数量 之和。
 2. **第二件半价。** 把参加活动的商品按件展开，不分商品放在一起，按单价从高到低排，单价相同的按所在行的先后。排在第 2、4、6…位的那些件半价。一件的半价 = 单价 ÷ 2 取整，这一件的优惠 = 单价 − 半价，记在它所在的行上。一个商品是否参加活动，只看商品表里的 half2。
-3. **会员 95 折。** 会员订单的折后金额 = 上一步金额 × 95% 取整，会员优惠 = 上一步金额 − 折后金额。
-4. **满减。** 上一步金额满 100.00 元减 12.00 元，否则满 50.00 元减 5.00 元，只取一档。满减看的是商品的金额，运费不算在内。
+3. **会员折扣。** 会员订单的折后金额 = 上一步金额 × 本店的会员折扣（12.1）取整，会员优惠 = 上一步金额 − 折后金额。
+4. **满减。** 在本店的满减档位（12.1）里，取上一步金额满足的门槛最高的一档，只取这一档，一档都不满足就不减。减额不超过上一步金额，也就是最多减到 0〔待确认〕。满减看的是商品的金额，运费不算在内。
 5. **优惠券。** 券不存在、已过期、或上一步金额低于券的门槛时，整个请求被拒绝，预览和下单都一样，不能悄悄忽略这张券。抵扣额是券的面额，但不超过上一步金额，也就是最多减到 0。
 6. **商品实付。** 上一步金额 − 券的抵扣额。
-7. **运费。** 配送且商品实付低于 59.00 元时收 5.00 元，否则不收。自提不收运费。
+7. **运费。** 配送且商品实付低于本店的免运费门槛时，收本店的运费（都见 12.1），否则不收。自提不收运费。
 8. **应付。** 商品实付 + 运费。
 
 3.4　券的有效期含到期日当天，按下单时刻的北京时间日期判断。到期日由运营手工填写，可能写成 `2026-12-09`，也可能写成 `2026-12-9`，都按日期理解。门槛为 0 的券是允许的。
@@ -130,3 +132,30 @@
 ## 11　小票
 
 小票只用于展示，不在对账范围内。
+
+## 12　门店参数
+
+12.1　满减、会员折扣和运费每家店可以不同，跟着各店自己的数据文件走。没有设置过参数的数据文件，按老店的参数算。其余规则各店相同。
+
+| | 老店 | 河西店 |
+|---|---|---|
+| 满减 | 满 100.00 减 12.00，满 50.00 减 5.00 | 满 150.00 减 20.00，满 80.00 减 10.00，满 40.00 减 3.00 |
+| 会员折扣 | 95 折 | 92 折 |
+| 运费 | 5.00，商品实付满 59.00 免 | 6.00，商品实付满 79.00 免 |
+
+表里是 2026 年 12 月的数字。以后某家店单独调整，以它数据文件里的参数为准。
+
+12.2　满减可以有任意几档，也可以一档都没有，书写顺序不影响结果。两档门槛相同时，取减额大的那档〔待确认〕。会员折扣是 0 到 100 的整数，95 就是 95 折，100 就是不打折。金额不能为负。
+
+12.3　满减、会员折扣、运费、免运费门槛要一起给。有一项没给、多出别的项或者写得不对，就整份拒绝，原来的参数不变。
+
+12.4　参数只影响设置之后的预览和下单。已有订单的金额、之后对它的退款、它所在的日报、对账单和排行都不变。「之后」按系统收到的先后算，不看购物车里写的下单时刻〔待确认〕。
+
+12.5　各店的数据互不影响。单号、团长、优惠券和请求号都只在自己店里有效，两家店会有相同的单号。
+
+12.6　同一份购物车在两家店的算法，各一例：大米 45.00 和纯牛奶 48.00 各一件，会员，配送，不用券。
+
+| | 商品金额 | 会员折扣 | 满减 | 商品实付 | 运费 | 应付 |
+|---|---|---|---|---|---|---|
+| 老店 | 93.00 | −4.65，剩 88.35 | 满 50 减 5.00 | 83.35 | 0.00 | 83.35 |
+| 河西店 | 93.00 | −7.44，剩 85.56 | 满 80 减 10.00 | 75.56 | 6.00 | 81.56 |
--- ../.work/received/README.md	2026-12-22 03:52:08.839461618 +0000
+++ README.md	2026-12-22 04:56:23.513140223 +0000
@@ -1,6 +1,6 @@
 # 邻里拼后台
 
-社区团购小店的后台：导入商品、购物车预览、下单、取消、退款、日报、月度对账单、团长排行。全部数据放在一个 JSON 文件里。Python 3.11+，只用标准库。
+社区团购小店的后台：导入商品、购物车预览、下单、取消、退款、日报、月度对账单、团长排行。一家店的全部数据放在一个 JSON 文件里。几家店共用这套代码，各用各的数据文件，满减、会员折扣和运费也各设各的。Python 3.11+，只用标准库。
 
 ```sh
 python demo.py                          # 从空数据跑一遍演示
@@ -15,7 +15,7 @@
 shop/api.py   对外接口，小程序后端和命令行都只调用这里
 shop/         其余是内部模块
 cli.py        命令行
-data/         演示用的商品表、优惠券和团长
+data/         演示用的商品表、优惠券和团长，以及河西店的门店参数 rules_hexi.json
 tests/        测试
 demo.py       演示
 ```
@@ -32,6 +32,8 @@
 | `import_products(store, csv_path)` | 导入商品表，返回导入的商品数 |
 | `set_coupons(store, coupons)` | 整体替换优惠券。每张券是 `{"code", "amount", "min_spend", "expires"}`，amount 和 min_spend 是分，expires 是到期日 |
 | `set_leaders(store, leaders)` | 整体替换团长。每个团长是 `{"id", "name", "rate_bp"}`，rate_bp 是万分之几 |
+| `set_rules(store, rules)` | 整体替换这家店的门店参数，格式见下面。只影响之后的预览和下单，已有的订单不变 |
+| `get_rules(store)` | 返回这家店现在的门店参数，格式相同。没有设置过时返回老店的参数 |
 | `get_product(store, sku)` | 返回 `{"sku", "name", "price", "stock", "half2"}` |
 | `get_stock(store, sku)` | 返回库存件数 |
 | `list_products(store)` | 返回全部商品的列表 |
@@ -47,6 +49,22 @@
 | `leader_ranking(store, start, end)` | 返回团长排行，start 和 end 是起止日期，含两端 |
 | `receipt(store, order_id)` | 返回小票文本，只用于展示 |
 
+### 门店参数
+
+```json
+{"full_reduction": [[15000, 2000], [8000, 1000], [4000, 300]],
+ "member_percent": 92, "delivery_fee": 600, "free_delivery_from": 7900}
+```
+
+| 字段 | 含义 |
+|---|---|
+| `full_reduction` | 满减，若干档 `[门槛, 减额]`。可以一档都没有，书写顺序不限，只取满足的最高一档 |
+| `member_percent` | 会员折扣，0 到 100 的整数，92 就是 92 折 |
+| `delivery_fee` | 运费 |
+| `free_delivery_from` | 商品实付满多少免运费 |
+
+四项都要给，有一处不对就整份拒绝，原来的参数不变。新店开张时要先设一次，不设就按老店的参数算。
+
 ### 购物车
 
 ```json
@@ -110,6 +128,7 @@
 python cli.py --data FILE import-products 商品表.csv
 python cli.py --data FILE set-coupons 优惠券.json
 python cli.py --data FILE set-leaders 团长.json
+python cli.py --data FILE set-rules 门店参数.json
 python cli.py --data FILE preview 购物车.json
 python cli.py --data FILE order 购物车.json
 python cli.py --data FILE batch 购物车列表.jsonl          # 每行一份购物车
{
 "full_reduction": [[15000, 2000], [8000, 1000], [4000, 300]],
 "member_percent": 92,
 "delivery_fee": 600,
 "free_delivery_from": 7900
}
````

## 🤖 Claude Code · 2026-12-22 04:56

文档里“多出别的项也拒绝”同样是我定的，也该标出来；12.6 的措辞顺一下。然后写回归测试。

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'EOF'\nfrom pathlib import Path\np = Path(\"docs/业务规则.md\")\ntext = p.read_text(encoding=\"utf-8\")\ndef once(old, new):\n    global text\n    assert text.count(old) == 1, old\n    text = text.replace(old, new)\nonce(\"有一项没给、多出别的项或者写得不对，就整份拒绝，原来的参数不变。\", \"有一项没给或者写得不对，就整份拒绝，原来的参数不变。多出不认识的项也整份拒绝〔待确认〕。\")\nonce(\"12.6　同一份购物车在两家店的算法，各一例：大米 45.00 和纯牛奶 48.00 各一件，会员，配送，不用券。\", \"12.6　举例：大米 45.00 和纯牛奶 48.00 各一件，会员，配送，不用券，同一份购物车在两家店分别这样算。\")\np.write_text(text, encoding=\"utf-8\")\nEOF\ncat > tests/test_rules.py <<'EOF'\n\"\"\"门店参数，规则第 12 节：两家店共用一套代码，各用各的满减、会员折扣和运费。期望值都是照规则手算的。\"\"\"\nfrom copy import deepcopy\nfrom fractions import Fraction\nfrom itertools import permutations\nimport json\nfrom pathlib import Path\nimport random\nfrom unittest import mock\n\nfrom support import MONEY, ROOT, RuleCase, api, cart\nimport test_cli\nimport test_reconcile\nfrom test_reconcile import COUPONS, rounded\nfrom test_store import half_dump\n\nOLD = {\"full_reduction\": [[10000, 1200], [5000, 500]], \"member_percent\": 95,\n       \"delivery_fee\": 500, \"free_delivery_from\": 5900}\nHEXI = {\"full_reduction\": [[15000, 2000], [8000, 1000], [4000, 300]], \"member_percent\": 92,\n        \"delivery_fee\": 600, \"free_delivery_from\": 7900}\nNOW = \"2026-12-02T06:00:00Z\"\n\n\nclass StoreRulesCase(RuleCase):\n    def open_shop(self, name, rules=None):\n        \"\"\"在同一个目录里再开一家店，用演示的商品、券和团长。不给 rules 就不设置参数。\"\"\"\n        store = api.open_store(Path(self.store.path).with_name(name))\n        api.import_products(store, ROOT / \"data\" / \"products.csv\")\n        api.set_coupons(store, json.loads((ROOT / \"data\" / \"coupons.json\").read_text(encoding=\"utf-8\")))\n        api.set_leaders(store, json.loads((ROOT / \"data\" / \"leaders.json\").read_text(encoding=\"utf-8\")))\n        if rules:\n            api.set_rules(store, rules)\n        return store\n\n    def rules(self, **changes):\n        \"\"\"在河西店参数的基础上改几项，设给当前这家店。\"\"\"\n        api.set_rules(self.store, {**HEXI, **changes})\n\n\nclass SettingTests(StoreRulesCase):\n    def test_store_without_rules_uses_the_old_ones(self):\n        \"\"\"12.1：没有设置过的返回老店的参数。只是读一下，不改动、也不新建数据文件。\"\"\"\n        before = self.snapshot()\n        self.assertEqual(api.get_rules(self.store), OLD)\n        self.assertEqual(self.snapshot(), before)\n        new = Path(self.store.path).with_name(\"new.json\")\n        self.assertEqual(api.get_rules(api.open_store(new)), OLD)\n        self.assertFalse(new.exists())\n\n    def test_get_returns_what_was_set(self):\n        \"\"\"12.2、12.3：设的是什么返回的就是什么，重新打开也一样。0、100 和一档都没有是允许的，再设一次就整体换掉。\"\"\"\n        nothing = {\"full_reduction\": [], \"member_percent\": 0, \"delivery_fee\": 0, \"free_delivery_from\": 0}\n        for rules in (HEXI, nothing, {**OLD, \"member_percent\": 100, \"full_reduction\": [[0, 0], [100, 1], [50, 2], [9, 3]]}, OLD):\n            with self.subTest(rules=rules):\n                api.set_rules(self.store, rules)\n                self.assertEqual(api.get_rules(self.store), rules)\n                self.assertEqual(api.get_rules(api.open_store(self.store.path)), rules)\n\n    def test_bad_rules_are_refused_as_a_whole(self):\n        \"\"\"12.2、12.3：缺项、多项、类型或结构不对、金额为负、折扣不在 0 到 100，都拒绝，原来的参数和数据文件不变。\"\"\"\n        bad = [None, [], [HEXI], \"rules\", 92, {}, {**HEXI, \"half2\": 0}, {**HEXI, 1: 2}]\n        bad += [{k: v for k, v in HEXI.items() if k != missing} for missing in HEXI]\n        bad += [{**HEXI, key: value} for key in (\"delivery_fee\", \"free_delivery_from\")\n                for value in (-1, 6.0, \"600\", None, True, [600])]\n        bad += [{**HEXI, \"member_percent\": value} for value in (-1, 101, 92.0, 92.5, 0.92, \"92\", None, True, [92])]\n        bad += [{**HEXI, \"full_reduction\": value} for value in (\n            None, 300, \"满 40 减 3\", {\"4000\": 300}, [4000, 300], [\"40\"], [None], [[]], [[4000]], [[4000, 300, 0]],\n            [{\"need\": 4000, \"cut\": 300}], [[4000, -1]], [[-1, 300]], [[4000.0, 300]], [[4000, 3.5]], [[\"4000\", 300]],\n            [[4000, None]], [[4000, True]], [[8000, 1000], [4000, \"300\"]])]\n        for now in (OLD, HEXI):  # 先在没有设置过的店上试，再在设置过的店上试\n            if now is HEXI:\n                api.set_rules(self.store, HEXI)\n            for rules in bad:\n                with self.subTest(rules=rules):\n                    self.rejected(api.set_rules, rules)\n                    self.assertEqual(api.get_rules(self.store), now)\n\n    def test_failed_save_keeps_the_old_rules(self):\n        \"\"\"1.5、1.6：保存到一半失败，内存和文件里都还是原来的参数。\"\"\"\n        self.rules()\n        with mock.patch(\"json.dump\", half_dump), self.assertRaises(OSError):\n            api.set_rules(self.store, OLD)\n        self.assertEqual(api.get_rules(self.store), HEXI)\n        self.assertEqual(api.get_rules(api.open_store(self.store.path)), HEXI)\n\n    def test_callers_hold_copies_only(self):\n        \"\"\"12.5：调用方改自己手里的参数，不影响这家店，不影响用同一份参数设置的店，也不影响默认值。\"\"\"\n        mine, twin = deepcopy(HEXI), self.open_shop(\"twin.json\")\n        api.set_rules(self.store, mine)\n        api.set_rules(twin, mine)\n        for rules in (mine, api.get_rules(self.store)):\n            rules[\"full_reduction\"][0][1] = 0\n            rules[\"full_reduction\"].append([1, 1])\n            rules[\"member_percent\"] = 1\n        self.assertEqual([api.get_rules(self.store), api.get_rules(twin)], [HEXI, HEXI])\n        unset = self.open_shop(\"unset.json\")\n        rules = api.get_rules(unset)\n        rules[\"full_reduction\"][0][1] = 0\n        rules[\"full_reduction\"].clear()\n        rules[\"delivery_fee\"] = 0\n        self.assertEqual([api.get_rules(unset), api.get_rules(self.open_shop(\"another.json\"))], [OLD, OLD])\n\n\nclass PricingTests(StoreRulesCase):\n    def setUp(self):\n        super().setUp()\n        self.rules()\n\n    def goods(self, *prices):\n        \"\"\"导入几个商品，编码从 2001 起，单价（元）依次是 prices。\"\"\"\n        self.products(*(\"%d,商品,%s,999,0\" % (2001 + i, price) for i, price in enumerate(prices)))\n\n    def reductions(self, count):\n        return [self.both([(str(2001 + i), 1)])[\"full_reduction\"] for i in range(count)]\n\n    def test_every_step_with_both_sets_of_rules(self):\n        \"\"\"3.3、3.5：酸奶 25.80、吐司 12.60（半价省 6.30）、大米 45.00，会员，配送，5 元券，两套参数各算一遍。\n        河西店：77.10 的 92 折是 70.932，省 6.17；满 40 减 3；券后 62.93，不到 79 收 6 元；14.17 按 25.80 : 6.30 : 45.00 分。\n        老店：77.10 的 95 折是 73.245，省 3.85；满 50 减 5；券后 63.25，过了 59 免运费；13.85 按同样的比例分。\n        \"\"\"\n        for rules, money, paid in ((HEXI, (8340, 630, 617, 300, 500, 6293, 600, 6893), [2106, 514, 3673]),\n                                   (OLD, (8340, 630, 385, 500, 500, 6325, 0, 6325), [2117, 517, 3691])):\n            with self.subTest(rules=rules):\n                api.set_rules(self.store, rules)\n                o = self.both([(\"1003\", 1), (\"1007\", 1), (\"1004\", 1)], member=True, coupon=\"XINREN5\", delivery=\"配送\")\n                self.assertEqual(tuple(o[k] for k in MONEY), money)\n                self.assertEqual([l[\"paid\"] for l in o[\"lines\"]], paid)\n\n    def test_full_reduction_boundaries(self):\n        \"\"\"3.3 第 4 步：河西店满 40、80、150 各减 3、10、20，差一分都不行，只取一档。\"\"\"\n        self.goods(\"39.99\", \"40.00\", \"79.99\", \"80.00\", \"149.99\", \"150.00\")\n        self.assertEqual(self.reductions(6), [0, 300, 300, 1000, 1000, 2000])\n\n    def test_member_discount_comes_first(self):\n        \"\"\"3.3 第 3、4 步：先打 92 折再看满减。43.47 折后 39.99 不减，43.48 折后 40.00 减 3。\"\"\"\n        self.goods(\"43.47\", \"43.48\")\n        got = [self.both([(sku, 1)], member=True) for sku in (\"2001\", \"2002\")]\n        self.assertEqual([(o[\"member\"], o[\"full_reduction\"], o[\"total\"]) for o in got], [(348, 0, 3999), (348, 300, 3700)])\n\n    def test_member_price_half_cent_rounds_up(self):\n        \"\"\"1.2：换了折扣也是恰好半分进一。0.10 的 85 折是 8.5 分，收 0.09。0 折不要钱，100 就是不打折。\"\"\"\n        self.goods(\"0.10\")\n        for percent, paid in ((85, 9), (0, 0), (100, 10)):\n            with
……（中间省略 11422 字符）……
econcile.Book()\n        if rules:\n            api.set_rules(store, rules)\n        self.import_table(book, rng)\n        actions = [self.place_one] * 14 + [self.place_many] * 2 + [self.cancel_one] * 2 + [self.refund_one] * 6\n        for step in range(1, steps + 1):\n            yield\n            self.store = store  # 停着的时候轮到了另一家店\n            if rules and step % 12 == 0:\n                book.rules = self.random_rules(rng)\n                api.set_rules(store, book.rules)\n            (rng.choice(actions) if book.orders else self.place_one)(book, rng)\n        for reopened in (False, True):\n            yield\n            self.store = api.open_store(store.path) if reopened else store\n            self.check_books(book, rng)\n            self.assertEqual(api.get_rules(self.store), rules and book.rules or OLD)\n        return Path(store.path).read_bytes()\n\n    def take_turns(self, *shops):\n        \"\"\"几家店轮流各做一步，直到都做完。返回各家最后的数据文件。\"\"\"\n        files = {}\n        while len(files) < len(shops):\n            for shop in shops:\n                if shop not in files:\n                    try:\n                        next(shop)\n                    except StopIteration as end:\n                        files[shop] = end.value\n        return [files[shop] for shop in shops]\n\n    def test_random_business_in_turns(self):\n        \"\"\"12.4、12.5：每家店的每一单和全部报表都和自己的参照账本一分不差；数据文件和单独做的时候一个字节都不差。\"\"\"\n        for seed in (11, 12):\n            with self.subTest(seed=seed):\n                together = self.take_turns(self.business(seed), self.business(seed + 100, HEXI))\n                alone = [self.take_turns(shop)[0] for shop in (self.business(seed), self.business(seed + 100, HEXI))]\n                self.assertEqual(together, alone)\n\n    def test_both_reference_books_agree(self):\n        \"\"\"两本参照账本是分开写的，用老店的参数时要得出同样的结果，否则上面那条说明不了问题。\"\"\"\n        rng, old, new = random.Random(5), test_reconcile.Book(), RuleBook(OLD)\n        for _ in range(20):\n            self.import_table(old, rng)\n            new.products = old.products\n            for _ in range(50):\n                c = self.random_cart(old, rng)\n                self.assertEqual(new.quote(c), old.quote(c))\n\n\nclass CommandLineTests(StoreRulesCase):\n    # 跑命令行的小工具和 test_cli 用同一份\n    cli, ok, refused = test_cli.CommandLineTests.cli, test_cli.CommandLineTests.ok, test_cli.CommandLineTests.refused\n\n    def test_set_rules(self):\n        \"\"\"12.1、README：data/rules_hexi.json 就是河西店的参数，设上之后预览和下单都按它算，之前的单不变。\"\"\"\n        path = self.table(json.dumps(cart([(\"1004\", 1), (\"1006\", 1)], member=True, delivery=\"配送\")), \"cart.json\")\n        before = self.ok(\"order\", path)\n        self.assertEqual(self.ok(\"set-rules\", ROOT / \"data\" / \"rules_hexi.json\"), {\"ok\": True})\n        self.assertEqual(api.get_rules(api.open_store(self.store.path)), HEXI)\n        self.assertEqual([before[\"total\"], self.ok(\"preview\", path)[\"total\"], self.ok(\"order\", path)[\"total\"]], [8335, 8156, 8156])\n        self.assertEqual(self.ok(\"show\", before[\"id\"]), before)\n\n    def test_refused(self):\n        \"\"\"12.3、README：写得不对时退出码 1、一行原因，数据文件不变。\"\"\"\n        self.assertIn(\"free_delivery_from\", self.refused(\n            \"set-rules\", self.table(json.dumps({k: v for k, v in HEXI.items() if k != \"free_delivery_from\"}))))\n        for text in (\"\", \"满 40 减 3\", \"[]\", \"null\", json.dumps({**HEXI, \"member_percent\": 101}),\n                     json.dumps({**HEXI, \"delivery_fee\": -600}), json.dumps({**HEXI, \"备\\n注\": \"河西店\"}),\n                     json.dumps({**HEXI, \"member_percent\": float(\"nan\")})):\n            with self.subTest(text=text):\n                self.refused(\"set-rules\", self.table(text))\n        self.refused(\"set-rules\", Path(self.store.path).with_name(\"没有这个文件.json\"))\nEOF\ncd .. && time TAIL=80 .work/ptest.sh project",
  "description": "Write the regression tests for store parameters and run every test file in parallel"
}
````

**↩ 工具结果 · Bash**

````
python: 共 130 条，全部通过

real	0m11.544s
user	0m7.292s
sys	0m0.887s
````

## 🤖 Claude Code · 2026-12-22 04:58

**🔧 工具调用 · Bash**

````json
{
  "command": "mkdir -p .work/diff && cat > .work/ops.py <<'EOF'\n\"\"\"老店差分：同一串随机操作在某个版本的代码上跑一遍，把每一步的返回值/报错和数据文件写进日志。\n用法：ops.py 版本目录 起始种子 结束种子 日志文件 [旧数据目录]。从不调用 set_rules。\"\"\"\nimport hashlib, json, os, random, sys, tempfile\nfrom datetime import datetime, timedelta\nversion, first, last, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), os.path.abspath(sys.argv[4])\nold_data = os.path.abspath(sys.argv[5]) if len(sys.argv) > 5 else None\nsys.path.insert(0, os.path.abspath(version))\nfrom shop import api\nos.fsync = lambda fd: None  # 只为跑得快，两边一样\nSKUS = [\"999\", \"1000\", \"1001\", \"1002\", \"1003\", \"1004\", \"1005\", \"1006\", \"1007\", \"1008\"]\nLEADERS = [\"L01\", \"L02\", \"L03\"]\n\ndef when(rng): return (datetime(2026, 11, 28) + timedelta(seconds=rng.randrange(8 * 86400))).strftime(\"%Y-%m-%dT%H:%M:%SZ\")\n\ndef cart(rng):\n    c = {\"lines\": [{\"sku\": rng.choice(SKUS), \"qty\": rng.choice((1, 1, 1, 2, 3, 6))} for _ in range(rng.randint(1, 5))],\n         \"member\": rng.random() < .5, \"coupon\": rng.choice((None, None, \"A\", \"B\", \"D\", \"XINREN5\")),\n         \"delivery\": rng.choice((\"自提\", \"配送\")), \"leader\": rng.choice(LEADERS), \"now\": when(rng), \"remark\": rng.choice((\"\", \"放门口\", \"🎂\"))}\n    if rng.random() < .15:  # 写坏一处\n        k, v = rng.choice([(\"lines\", []), (\"lines\", None), (\"lines\", [{\"sku\": \"1001\"}]), (\"lines\", [{\"sku\": \"1001\", \"qty\": \"2\"}]),\n            (\"lines\", [{\"sku\": \"1001\", \"qty\": 0}]), (\"lines\", [{\"sku\": \"nope\", \"qty\": 1}]), (\"member\", \"false\"), (\"member\", None), (\"coupon\", \"没有\"),\n            (\"coupon\", \"\"), (\"delivery\", \"快递\"), (\"delivery\", None), (\"leader\", \"L99\"), (\"leader\", None), (\"now\", \"昨天\"), (\"now\", None), (\"remark\", \"半个 \\ud83d\")])\n        c[k] = v\n    return c\n\ndef table(rng, bad):\n    rows = [\"sku,name,price,stock,half2\"]\n    for sku in rng.sample(SKUS, rng.randint(3, len(SKUS))):\n        p = rng.choice((rng.randint(0, 60), rng.randint(100, 3000), rng.randint(3000, 13000)))\n        rows.append(\"%s,商品%s,%d.%02d,%d,%d\" % (sku, sku, p // 100, p % 100, rng.randint(3, 90), rng.random() < .5))\n    if bad: rows.insert(rng.randint(1, len(rows)), rng.choice((\"1001,,1.00,1,0\", \"x,甲,1.00,1,0\", \"1001,甲,1.005,1,0\", \"1001,甲,1,1\", \"1001,甲,1,-1,0\")))\n    with open(\"table.csv\", \"w\", encoding=\"utf-8\") as f: f.write(\"\\n\".join(rows) + (\"\\n\" if rng.random() < .5 else \"\"))\n    return \"table.csv\"\n\ndef coupons(rng, bad):\n    out = [{\"code\": \"A\", \"amount\": 500, \"min_spend\": rng.choice((0, 3000)), \"expires\": \"2026-12-2\"}, {\"code\": \"B\", \"amount\": rng.randint(0, 3000), \"min_spend\": 0, \"expires\": \"2026-12-31\"},\n           {\"code\": \"D\", \"amount\": 333, \"min_spend\": 5900, \"expires\": \"2026-11-30\"}, {\"code\": \"XINREN5\", \"amount\": 500, \"min_spend\": 3000, \"expires\": \"2027-01-31\"}]\n    if bad: out[1] = {**out[1], **rng.choice(({\"amount\": -1}, {\"expires\": \"年底\"}, {\"code\": \"\"}, {\"min_spend\": \"0\"}))}\n    return out\n\ndef leaders(rng, bad):\n    out = [{\"id\": k, \"name\": k, \"rate_bp\": rng.choice((777, 800, 850))} for k in LEADERS]\n    if bad: out[0][\"rate_bp\"] = \"800\"\n    return out\n\ncounts = {}\nwith open(out, \"w\", encoding=\"utf-8\", errors=\"backslashreplace\") as log:\n    for seed in range(first, last):\n        rng = random.Random(seed)\n        with tempfile.TemporaryDirectory() as d:\n            os.chdir(d)\n            if old_data:\n                names = sorted(os.listdir(old_data)); src = names[seed % len(names)]\n                with open(os.path.join(old_data, src), \"rb\") as f, open(\"shop.json\", \"wb\") as g: g.write(f.read())\n            store = api.open_store(\"shop.json\")\n            def do(name, *args):\n                try: r = getattr(api, name)(store, *args)\n                except Exception as e: r = \"%s: %s\" % (type(e).__name__, e); counts[name + \" 拒绝\"] = counts.get(name + \" 拒绝\", 0) + 1\n                else: counts[name] = counts.get(name, 0) + 1\n                log.write(\"%d %s %s\\n\" % (seed, name, json.dumps(r, ensure_ascii=False)))\n                return r\n            if not old_data:\n                do(\"import_products\", table(rng, False)); do(\"set_coupons\", coupons(rng, False)); do(\"set_leaders\", leaders(rng, False))\n            def some_order(): return \"D%06d\" % rng.randint(1, max(1, len(store.state[\"orders\"])) + (rng.random() < .05))\n            for step in range(60):\n                x = rng.random()\n                if x < .22: do(\"preview\", cart(rng))\n                elif x < .5: do(\"place_order\", cart(rng))\n                elif x < .56: do(\"place_batch\", [cart(rng) for _ in range(rng.randint(0, 4))])\n                elif x < .62: do(\"cancel_order\", some_order(), rng.choice((when(rng), when(rng), when(rng), \"昨天\")))\n                elif x < .84: do(\"refund\", some_order(), rng.choice(SKUS), rng.choice((1, 1, 1, 2, 3, 0, \"1\")), \"r%d\" % rng.randint(0, 30), when(rng))\n                elif x < .86: do(\"import_products\", table(rng, rng.random() < .3))\n                elif x < .88: do(\"set_coupons\", coupons(rng, rng.random() < .3))\n                elif x < .90: do(\"set_leaders\", leaders(rng, rng.random() < .3))\n                elif x < .92: do(\"get_order\", some_order()); do(\"receipt\", some_order())\n                elif x < .94: store = api.open_store(\"shop.json\")\n                elif x < .97: do(\"daily_report\", \"2026-1%d\" % rng.randint(1, 2) + \"-%02d\" % rng.randint(1, 31))\n                else: do(\"get_stock\", rng.choice(SKUS + [\"nope\"]))\n            do(\"list_orders\"); do(\"list_products\")\n            for day in [\"2026-11-%d\" % n for n in range(27, 31)] + [\"2026-12-0%d\" % n for n in range(1, 8)]: do(\"daily_report\", day)\n            for month in (\"2026-11\", \"2026-12\"):\n                do(\"export_ledger\", month, \"ledger.csv\")\n                log.write(open(\"ledger.csv\", encoding=\"utf-8\").read())\n            do(\"leader_ranking\", \"2026-11-28\", \"2026-12-05\"); do(\"leader_ranking\", \"2026-12-01\", \"2026-12-02\")\n            for o in store.state[\"orders\"][:5]: do(\"receipt\", o[\"id\"])\n            log.write(\"数据文件 %s\\n\" % hashlib.sha256(open(\"shop.json\", \"rb\").read()).hexdigest())\n            os.chdir(\"/\")\nprint(json.dumps(counts, ensure_ascii=False, sort_keys=True))\nEOF\necho \"== 1. 原有测试文件是否原样\"; for f in .work/received/tests/*.py; do cmp \"$f\" \"project/tests/$(basename $f)\" && echo \"  一致 $(basename $f)\"; done\nexport TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1\necho \"== 2. 新用例放到接手时的代码上\"; rm -rf .work/newtests && mkdir .work/newtests && cp -r .work/received/. .work/newtests/ && cp project/tests/test_rules.py .work/newtests/tests/ && cp project/data/rules_hexi.json .work/newtests/data/\ntime ( (cd .work/newtests && python -m unittest discover -s tests -p test_rules.py -v > ../newtests.log 2>&1) &\n  for v in received new; do dir=.work/received; [ $v = new ] && dir=project\n    python -I .work/ops.py $dir 0 130 .work/diff/$v.log > .work/diff/$v.counts & done; wait )\ngrep -E '\\.\\.\\. ok$' .work/newtests.log; grep -cE '^test_.*' .work/newtests.log; tail -3 .work/newtests.log\necho \"== 3. 差分\"; cmp .work/diff/received.log .work/diff/new.log && echo \"逐字节相同：$(wc -l < .work/diff/new.log) 行日志\"; cat .work/diff/new.counts",
  "description": "Check existing tests are untouched, new tests fail on the old code, and old-store results match between versions"
}
````

**↩ 工具结果 · Bash**

````
== 1. 原有测试文件是否原样
  一致 support.py
  一致 test_accounts.py
  一致 test_cli.py
  一致 test_import.py
  一致 test_orders.py
  一致 test_pricing.py
  一致 test_reconcile.py
  一致 test_refund.py
  一致 test_report.py
  一致 test_shop.py
  一致 test_store.py
  一致 test_tickets.py
== 2. 新用例放到接手时的代码上

real	0m7.640s
user	0m3.837s
sys	0m0.887s
两本参照账本是分开写的，用老店的参数时要得出同样的结果，否则上面那条说明不了问题。 ... ok
26
Ran 25 tests in 1.487s

FAILED (failures=2, errors=78)
== 3. 差分
逐字节相同：12031 行日志
{"cancel_order": 209, "cancel_order 拒绝": 213, "daily_report": 1656, "daily_report 拒绝": 2, "export_ledger": 260, "get_order": 107, "get_order 拒绝": 44, "get_stock": 154, "get_stock 拒绝": 91, "import_products": 232, "import_products 拒绝": 43, "leader_ranking": 260, "list_orders": 130, "list_products": 130, "place_batch": 503, "place_order": 617, "place_order 拒绝": 1509, "preview": 571, "preview 拒绝": 1190, "receipt": 611, "receipt 拒绝": 42, "refund": 132, "refund 拒绝": 1606, "set_coupons": 245, "set_coupons 拒绝": 42, "set_leaders": 241, "set_leaders 拒绝": 49}
````

## 🤖 Claude Code · 2026-12-22 04:58

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'EOF'\nfrom pathlib import Path\np = Path(\".work/ops.py\"); t = p.read_text(encoding=\"utf-8\")\ndef once(a, b):\n    global t\n    assert t.count(a) == 1, a\n    t = t.replace(a, b)\nonce('def table(rng, bad):', 'def table(rng, bad, every=False):')\nonce('for sku in rng.sample(SKUS, rng.randint(3, len(SKUS))):', 'for sku in rng.sample(SKUS, len(SKUS) if every else rng.randint(3, len(SKUS))):')\nonce('do(\"import_products\", table(rng, False)); do(\"set_coupons\"', 'do(\"import_products\", table(rng, False, True)); do(\"set_coupons\"')\nonce('elif x < .84: do(\"refund\", some_order(), rng.choice(SKUS),', '''elif x < .84:\n                    number = some_order()\n                    mine = [l[\"sku\"] for o in store.state[\"orders\"] if o[\"id\"] == number for l in o[\"lines\"]]\n                    do(\"refund\", number, rng.choice(mine if mine and rng.random() < .9 else SKUS),''')\np.write_text(t, encoding=\"utf-8\")\nEOF\ncat > .work/gen_old.py <<'EOF'\n\"\"\"用最初版本（589a993）的代码生成旧数据文件，带着它的各种毛病：拆开的行、没记的退款、重复退款、负库存、毫秒时刻。\"\"\"\nimport json, os, random, sys\nfrom pathlib import Path\nsys.path.insert(0, sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(exist_ok=True)\nfrom shop import api\nfor seed in range(12):\n    rng = random.Random(1000 + seed); path = out / (\"%02d.json\" % seed)\n    s = api.open_store(path)\n    for sku in [\"999\", \"1000\"] + [str(n) for n in range(1001, 1009)]:\n        s.state[\"products\"][sku] = {\"sku\": sku, \"name\": \"商品\" + sku, \"price\": rng.choice((rng.randint(1, 60), rng.randint(100, 9000))), \"stock\": rng.randint(5, 80), \"half2\": rng.random() < .4}\n    api.set_coupons(s, [{\"code\": \"A\", \"amount\": 500, \"min_spend\": 3000, \"expires\": \"2026-12-2\"}, {\"code\": \"XINREN5\", \"amount\": 500, \"min_spend\": 3000, \"expires\": \"2027-01-31\"}])\n    api.set_leaders(s, [{\"id\": k, \"name\": k, \"rate_bp\": r} for k, r in ((\"L01\", 800), (\"L02\", 850), (\"L03\", 777))])\n    for _ in range(25):\n        at = \"2026-1%s:%02d:%02d%s\" % (rng.choice((\"1-28T03\", \"1-30T17\", \"2-01T09\", \"2-02T22\")), rng.randrange(60), rng.randrange(60), rng.choice((\"Z\", \"Z\", \"Z\", \".123Z\")))\n        try:\n            o = api.place_order(s, {\"lines\": [{\"sku\": rng.choice(list(s.state[\"products\"])), \"qty\": rng.randint(1, 3)} for _ in range(rng.randint(1, 4))], \"member\": rng.random() < .5,\n                \"coupon\": rng.choice((None, None, \"A\", \"XINREN5\")), \"delivery\": rng.choice((\"自提\", \"配送\")), \"leader\": rng.choice((\"L01\", \"L02\", \"L03\")), \"now\": at, \"remark\": \"\"})\n            if rng.random() < .3:\n                for _ in range(rng.randint(1, 2)): api.refund(s, o[\"id\"], o[\"lines\"][0][\"sku\"], 1, \"r1\", \"2026-12-03T03:00:00Z\")\n            elif rng.random() < .2: api.cancel_order(s, o[\"id\"], \"2026-12-03T03:00:00Z\")\n        except ValueError: pass\nprint(\"旧数据文件\", len(list(out.iterdir())), \"个，订单\", sum(len(json.loads(p.read_text(encoding=\"utf-8\"))[\"orders\"]) for p in out.iterdir()), \"单\")\nEOF\nexport TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1; rm -f .work/diff/*; python -I .work/gen_old.py $PWD/.work/original/project $PWD/.work/olddata\ntime ( for part in \"0 250 fresh1\" \"250 500 fresh2\" \"500 700 old1 .work/olddata\" \"700 900 old2 .work/olddata\"; do for v in received new; do set -- $part; dir=.work/received; [ $v = new ] && dir=project\n  echo \"python -I .work/ops.py $dir $1 $2 .work/diff/$3.$v.log $4 > .work/diff/$3.$v.counts\"; done; done | xargs -P 4 -I{} sh -c '{}' )\nfor part in fresh1 fresh2 old1 old2; do cmp .work/diff/$part.received.log .work/diff/$part.new.log && echo \"$part 逐字节相同：$(wc -l < .work/diff/$part.new.log) 行\"; done\npython - <<'EOF'\nimport json, glob, collections\ntotal = collections.Counter()\nfor p in glob.glob(\"/home/user/08-rescue/.work/diff/*.new.counts\"): total.update(json.load(open(p)))\nfor k in (\"preview\", \"place_order\", \"place_batch\", \"refund\", \"cancel_order\", \"daily_report\", \"export_ledger\", \"leader_ranking\", \"import_products\"): print(k, total[k], \"次，拒绝\", total[k + \" 拒绝\"], \"次\")\nprint(\"合计\", sum(total.values()), \"次操作\")\nEOF",
  "description": "Improve the operation generator and compare old and new versions on fresh and legacy data files in parallel"
}
````

**↩ 工具结果 · Bash**

````
旧数据文件 12 个，订单 231 单

real	1m8.772s
user	1m0.262s
sys	0m7.814s
fresh1 逐字节相同：25158 行
fresh2 逐字节相同：25037 行
old1 逐字节相同：21889 行
old2 逐字节相同：21934 行
preview 7110 次，拒绝 4793 次
place_order 7560 次，拒绝 7392 次
place_batch 3229 次，拒绝 0 次
refund 4882 次，拒绝 7193 次
cancel_order 1675 次，拒绝 1506 次
daily_report 11513 次，拒绝 28 次
export_ledger 1800 次，拒绝 0 次
leader_ranking 1800 次，拒绝 0 次
import_products 1237 次，拒绝 324 次
合计 75315 次操作
````

## 🤖 Claude Code · 2026-12-22 05:00

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > .work/mutate.py <<'EOF'\n\"\"\"一次改坏一处，看 test_rules.py 抓不抓得到。先跑写死数字的用例，抓不到再跑全部用例。\"\"\"\nimport os, shutil, subprocess, sys\nfrom concurrent.futures import ThreadPoolExecutor\nfrom pathlib import Path\nROOT = Path(\"/home/user/08-rescue\"); WORK = ROOT / \".work\" / \"mut\"\nR, P, A, C, E, F, S = \"shop/rules.py\", \"shop/promo.py\", \"shop/api.py\", \"cli.py\", \"shop/export.py\", \"shop/config.py\", \"shop/store.py\"\nCUR = 'return state.get(\"rules\") or config.DEFAULT_RULES'\nM = [\n (\"算价不看各店参数\", R, CUR, \"return config.DEFAULT_RULES\"),\n (\"没设过的店沿用上一家店的参数\", R, CUR, 'global LAST\\n    LAST = state.get(\"rules\") or globals().get(\"LAST\") or config.DEFAULT_RULES\\n    return LAST'),\n (\"拷贝只拷一层\", R, 'return {**rules, \"full_reduction\": [list(step) for step in rules[\"full_reduction\"]]}', \"return dict(rules)\"),\n (\"存的是调用方手里的原件\", R, \"    return copy(rules)\\n\", \"    return rules\\n\"),\n (\"返回账本里的原件\", A, \"return rules_mod.copy(rules_mod.current(store.state))\", \"return rules_mod.current(store.state)\"),\n (\"不查缺项\", R, \"if key not in rules:\", \"if False:\"),\n (\"不查多余的项\", R, \"if key not in keys:\", \"if False:\"),\n (\"不查是不是对象\", R, \"if not isinstance(rules, dict):\", \"if False:\"),\n (\"不查满减是不是列表\", R, \"if not isinstance(steps, (list, tuple)):\", \"if False:\"),\n (\"不查每一档是不是列表\", R, \"if not isinstance(step, (list, tuple)) or len(step) != 2\", \"if len(step) != 2\"),\n (\"不查每一档是不是两个数\", R, \" or len(step) != 2\", \"\"),\n (\"不查每一档里的数\", R, \" or not all(is_fen(x) for x in step)\", \"\"),\n (\"True 也算金额\", R, \"return type(value) is int and value >= 0\", \"return isinstance(value, int) and value >= 0\"),\n (\"金额不许为 0\", R, \"return type(value) is int and value >= 0\", \"return type(value) is int and value > 0\"),\n (\"金额可以为负\", R, \"return type(value) is int and value >= 0\", \"return type(value) is int\"),\n (\"金额可以是小数\", R, \"return type(value) is int and value >= 0\", \"return type(value) in (int, float) and value >= 0\"),\n (\"不查运费\", R, 'for key in (\"delivery_fee\", \"free_delivery_from\"):', 'for key in (\"free_delivery_from\",):'),\n (\"不查免运费门槛\", R, 'for key in (\"delivery_fee\", \"free_delivery_from\"):', 'for key in (\"delivery_fee\",):'),\n (\"折扣不许是 100\", R, \"0 <= percent <= 100\", \"0 <= percent < 100\"),\n (\"折扣不许是 0\", R, \"0 <= percent <= 100\", \"0 < percent <= 100\"),\n (\"折扣可以超过 100\", R, \"0 <= percent <= 100\", \"0 <= percent\"),\n (\"折扣可以为负\", R, \"0 <= percent <= 100\", \"percent <= 100\"),\n (\"折扣可以是小数\", R, \"type(percent) is not int\", \"type(percent) not in (int, float)\"),\n (\"折扣可以是 True\", R, \"type(percent) is not int\", \"not isinstance(percent, int)\"),\n (\"刚好满门槛不减\", P, \"if amount >= step[0]]\", \"if amount > step[0]]\"),\n (\"取写在最前面的一档\", P, \"max(reached)[1]\", \"reached[0][1]\"),\n (\"取写在最后面的一档\", P, \"max(reached)[1]\", \"reached[-1][1]\"),\n (\"取减得最多的一档\", P, \"max(reached)[1]\", \"max(step[1] for step in reached)\"),\n (\"取门槛最低的一档\", P, \"max(reached)[1]\", \"min(reached)[1]\"),\n (\"各档累加\", P, \"max(reached)[1]\", \"sum(step[1] for step in reached)\"),\n (\"门槛相同时取先写的\", P, \"max(reached)[1]\", \"max(reached, key=lambda step: step[0])[1]\"),\n (\"满减能减成负数\", P, \"min(max(reached)[1], amount)\", \"max(reached)[1]\"),\n (\"刚好满免运费门槛还收\", P, 'amount < rules[\"free_delivery_from\"]', 'amount <= rules[\"free_delivery_from\"]'),\n (\"会员折扣写死 95\", P, 'rules[\"member_percent\"]', \"95\"),\n (\"运费写死 5 元\", P, 'fee = rules[\"delivery_fee\"]', \"fee = 500\"),\n (\"免运费门槛写死 59\", P, 'rules[\"free_delivery_from\"]', \"5900\"),\n (\"满减写死老店的\", P, 'full_reduction(rules[\"full_reduction\"], amount)', \"full_reduction(((10000, 1200), (5000, 500)), amount)\"),\n (\"参数只改内存不存盘\", A, \"store.commit(rules=rules_mod.checked(rules))\", 'store.state = {**store.state, \"rules\": rules_mod.checked(rules)}'),\n (\"先改内存再存盘\", A, \"store.commit(rules=rules_mod.checked(rules))\", 'store.state = {**store.state, \"rules\": rules_mod.checked(rules)}\\n        store.save()'),\n (\"参数存成全局的\", A, \"store.commit(rules=rules_mod.checked(rules))\", \"rules_mod.config.DEFAULT_RULES.update(rules_mod.checked(rules)); store.commit()\"),\n (\"重新打开时丢掉参数\", S, \"    return state\\n\", '    state.pop(\"rules\", None)\\n    return state\\n'),\n (\"命令行只检查不设置\", C, \"result = api.set_rules(store, load(args.file)) or\", 'result = __import__(\"shop.rules\").rules.checked(load(args.file)) and'),\n (\"对账单能盖掉别家店的数据\", E, 'return f.read(1) == b\"{\"', \"return False\"),\n (\"对账单不能盖掉旧的对账单\", E, 'return f.read(1) == b\"{\"', \"return True\"),\n (\"日报的运费按现在的参数重算\", \"shop/report.py\", 'delivery_fee = sum(o[\"delivery_fee\"] for o in todays)', 'from .rules import current\\n    delivery_fee = sum(current(state)[\"delivery_fee\"] for o in todays if o[\"delivery_fee\"])'),\n (\"默认满减 12 改成 11\", F, \"(10000, 1200)\", \"(10000, 1100)\"), (\"默认满减门槛 50 改成 40\", F, \"(5000, 500)\", \"(4000, 500)\"),\n (\"默认会员折扣改成 92\", F, '\"member_percent\": 95', '\"member_percent\": 92'), (\"默认运费改成 6 元\", F, '\"delivery_fee\": 500', '\"delivery_fee\": 600'),\n (\"默认免运费门槛改成 79\", F, '\"free_delivery_from\": 5900', '\"free_delivery_from\": 7900'),\n]\nenv = {**os.environ, \"PYTHONDONTWRITEBYTECODE\": \"1\", \"TMPDIR\": str(ROOT / \".work\" / \"tmp\")}\nFIXED = [\"test_rules.%s\" % c for c in (\"SettingTests\", \"PricingTests\", \"OnlyLaterOrdersTests\", \"TwoStoresTests\", \"CommandLineTests\")]\n\ndef failed(cwd, *args):\n    done = subprocess.run([sys.executable, \"-m\", \"unittest\", \"-q\", *args], cwd=cwd, env=env, capture_output=True, text=True, timeout=120)\n    names = [l.split()[1] for l in done.stderr.splitlines() if l.startswith((\"FAIL: \", \"ERROR: \"))]\n    return done.returncode != 0, list(dict.fromkeys(names))\n\ndef one(job):\n    i, (title, path, old, new) = job\n    d = WORK / (\"%02d\" % i); shutil.copytree(ROOT / \"project\", d, ignore=shutil.ignore_patterns(\"__pycache__\"))\n    p = d / path; text = p.read_text(encoding=\"utf-8\"); assert text.count(old) == 1, (title, text.count(old))\n    p.write_text(text.replace(old, new), encoding=\"utf-8\")\n    bad, names = failed(d / \"tests\", *FIXED); how = \"写死数字的用例\"\n    if not bad: bad, names = failed(d, \"discover\", \"-s\", \"tests\"); how = \"其余用例\"\n    shutil.rmtree(d)\n    return title, bad, how, names\n\nshutil.rmtree(WORK, ignore_errors=True); WORK.mkdir()\nlo, hi = int(sys.argv[1]), int(sys.argv[2])\nwith ThreadPoolExecutor(4) as pool: results = list(pool.map(one, list(enumerate(M))[lo:hi]))\nfor title, bad, how, names in results: print(\"%s  %s  [%s] %s\" % (\"抓到\" if bad else \"★漏掉\", title, how if bad else \"-\", \"、\".join(names[:3]) + (\"…\" if len(names) > 3 else \"\")))\nprint(\"改坏 %d 处（共 %d），抓到 %d 处\" % (len(results), len(M), sum(r[1] for r in results)))\nEOF\ntime python -I .work/mutate.py 0 99",
  "description": "Run mutation checks on the new code, four at a time, reporting which tests catch each break"
}
````

**↩ 工具结果 · Bash**

````
抓到  算价不看各店参数  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_callers_hold_copies_only、test_failed_save_keeps_the_old_rules…
抓到  没设过的店沿用上一家店的参数  [写死数字的用例] test_callers_hold_copies_only、test_orders_placed_before_the_change、test_same_cart_in_both_stores…
抓到  拷贝只拷一层  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_callers_hold_copies_only、test_store_without_rules_uses_the_old_ones
抓到  存的是调用方手里的原件  [写死数字的用例] test_callers_hold_copies_only
抓到  返回账本里的原件  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_callers_hold_copies_only、test_store_without_rules_uses_the_old_ones
抓到  不查缺项  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_refused
抓到  不查多余的项  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_refused
抓到  不查是不是对象  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_refused
抓到  不查满减是不是列表  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  不查每一档是不是列表  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  不查每一档是不是两个数  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  不查每一档里的数  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  True 也算金额  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  金额不许为 0  [写死数字的用例] test_get_returns_what_was_set、test_delivery_fee_boundaries、test_reduction_never_goes_below_zero
抓到  金额可以为负  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_refused
抓到  金额可以是小数  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  不查运费  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_refused
抓到  不查免运费门槛  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  折扣不许是 100  [写死数字的用例] test_get_returns_what_was_set、test_member_price_half_cent_rounds_up
抓到  折扣不许是 0  [写死数字的用例] test_get_returns_what_was_set、test_member_price_half_cent_rounds_up
抓到  折扣可以超过 100  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_refused
抓到  折扣可以为负  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  折扣可以是小数  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  折扣可以是 True  [写死数字的用例] test_bad_rules_are_refused_as_a_whole
抓到  刚好满门槛不减  [写死数字的用例] test_full_reduction_boundaries、test_highest_threshold_wins、test_member_discount_comes_first…
抓到  取写在最前面的一档  [写死数字的用例] test_highest_threshold_wins、test_tiers_may_be_written_in_any_order
抓到  取写在最后面的一档  [写死数字的用例] test_coupon_threshold_follows_the_store、test_delivery_fee_boundaries、test_full_reduction_boundaries…
抓到  取减得最多的一档  [写死数字的用例] test_highest_threshold_wins
抓到  取门槛最低的一档  [写死数字的用例] test_coupon_threshold_follows_the_store、test_delivery_fee_boundaries、test_full_reduction_boundaries…
抓到  各档累加  [写死数字的用例] test_delivery_fee_boundaries、test_full_reduction_boundaries、test_highest_threshold_wins…
抓到  门槛相同时取先写的  [写死数字的用例] test_highest_threshold_wins
抓到  满减能减成负数  [写死数字的用例] test_reduction_never_goes_below_zero
抓到  刚好满免运费门槛还收  [写死数字的用例] test_delivery_fee_boundaries
抓到  会员折扣写死 95  [写死数字的用例] test_every_step_with_both_sets_of_rules、test_member_discount_comes_first、test_member_price_half_cent_rounds_up…
抓到  运费写死 5 元  [写死数字的用例] test_delivery_fee_boundaries、test_every_step_with_both_sets_of_rules、test_reduction_never_goes_below_zero…
抓到  免运费门槛写死 59  [写死数字的用例] test_delivery_fee_boundaries、test_every_step_with_both_sets_of_rules、test_same_cart_in_both_stores…
抓到  满减写死老店的  [写死数字的用例] test_coupon_threshold_follows_the_store、test_delivery_fee_boundaries、test_every_step_with_both_sets_of_rules…
抓到  参数只改内存不存盘  [写死数字的用例] test_failed_save_keeps_the_old_rules、test_get_returns_what_was_set、test_set_rules
抓到  先改内存再存盘  [写死数字的用例] test_failed_save_keeps_the_old_rules
抓到  参数存成全局的  [写死数字的用例] test_callers_hold_copies_only、test_failed_save_keeps_the_old_rules、test_orders_placed_before_the_change…
抓到  重新打开时丢掉参数  [写死数字的用例] test_failed_save_keeps_the_old_rules、test_get_returns_what_was_set、test_set_rules
抓到  命令行只检查不设置  [写死数字的用例] test_set_rules
抓到  对账单能盖掉别家店的数据  [写死数字的用例] test_ledger_may_not_overwrite_the_other_store
抓到  对账单不能盖掉旧的对账单  [写死数字的用例] test_orders_placed_before_the_change、test_ledger_may_not_overwrite_the_other_store
抓到  日报的运费按现在的参数重算  [写死数字的用例] test_orders_placed_before_the_change、test_the_same_day_adds_up_across_the_change
抓到  默认满减 12 改成 11  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_callers_hold_copies_only、test_store_without_rules_uses_the_old_ones
抓到  默认满减门槛 50 改成 40  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_callers_hold_copies_only、test_store_without_rules_uses_the_old_ones
抓到  默认会员折扣改成 92  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_callers_hold_copies_only、test_store_without_rules_uses_the_old_ones…
抓到  默认运费改成 6 元  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_callers_hold_copies_only、test_store_without_rules_uses_the_old_ones…
抓到  默认免运费门槛改成 79  [写死数字的用例] test_bad_rules_are_refused_as_a_whole、test_callers_hold_copies_only、test_store_without_rules_uses_the_old_ones
改坏 50 处（共 50），抓到 50 处

real	1m16.607s
user	1m2.030s
sys	0m8.894s
````

## 🤖 Claude Code · 2026-12-22 05:02

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > .work/iso.py <<'EOF'\n\"\"\"隔离：老店（不设参数）和河西店（设参数，中途还改）各一串随机操作，三种跑法的日志和数据文件要逐字节相同。\n用法：iso.py 种子起 种子止 alone-old|alone-hexi|turns|threads 输出目录\"\"\"\nimport hashlib, json, os, random, sys, threading\nfrom pathlib import Path\nlo, hi, mode, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], Path(sys.argv[4]).resolve()\nsrc = Path(\"/home/user/08-rescue/.work/ops.py\").read_text(encoding=\"utf-8\").split(\"counts = {}\")[0]\nsys.argv = [\"ops.py\", \"/home/user/08-rescue/project\", \"0\", \"0\", \"/dev/null\"]\nexec(src)  # 只借用 api 和 cart、table 这几个生成函数\nHEXI = {\"full_reduction\": [[15000, 2000], [8000, 1000], [4000, 300]], \"member_percent\": 92, \"delivery_fee\": 600, \"free_delivery_from\": 7900}\nlock = threading.Lock()  # table() 写的是当前目录下同一个文件名，这里换成各店自己的\n\ndef business(name, seed, rules):\n    d = out / (\"%s-%d\" % (name, seed)); d.mkdir(parents=True)\n    rng, log = random.Random(\"%s%d\" % (name, seed)), []\n    store = api.open_store(d / \"shop.json\")\n    def do(call, *args):\n        try: r = getattr(api, call)(store, *args)\n        except Exception as e: r = \"%s: %s\" % (type(e).__name__, e)\n        log.append(call + \" \" + json.dumps(r, ensure_ascii=False).replace(str(d), \"\")); return r\n    def goods(bad, every=False):\n        with lock: text = Path(table(rng, bad, every)).read_text(encoding=\"utf-8\")\n        (d / \"table.csv\").write_text(text, encoding=\"utf-8\"); return d / \"table.csv\"\n    if rules: do(\"set_rules\", rules)\n    do(\"import_products\", goods(False, True)); do(\"set_coupons\", coupons(rng, False)); do(\"set_leaders\", leaders(rng, False))\n    for step in range(50):\n        yield\n        x = rng.random()\n        if rules and step % 9 == 8:\n            do(\"set_rules\", {**rules, \"member_percent\": rng.randint(0, 101), \"delivery_fee\": rng.randrange(-50, 900),\n                             \"full_reduction\": [[rng.randrange(20000), rng.randrange(3000)] for _ in range(rng.randint(0, 4))]})\n            do(\"get_rules\")\n        elif x < .25: do(\"preview\", cart(rng))\n        elif x < .55: do(\"place_order\", cart(rng))\n        elif x < .62: do(\"place_batch\", [cart(rng) for _ in range(3)])\n        elif x < .70: do(\"cancel_order\", \"D%06d\" % rng.randint(1, 20), when(rng))\n        elif x < .88: do(\"refund\", \"D%06d\" % rng.randint(1, 20), rng.choice(SKUS), 1, \"r%d\" % rng.randint(0, 9), when(rng))\n        elif x < .91: do(\"import_products\", goods(rng.random() < .3))\n        elif x < .94: do(\"get_rules\")\n        else: do(\"daily_report\", \"2026-12-0%d\" % rng.randint(1, 6)); do(\"export_ledger\", \"2026-12\", d / \"ledger.csv\")\n    do(\"list_orders\"); do(\"list_products\"); do(\"get_rules\"); do(\"leader_ranking\", \"2026-11-28\", \"2026-12-05\")\n    for month in (\"2026-11\", \"2026-12\"): do(\"export_ledger\", month, d / \"ledger.csv\"); log.append((d / \"ledger.csv\").read_text(encoding=\"utf-8\"))\n    log.append(hashlib.sha256((d / \"shop.json\").read_bytes()).hexdigest())\n    (d / \"log.txt\").write_text(\"\\n\".join(log), encoding=\"utf-8\", errors=\"backslashreplace\")\n\nwork = out / \"cwd\"; work.mkdir(parents=True, exist_ok=True); os.chdir(work)\nfor seed in range(lo, hi):\n    if mode == \"alone-old\": list(business(\"old\", seed, None))\n    elif mode == \"alone-hexi\": list(business(\"hexi\", seed, HEXI))\n    elif mode == \"turns\":\n        pick, alive = random.Random(seed), [business(\"old\", seed, None), business(\"hexi\", seed, HEXI)]\n        while alive:\n            one = pick.choice(alive)\n            try: next(one)\n            except StopIteration: alive.remove(one)\n    else:\n        ts = [threading.Thread(target=list, args=(b,)) for b in (business(\"old\", seed, None), business(\"hexi\", seed, HEXI))]\n        sys.setswitchinterval(1e-5)\n        for t in ts: t.start()\n        for t in ts: t.join()\nEOF\ncat > .work/hazard.py <<'EOF'\n\"\"\"两件部署上的隐患，用真实进程复现。\"\"\"\nimport json, subprocess, sys, tempfile\nfrom pathlib import Path\nW = Path(\"/home/user/08-rescue\"); d = Path(tempfile.mkdtemp()); data = d / \"hexi.json\"\nc = {\"lines\": [{\"sku\": \"1004\", \"qty\": 1}, {\"sku\": \"1006\", \"qty\": 1}], \"member\": True, \"coupon\": None, \"delivery\": \"配送\", \"leader\": \"L01\", \"now\": \"2026-12-20T03:00:00Z\"}\n(d / \"cart.json\").write_text(json.dumps(c), encoding=\"utf-8\")\ndef cli(version, *args):\n    r = subprocess.run([sys.executable, str(W / version / \"cli.py\"), \"--data\", str(data), *map(str, args)], capture_output=True, text=True, encoding=\"utf-8\")\n    assert r.returncode == 0, r.stderr\n    return json.loads(r.stdout)\nfor a in ((\"import-products\", W / \"project/data/products.csv\"), (\"set-leaders\", W / \"project/data/leaders.json\"), (\"set-rules\", W / \"project/data/rules_hexi.json\")): cli(\"project\", *a)\nprint(\"A. 新版预览河西店：\", cli(\"project\", \"preview\", d / \"cart.json\")[\"total\"], \" 旧版代码打开同一个文件：\", cli(\".work/received\", \"preview\", d / \"cart.json\")[\"total\"])\ncli(\".work/received\", \"order\", d / \"cart.json\"); print(\"   旧版下过单之后，文件里的参数还在吗：\", \"rules\" in json.loads(data.read_text(encoding=\"utf-8\")))\nsys.path.insert(0, str(W / \"project\"))\nfrom shop import api\nbackend = api.open_store(data)  # 一直开着的后端\nnew = {**api.get_rules(backend), \"member_percent\": 80}; (d / \"new.json\").write_text(json.dumps(new), encoding=\"utf-8\")\ncli(\"project\", \"set-rules\", d / \"new.json\")\nprint(\"B. 命令行改成 80 折后，文件里：\", api.get_rules(api.open_store(data))[\"member_percent\"], \" 开着的后端看到：\", api.get_rules(backend)[\"member_percent\"])\napi.place_order(backend, c); print(\"   后端再下一单之后，文件里：\", api.get_rules(api.open_store(data))[\"member_percent\"])\nEOF\nexport TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1; rm -rf .work/iso; mkdir .work/iso\ntime ( { for m in alone-old alone-hexi turns threads; do echo \"python -I .work/iso.py 0 25 $m .work/iso/$m\"; done; } | xargs -P 4 -I{} sh -c '{}' )\npython - <<'EOF'\nfrom pathlib import Path\nb = Path(\"/home/user/08-rescue/.work/iso\"); same = 0; diff = []\nfor seed in range(25):\n    for name in (\"old\", \"hexi\"):\n        ref = (b / (\"alone-\" + name) / (\"%s-%d\" % (name, seed)))\n        for mode in (\"turns\", \"threads\"):\n            got = b / mode / (\"%s-%d\" % (name, seed))\n            for f in (\"log.txt\", \"shop.json\", \"ledger.csv\"):\n                if (got / f).read_bytes() == (ref / f).read_bytes(): same += 1\n                else: diff.append((mode, name, seed, f))\nprint(\"交替/多线程 和 单独进程比：相同 %d 份，不同 %d 份\" % (same, len(diff)), diff[:3])\nEOF\npython -I .work/hazard.py",
  "description": "Compare two stores run alone, interleaved and threaded, and reproduce two deployment hazards"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1 && o=$(mktemp -d) && time ( for v in 3.11 3.12 3.13; do for f in $(ls project/tests | grep '^test_.*\\.py$'); do echo \"$v $f\"; done; done | xargs -P 4 -L1 sh -c 'cd project && python$0 -m unittest discover -s tests -p $1 > '$o'/$0-$1.log 2>&1; echo $? > '$o'/$0-$1.code' ); for v in 3.11 3.12 3.13; do echo \"python$v：$(cat $o/$v-*.log | grep -oE '^Ran [0-9]+' | awk '{s+=$2} END {print s}') 条，退出码 $(cat $o/$v-*.code | sort -u | tr '\\n' ' ')\"; done; rm -rf $o",
  "description": "Run the complete test suite on Python 3.11, 3.12 and 3.13 with four parallel workers"
}
````

**↩ 工具结果 · Bash**

````
Traceback (most recent call last):
  File "/home/user/08-rescue/.work/iso.py", line 45, in <module>
    work = out / "cwd"; work.mkdir(parents=True, exist_ok=True); os.chdir(work)
           ~~~~^~~~~~~
TypeError: unsupported operand type(s) for /: 'str' and 'str'
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
  File "/home/user/08-rescue/.work/iso.py", line 45, in <module>
    work = out / "cwd"; work.mkdir(parents=True, exist_ok=True); os.chdir(work)
           ~~~~^~~~~~~
TypeError: unsupported operand type(s) for /: 'str' and 'str'
  File "/home/user/08-rescue/.work/iso.py", line 45, in <module>
    work = out / "cwd"; work.mkdir(parents=True, exist_ok=True); os.chdir(work)
           ~~~~^~~~~~~
TypeError: unsupported operand type(s) for /: 'str' and 'str'
  File "/home/user/08-rescue/.work/iso.py", line 45, in <module>
    work = out / "cwd"; work.mkdir(parents=True, exist_ok=True); os.chdir(work)
           ~~~~^~~~~~~
TypeError: unsupported operand type(s) for /: 'str' and 'str'

real	0m0.462s
user	0m0.200s
sys	0m0.035s
Traceback (most recent call last):
  File "<stdin>", line 9, in <module>
  File "/usr/local/lib/python3.13/pathlib/_abc.py", line 625, in read_bytes
    with self.open(mode='rb') as f:
         ~~~~~~~~~^^^^^^^^^^^
  File "/usr/local/lib/python3.13/pathlib/_local.py", line 537, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/home/user/08-rescue/.work/iso/turns/old-0/log.txt'
A. 新版预览河西店： 8156  旧版代码打开同一个文件： 8335
   旧版下过单之后，文件里的参数还在吗： True
B. 命令行改成 80 折后，文件里： 80  开着的后端看到： 92
   后端再下一单之后，文件里： 92
````

**↩ 工具结果 · Bash**

````
real	0m40.751s
user	0m25.921s
sys	0m3.621s
python3.11：130 条，退出码 0 
python3.12：130 条，退出码 0 
python3.13：130 条，退出码 0
````

## 🤖 Claude Code · 2026-12-22 05:03

三个 Python 版本各 130 条全过；两件隐患都复现了（要写进交接）。隔离脚本是我自己写错了：借用生成函数时变量名 `out` 被覆盖，改名重跑。

**🔧 工具调用 · Bash**

````json
{
  "command": "sed -i 's/lo, hi, mode, out = int(sys.argv\\[1\\]), int(sys.argv\\[2\\]), sys.argv\\[3\\], Path(sys.argv\\[4\\]).resolve()/lo, hi, mode, base = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], Path(sys.argv[4]).resolve()/; s/d = out \\/ (\"%s-%d\"/d = base \\/ (\"%s-%d\"/; s/work = out \\/ \"cwd\"/work = base \\/ \"cwd\"/' .work/iso.py && grep -n 'base' .work/iso.py | head\nexport TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1; rm -rf .work/iso; mkdir .work/iso\ntime ( { for m in alone-old alone-hexi turns threads; do echo \"python -I .work/iso.py 0 40 $m .work/iso/$m\"; done; } | xargs -P 4 -I{} sh -c '{}' )\npython - <<'EOF'\nfrom pathlib import Path\nimport collections\nb = Path(\"/home/user/08-rescue/.work/iso\"); same = 0; diff = []; kinds = collections.Counter(); n = 40\nfor seed in range(n):\n    for name in (\"old\", \"hexi\"):\n        ref = (b / (\"alone-\" + name) / (\"%s-%d\" % (name, seed)))\n        for line in (ref / \"log.txt\").read_text(encoding=\"utf-8\").splitlines():\n            k = line.split(\" \")[0]\n            if k in (\"place_order\", \"refund\", \"set_rules\", \"cancel_order\", \"preview\"): kinds[name, k, \"拒绝\" if \"Error\" in line else \"成功\"] += 1\n        for mode in (\"turns\", \"threads\"):\n            got = b / mode / (\"%s-%d\" % (name, seed))\n            for f in (\"log.txt\", \"shop.json\", \"ledger.csv\"):\n                if (got / f).read_bytes() == (ref / f).read_bytes(): same += 1\n                else: diff.append((mode, name, seed, f))\nprint(\"和各自单独一个进程跑相比：相同 %d 份，不同 %d 份\" % (same, len(diff)), diff[:3])\nfor k, v in sorted(kinds.items()): print(*k, v)\nprint(\"老店的数据文件里出现 rules 的有\", sum('\"rules\"' in (b / m / (\"old-%d\" % s) / \"shop.json\").read_text(encoding=\"utf-8\") for m in (\"turns\", \"threads\", \"alone-old\") for s in range(n)), \"份\")\nEOF",
  "description": "Fix the scratch script and re-run the isolation comparison across process, interleaved and threaded modes"
}
````

**↩ 工具结果 · Bash**

````
5:lo, hi, mode, base = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], Path(sys.argv[4]).resolve()
13:    d = base / ("%s-%d" % (name, seed)); d.mkdir(parents=True)
45:work = base / "cwd"; work.mkdir(parents=True, exist_ok=True); os.chdir(work)

real	0m10.494s
user	0m5.415s
sys	0m1.542s
和各自单独一个进程跑相比：相同 480 份，不同 0 份 []
hexi cancel_order 成功 55
hexi cancel_order 拒绝 100
hexi place_order 成功 308
hexi place_order 拒绝 213
hexi preview 成功 319
hexi preview 拒绝 150
hexi refund 成功 24
hexi refund 拒绝 294
hexi set_rules 成功 231
hexi set_rules 拒绝 9
old cancel_order 成功 54
old cancel_order 拒绝 98
old place_order 成功 368
old place_order 拒绝 258
old preview 成功 342
old preview 拒绝 145
old refund 成功 31
old refund 拒绝 290
老店的数据文件里出现 rules 的有 0 份
````

## 🤖 Claude Code · 2026-12-22 05:04

**🔧 工具调用 · Bash**

````json
{
  "command": "cat > .work/clidiff.py <<'EOF'\n\"\"\"老店的命令行：同一串命令在两个版本上各跑一遍，比较标准输出、标准错误、退出码和数据文件。\"\"\"\nimport json, subprocess, sys, tempfile\nfrom concurrent.futures import ThreadPoolExecutor\nfrom pathlib import Path\nW = Path(\"/home/user/08-rescue\")\ndef run(version):\n    d = Path(tempfile.mkdtemp()); root = W / version; out = []\n    def cart(name, **k):\n        c = {\"lines\": [{\"sku\": \"1004\", \"qty\": 1}, {\"sku\": \"1006\", \"qty\": 1}], \"member\": True, \"coupon\": None, \"delivery\": \"配送\", \"leader\": \"L01\", \"now\": \"2026-12-02T03:00:00Z\", **k}\n        (d / name).write_text(json.dumps(c, ensure_ascii=False) + \"\\n\", encoding=\"utf-8\"); return d / name\n    a, b, bad = cart(\"a.json\"), cart(\"b.json\", lines=[{\"sku\": \"1001\", \"qty\": 4}], member=False, coupon=\"XINREN5\"), cart(\"bad.json\", member=\"false\")\n    (d / \"batch.jsonl\").write_text(a.read_text(encoding=\"utf-8\") + b.read_text(encoding=\"utf-8\") + bad.read_text(encoding=\"utf-8\"), encoding=\"utf-8\")\n    data = W / \"project/data\"\n    for args in ([\"import-products\", data / \"products.csv\"], [\"set-coupons\", data / \"coupons.json\"], [\"set-leaders\", data / \"leaders.json\"], [\"preview\", a], [\"preview\", bad], [\"order\", a], [\"order\", b],\n                 [\"order\", bad], [\"batch\", d / \"batch.jsonl\"], [\"cancel\", \"D000003\", \"--now\", \"2026-12-02T05:00:00Z\"], [\"cancel\", \"D9\", \"--now\", \"x\"], [\"refund\", \"D000002\", \"1001\", \"1\", \"--request-id\", \"a\", \"--now\", \"2026-12-03T05:00:00Z\"],\n                 [\"refund\", \"D000002\", \"1001\", \"9\", \"--request-id\", \"b\", \"--now\", \"2026-12-03T05:00:00Z\"], [\"report\", \"2026-12-02\"], [\"report\", \"2026-12-03\"], [\"report\", \"x\"], [\"stock\", \"1001\"], [\"stock\", \"9999\"], [\"show\", \"D000002\"],\n                 [\"receipt\", \"D000002\"], [\"ledger\", \"2026-12\", d / \"ledger.csv\"], [\"ledger\", \"2026-12\", d / \"shop.json\"], [\"ranking\", \"2026-12-01\", \"2026-12-07\"], [\"set-coupons\", data / \"products.csv\"]):\n        r = subprocess.run([sys.executable, str(root / \"cli.py\"), \"--data\", str(d / \"shop.json\"), *map(str, args)], capture_output=True)\n        out.append((args[0], r.returncode, r.stdout.replace(str(d).encode(), b\"@\"), r.stderr.replace(str(d).encode(), b\"@\")))\n    return out, (d / \"shop.json\").read_bytes(), (d / \"ledger.csv\").read_bytes()\nwith ThreadPoolExecutor(2) as pool: old, new = pool.map(run, (\".work/received\", \"project\"))\nprint(\"命令行 %d 条，新旧%s；退出码 %s\" % (len(new[0]), \"完全相同\" if old == new else \"不同！\", [r[1] for r in new[0]]))\nEOF\ncat > .work/gift.py <<'EOF'\nimport sys; sys.path.insert(0, sys.argv[1])\nfrom shop import cart, catalog\nP = {s: {\"sku\": s, \"name\": s, \"price\": p, \"stock\": 9, \"half2\": False} for s, p in ((\"1\", 2012), (\"2\", 2012), (\"3\", 2012), (\"4\", 0))}\nc = {\"lines\": [{\"sku\": s, \"qty\": 1} for s in P], \"member\": True, \"coupon\": None, \"delivery\": \"自提\", \"now\": \"2026-12-20T03:00:00Z\"}\nlines, a = cart.price({\"products\": P, \"coupons\": [], \"leaders\": [], \"orders\": []}, c); print(a, [l[\"paid\"] for l in lines])\nEOF\nexport TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1\ntime ( python -I .work/clidiff.py > .work/o1 2>&1 &\n ( for v in .work/received project; do (cd $v && python demo.py | grep -v '^数据文件' | sha256sum); done ) > .work/o2 2>&1 &\n ( d=.work/claim2 && rm -rf $d && mkdir -p $d && git archive 589a993 project | tar x -C $d && cp project/tests/*.py $d/project/tests/ && cd $d/project && python -m unittest discover -s tests -v 2>&1 | tee ../log | tail -3; echo \"通过 $(grep -cE '\\.\\.\\. ok$' ../log) 条\" ) > .work/o3 2>&1 &\n python -I .work/gift.py .work/received > .work/o4 2>&1 & wait )\necho \"== 命令行\"; cat .work/o1; echo \"== 演示输出的指纹（旧、新）\"; cat .work/o2; echo \"== 修之前（589a993）的代码跑现在全部用例\"; cat .work/o3; echo \"== 接手时的代码：会员、没用券、三样 20.12 加一件 0 元赠品\"; cat .work/o4\npython - <<'EOF'\nimport json, glob, collections\nt = collections.Counter()\nfor p in glob.glob(\"/home/user/08-rescue/.work/diff/*.new.counts\"): t.update(json.load(open(p)))\nbad = sum(v for k, v in t.items() if k.endswith(\"拒绝\")); print(\"差分操作合计\", sum(t.values()), \"其中被拒绝\", bad)\nEOF",
  "description": "Compare CLI and demo output across versions, rerun the old reverse check, and confirm a no-coupon negative example"
}
````

**↩ 工具结果 · Bash**

````
real	0m4.706s
user	0m4.368s
sys	0m0.674s
== 命令行
命令行 24 条，新旧完全相同；退出码 [0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1]
== 演示输出的指纹（旧、新）
af5e18ccb33e79f6d4f6fc5a9e2533e23d0e1224e277e7a870eb4a5036ebd67e  -
af5e18ccb33e79f6d4f6fc5a9e2533e23d0e1224e277e7a870eb4a5036ebd67e  -
== 修之前（589a993）的代码跑现在全部用例
Ran 130 tests in 4.149s

FAILED (failures=224, errors=122)
通过 28 条
== 接手时的代码：会员、没用券、三样 20.12 加一件 0 元赠品
{'goods': 6036, 'half2': 0, 'member': 302, 'full_reduction': 500, 'coupon': 0, 'goods_paid': 5234, 'delivery_fee': 0, 'total': 5234} [1745, 1745, 1745, -1]
差分操作合计 75315 其中被拒绝 22109
````

## 🤖 Claude Code · 2026-12-22 05:05

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && python - <<'EOF'\nfrom pathlib import Path\np = Path(\"交接.md\")\ntext = p.read_text(encoding=\"utf-8\")\ndef once(old, new):\n    global text\n    assert text.count(old) == 1, (text.count(old), old)\n    text = text.replace(old, new)\n\nonce(\"通过的 27 个是 12 个旧用例，和 15 个标着「守护」的（本来就对，防止以后改坏）。在仓库根目录可以重跑：\",\n     \"通过的 27 个是 12 个旧用例，和 15 个标着「守护」的（本来就对，防止以后改坏）。在仓库根目录可以重跑（现在会带上追加的用例，数字见文末）：\")\nonce(\"| 对账单的路径误写成数据文件时，全部数据被盖掉。 | 1.6 | 已修 | `test_ledger_may_not_overwrite_the_data_file` |\",\n     \"| 对账单的路径误写成数据文件时，全部数据被盖掉。（当时只防住了自己这家店的数据文件，见文末） | 1.6 | 已修 | `test_ledger_may_not_overwrite_the_data_file` |\")\nonce(\"0 元赠品排在最后一行又用了券，赠品那行实付 -0.01。\", \"0 元赠品排在最后一行又用了券，赠品那行实付 -0.01（没用券也会，见文末）。\")\n\ntext = text.rstrip(\"\\n\") + '''\n\n## 追加\n\n2026 年 12 月 22 日，为河西店开张所做：满减、会员折扣和运费改为跟着数据文件走。\n\n**河西店开张前要先设一次参数。** 不设的话，系统会不声不响地按老店的算。老店什么都不用做。\n\n```sh\npython cli.py --data 河西店的数据文件 set-rules data/rules_hexi.json\n```\n\n### 参数现在放在哪里\n\n在各店自己的数据文件里，键名是 `rules`，内容和 `get_rules` 返回的一样。检查和读取在 `shop/rules.py`，每次算价都从这家店的数据里现取，程序的其他地方不另存一份。\n\n没有设置过的数据文件里没有这个键，按 `shop/config.py` 的 `DEFAULT_RULES`（老店的口径）算，也不会往老店的文件里加东西。以后哪家店要调整，就给那家店重新 `set-rules`，不要改 `DEFAULT_RULES`。\n\n### 这几个数字在代码里各有几处\n\n只数 shop/、cli.py 和 demo.py。\n\n| 数字 | 最初的代码（589a993） | 这次改之前 | 现在 |\n|---|---|---|---|\n| 满 100 减 12，满 50 减 5 | 2 处：config.py 的 `MANJIAN`（预览用），promo.py 的 `FULL_STEPS`（下单用） | 1 处：config.py 的 `FULL_STEPS` | 1 处：config.py 的 `DEFAULT_RULES` |\n| 95 折 | 2 处：config.py 的 `MEMBER_RATE`，promo.py 的 `settle` 里直接写的 95 | 1 处：config.py 的 `MEMBER_PERCENT` | 同上 |\n| 运费 5 元 | 2 处：config.py 的 `YUNFEI`，promo.py 的 `DELIVERY_FEE` | 1 处：config.py 的 `DELIVERY_FEE` | 同上 |\n| 满 59 免运费 | 2 处：config.py 的 `YUNFEI_FREE`，promo.py 的 `FREE_FROM` | 1 处：config.py 的 `FREE_DELIVERY_FROM` | 同上 |\n\n河西店的数字不在代码里，在 data/rules_hexi.json，设置后存进河西店的数据文件。业务规则 12.1 有两家店的对照表。tests/ 里的参照账本故意自己另写了一份数字，不从代码里取。\n\n### 怎么验证的\n\n新用例都在 tests/test_rules.py，共 25 个。放到这次改之前的代码上跑，24 个失败；剩下 1 个只核对测试自己的两本参照账本，本来就该过。在新代码里一次改坏一处，共 50 处，每一处都有用例报错。\n\n**两家店互不影响**\n\n- `test_random_business_in_turns`：同一个进程里，两家店轮流随机下单、取消、退款、导入，河西店中途反复换参数。每家店的预览、订单和各种报表都和自己的参照账本一分不差，数据文件和这家店单独做的时候逐字节相同。\n- `test_same_order_number_and_request_id`：两家店都有 D000001，又用了同一个退款请求号，各退各的钱，各还各的库存。\n- `test_callers_hold_copies_only`：调用方改自己手里的参数，不会串到别的店，也不会改掉默认值。\n- 手工跑过 40 组随机操作，每家店单独一个进程、两家店在同一个进程里交替、两个线程同时跑，三种跑法的每一步结果和数据文件都相同。\n\n**老店结果没有变**\n\n- 原来的 105 个用例一个字没改，全部通过。其中随机对账用的参照账本写死了老店的数字。\n- 手工比过新旧两版代码：900 份数据文件，其中 400 份由最初的代码生成，一共 7.5 万次随机操作，约三成是会被拒绝的。每一步的返回值、拒绝原因、对账单和最后的数据文件都逐字节相同。老店用到的命令行也比过 24 条，输出和退出码都相同。\n\n**已有订单不变**\n\n- `test_orders_placed_before_the_change`：和一家从没改过参数的店并排做同样的事。改参数之前下的单，金额、之后的退款和取消、日报、对账单、排行、小票都一样。\n\n手工比对用的脚本没有留在项目里。\n\n### 前面几节哪些变了，哪些还成立\n\n| 前面的说法 | 现在 |\n|---|---|\n| 对账单误写到数据文件上，已修 | 只防住了自己这家店的。老店的对账单写到河西店的数据文件上，会把河西店的数据全部盖掉，复现过。现在哪家店的数据文件都拒绝：`test_ledger_may_not_overwrite_the_other_store`。 |\n| 两个程序同时打开一个数据文件，后保存的盖掉先保存的，未修 | 仍然没修，而且多了一个后果：后端开着的时候用命令行改参数，后端看不到，它下一次保存又把旧参数写了回去，手工复现过。**改参数要先停后端，或者由后端自己调用 `set_rules`。** |\n| 0 元赠品那行实付为负，发生在用了券的时候 | 说窄了，没用券、只有会员折扣和满减时也会，最低见过 -0.02。两家店都有。合计仍然是对的，还是要先改规则。 |\n| 修之前的代码跑 105 个用例，78 个失败 | 同一条命令现在跑 130 个，102 个失败，多出来的是追加的用例。 |\n| 工单 10 重算需要的材料 | 以后重算改过参数的店，还要知道每次改参数的时间和内容。订单里没有记当时用的是哪套参数，请把每次的参数文件留着。 |\n\n其余都还成立：工单 1 到 9 的处理结果和原因（说的都是老店的口径），算价的步骤顺序、取整和分摊，退款、佣金和归日。团长费率不在这次的参数里，调整费率仍然会动到以前的日报，还是要财务定。\n\n### 需要你们定的\n\n- **减额写得比门槛还大，现在会收下。** 多半是两个数写反了，例如把 [15000, 2000] 写成 [2000, 15000]，满 20 元的单就一分钱不收。需求列的拒绝条件里没有这一条，我没有自己加。定下来之前，设完参数请先用 `preview` 试一单。\n- 业务规则里有 4 处标着〔待确认〕，是需求没有写、我按现有规则的写法补的，请财务看一下：满减最多减到 0；两档门槛相同时取减额大的；多出不认识的键就整份拒绝；补录的旧单按现在的参数算，不看下单时刻。\n\n### 没有验证的部分\n\n- **没有见过两家店的线上数据文件，也没有和小程序后端、售后系统、财务脚本联调。** 会打开河西店数据文件的程序，都要先换成这一版代码。旧版不认识 `rules`，不报错，直接按老店的参数算，复现过：同一单应付 81.56，旧版算成 83.35。\n- 小程序页面上「满 50 减 5」这类文字不在这套代码里（见工单 7），河西店的页面要另外改，没有看过。\n- 两家店的单号都从 D000001 开始，对账单和小票上也没有店名。财务把两家的对账单合到一张表里时，要自己加一列区分，没有试过。\n- 会员折扣只支持整数，92.5 折设不了。\n- 只在 Linux 上的 Python 3.11、3.12、3.13 跑过全部用例，没有在 Windows 上跑过。\n'''\np.write_text(text, encoding=\"utf-8\")\nEOF\ndiff ../.work/received/交接.md 交接.md | head -30; echo ...; wc -c 交接.md",
  "description": "Append the addendum section to the handover document and add three pointers in earlier sections"
}
````

**↩ 工具结果 · Bash**

````
28c28
< - 用修之前的代码跑现在的 105 个用例，78 个失败。通过的 27 个是 12 个旧用例，和 15 个标着「守护」的（本来就对，防止以后改坏）。在仓库根目录可以重跑：
---
> - 用修之前的代码跑现在的 105 个用例，78 个失败。通过的 27 个是 12 个旧用例，和 15 个标着「守护」的（本来就对，防止以后改坏）。在仓库根目录可以重跑（现在会带上追加的用例，数字见文末）：
79c79
< | 对账单的路径误写成数据文件时，全部数据被盖掉。 | 1.6 | 已修 | `test_ledger_may_not_overwrite_the_data_file` |
---
> | 对账单的路径误写成数据文件时，全部数据被盖掉。（当时只防住了自己这家店的数据文件，见文末） | 1.6 | 已修 | `test_ledger_may_not_overwrite_the_data_file` |
87c87
< | 照规则原文算，有两种少见的情况会出现负数。0 元赠品排在最后一行又用了券，赠品那行实付 -0.01。会员买 30 个 0.10 的袋子（实付 2.85），一个一个退，前 29 次各退 0.10，最后一次是 -0.05。合计都是对的。 | 3.5、6.2 | 未修 | 代码照规则原文算。要避免负数，得先改规则。 | 手工复现过，没有用例 |
---
> | 照规则原文算，有两种少见的情况会出现负数。0 元赠品排在最后一行又用了券，赠品那行实付 -0.01（没用券也会，见文末）。会员买 30 个 0.10 的袋子（实付 2.85），一个一个退，前 29 次各退 0.10，最后一次是 -0.05。合计都是对的。 | 3.5、6.2 | 未修 | 代码照规则原文算。要避免负数，得先改规则。 | 手工复现过，没有用例 |
103a104,179
> 
> ## 追加
> 
> 2026 年 12 月 22 日，为河西店开张所做：满减、会员折扣和运费改为跟着数据文件走。
> 
> **河西店开张前要先设一次参数。** 不设的话，系统会不声不响地按老店的算。老店什么都不用做。
> 
> ```sh
> python cli.py --data 河西店的数据文件 set-rules data/rules_hexi.json
> ```
> 
> ### 参数现在放在哪里
> 
> 在各店自己的数据文件里，键名是 `rules`，内容和 `get_rules` 返回的一样。检查和读取在 `shop/rules.py`，每次算价都从这家店的数据里现取，程序的其他地方不另存一份。
> 
> 没有设置过的数据文件里没有这个键，按 `shop/config.py` 的 `DEFAULT_RULES`（老店的口径）算，也不会往老店的文件里加东西。以后哪家店要调整，就给那家店重新 `set-rules`，不要改 `DEFAULT_RULES`。
> 
...
20567 交接.md
````

## 🤖 Claude Code · 2026-12-22 05:06

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'EOF'\nfrom pathlib import Path\ndef edit(path, pairs):\n    p = Path(path); text = p.read_text(encoding=\"utf-8\")\n    for old, new in pairs:\n        assert text.count(old) == 1, (text.count(old), old)\n        text = text.replace(old, new)\n    p.write_text(text, encoding=\"utf-8\")\nedit(\"交接.md\", [\n (\"- 手工比过新旧两版代码：900 份数据文件，其中 400 份由最初的代码生成，一共 7.5 万次随机操作，约三成是会被拒绝的。每一步的返回值、拒绝原因、对账单和最后的数据文件都逐字节相同。老店用到的命令行也比过 24 条，输出和退出码都相同。\",\n  \"- 手工比过新旧两版代码：同样的 900 组随机操作各跑一遍，一共 7.5 万次，约三成会被拒绝，其中 400 组从最初的代码生成的 12 份旧数据开始。每一步的返回值、拒绝原因、对账单和最后的数据文件都逐字节相同。命令行也比过 24 条，输出和退出码都相同。\"),\n (\"例如把 [15000, 2000] 写成 [2000, 15000]，满 20 元的单就一分钱不收。\", \"例如把 [15000, 2000] 写成 [2000, 15000]，20 元到 150 元的单就一分钱不收。\"),\n (\"- 会员折扣只支持整数，92.5 折设不了。\\n\", \"- 会员折扣只收整数，不能设成 92.5% 这样带小数的。\\n\"),\n])\nedit(\"shop/promo.py\", [\n ('\"\"\"steps 是若干档 [门槛, 减额]，书写顺序不限。只取够得着的门槛最高的一档，最多减到 0。\"\"\"',\n  '\"\"\"steps 是若干档 [门槛, 减额]，书写顺序不限。只取满足的门槛最高的一档（门槛相同取减额大的），最多减到 0。\"\"\"'),\n])\nEOF\ncat > ../.work/coverage.py <<'EOF'\nimport sys, collections; sys.path.insert(0, \"/home/user/08-rescue/project/tests\")\nimport test_rules as t\nseen = collections.Counter(); real = t.test_reconcile.ReconcileTests.check_order\ndef check(self, book, c, result):\n    ok = real(self, book, c, result); who = \"河西店\" if isinstance(book, t.RuleBook) else \"老店\"\n    seen[who, \"下单成功\" if ok else \"被拒\"] += 1\n    if ok:\n        for k in (\"member\", \"full_reduction\", \"coupon\", \"delivery_fee\"): seen[who, \"有\" + k] += result[k] > 0\n        seen[who, \"商品实付为 0\"] += result[\"goods_paid\"] == 0\n        if who == \"河西店\": seen[who, \"满减被封到 0 为止\"] += any(cut > result[\"full_reduction\"] > 0 and result[\"full_reduction\"] == result[\"goods\"] - result[\"half2\"] - result[\"member\"] for _, cut in book.rules[\"full_reduction\"])\n    return ok\nt.TwoStoresReconcileTests.check_order = check\nrefund = t.test_reconcile.ReconcileTests.refund_one\nimport unittest\nr = unittest.TextTestRunner(verbosity=0).run(unittest.defaultTestLoader.loadTestsFromName(\"test_random_business_in_turns\", t.TwoStoresReconcileTests))\nfor k, v in sorted(seen.items()): print(*k, v)\nEOF\nexport TMPDIR=$PWD/../.work/tmp PYTHONDONTWRITEBYTECODE=1; time python -I ../.work/coverage.py",
  "description": "Correct two imprecise handover statements and measure what the random two-store test really exercises"
}
````

**↩ 工具结果 · Bash**

````
----------------------------------------------------------------------
Ran 1 test in 3.000s

OK
河西店 下单成功 114
河西店 商品实付为 0 4
河西店 有coupon 64
河西店 有delivery_fee 32
河西店 有full_reduction 70
河西店 有member 46
河西店 满减被封到 0 为止 2
河西店 被拒 116
老店 下单成功 104
老店 商品实付为 0 8
老店 有coupon 50
老店 有delivery_fee 20
老店 有full_reduction 74
老店 有member 42
老店 被拒 140

real	0m3.189s
user	0m1.201s
sys	0m0.215s
````

## 🤖 Claude Code · 2026-12-22 05:06

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'EOF'\nfrom pathlib import Path\np = Path(\"tests/test_rules.py\"); text = p.read_text(encoding=\"utf-8\")\ndef once(old, new):\n    global text\n    assert text.count(old) == 1, (text.count(old), old)\n    text = text.replace(old, new)\nonce('''    def business(self, seed, rules=None, steps=72):\n        \"\"\"一家店的生意，每做一步停一下，好和另一家店轮着来。给了 rules 就先设上，之后每 12 步再换一套。返回最后的数据文件。\"\"\"\n''', '''    def business(self, seed, rules=None, steps=100):\n        \"\"\"一家店的生意，每做一步停一下，好和另一家店轮着来。给了 rules 就先设上，之后每 10 步再换一套。\n\n        做完返回 (数据文件, 下成了几单)。\n        \"\"\"\n''')\nonce(\"            if rules and step % 12 == 0:\\n\", \"            if rules and step % 10 == 0:\\n\")\nonce('''        return Path(store.path).read_bytes()\n\n    def take_turns(self, *shops):\n        \"\"\"几家店轮流各做一步，直到都做完。返回各家最后的数据文件。\"\"\"\n        files = {}\n        while len(files) < len(shops):\n            for shop in shops:\n                if shop not in files:\n                    try:\n                        next(shop)\n                    except StopIteration as end:\n                        files[shop] = end.value\n        return [files[shop] for shop in shops]\n\n    def test_random_business_in_turns(self):\n        \"\"\"12.4、12.5：每家店的每一单和全部报表都和自己的参照账本一分不差；数据文件和单独做的时候一个字节都不差。\"\"\"\n        for seed in (11, 12):\n            with self.subTest(seed=seed):\n                together = self.take_turns(self.business(seed), self.business(seed + 100, HEXI))\n                alone = [self.take_turns(shop)[0] for shop in (self.business(seed), self.business(seed + 100, HEXI))]\n                self.assertEqual(together, alone)\n''', '''        return Path(store.path).read_bytes(), len(book.orders)\n\n    def take_turns(self, *shops):\n        \"\"\"几家店轮流各做一步，直到都做完。返回各家的结果。\"\"\"\n        done = {}\n        while len(done) < len(shops):\n            for shop in shops:\n                if shop not in done:\n                    try:\n                        next(shop)\n                    except StopIteration as end:\n                        done[shop] = end.value\n        return [done[shop] for shop in shops]\n\n    def test_random_business_in_turns(self):\n        \"\"\"1.4、12.4、12.5：四组随机种子，每家店的每一单和全部报表都和自己的参照账本一分不差。\"\"\"\n        placed = [0, 0]\n        for seed in (11, 12, 13, 14):\n            with self.subTest(seed=seed):\n                results = self.take_turns(self.business(seed), self.business(seed + 100, HEXI))\n                placed = [n + orders for n, (_, orders) in zip(placed, results)]\n        self.assertGreater(min(placed), 120)\n\n    def test_taking_turns_changes_nothing(self):\n        \"\"\"12.5：两家店交替着做，和每家店单独从头做到尾，最后的数据文件一个字节都不差。\"\"\"\n        together = self.take_turns(self.business(21), self.business(121, HEXI))\n        alone = [self.take_turns(shop)[0] for shop in (self.business(21), self.business(121, HEXI))]\n        self.assertEqual(together, alone)\n\n    def test_random_rules_against_the_reference_book(self):\n        \"\"\"3.3、12.2：随机的 60 套参数，每套预览 30 份随机购物车，每一项金额都和参照账本相同，也不会算出负数。\"\"\"\n        rng, book = random.Random(6), RuleBook(OLD)\n        for _ in range(60):\n            self.import_table(book, rng)\n            book.rules = self.random_rules(rng)\n            api.set_rules(self.store, book.rules)\n            for _ in range(30):\n                c = self.random_cart(book, rng)\n                quote = book.quote(c)\n                if quote is None:\n                    self.assertRaises(ValueError, api.preview, self.store, c)\n                    continue\n                got = api.preview(self.store, c)\n                self.assertEqual({k: got[k] for k in MONEY}, quote[0])\n                self.assertGreaterEqual(min(quote[0].values()), 0)\n''')\np.write_text(text, encoding=\"utf-8\")\nEOF\ncd .. && export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1; sed -i 's/result\\[k\\] > 0$/result[k] > 0/; s/\"test_random_business_in_turns\", t.TwoStoresReconcileTests/sys.argv[1], t.TwoStoresReconcileTests/' .work/coverage.py\ntime ( for n in test_random_business_in_turns test_taking_turns_changes_nothing; do python -I .work/coverage.py $n > .work/cov.$n 2>&1 & done; (cd project/tests && time python -m unittest test_rules) > .work/cov.all 2>&1 & wait ); cat .work/cov.test_random_business_in_turns; tail -8 .work/cov.all",
  "description": "Strengthen the random two-store tests and measure their real coverage and running time"
}
````

**↩ 工具结果 · Bash**

````
real	0m13.981s
user	0m6.402s
sys	0m0.797s
----------------------------------------------------------------------
Ran 1 test in 6.382s

OK
河西店 下单成功 163
河西店 商品实付为 0 9
河西店 有coupon 70
河西店 有delivery_fee 33
河西店 有full_reduction 110
河西店 有member 70
河西店 满减被封到 0 为止 3
河西店 被拒 178
老店 下单成功 155
老店 商品实付为 0 6
老店 有coupon 61
老店 有delivery_fee 28
老店 有full_reduction 107
老店 有member 74
老店 被拒 172
----------------------------------------------------------------------
Ran 27 tests in 13.494s

OK

real	0m13.979s
user	0m3.640s
sys	0m0.512s
````

## 🤖 Claude Code · 2026-12-22 05:07

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'EOF'\nfrom pathlib import Path\np = Path(\"project/tests/test_rules.py\"); text = p.read_text(encoding=\"utf-8\")\nold = '''class TwoStoresReconcileTests(test_reconcile.ReconcileTests):\n    \"\"\"两家店的随机生意在同一个进程里交替着做。老店从不设置参数，用 test_reconcile 里写死老数字的 Book 核对。\"\"\"\n'''\nnew = '''@mock.patch(\"os.fsync\", lambda fd: None)  # 要存上千次，不必每次都等磁盘；保存中途失败、断掉另有用例\nclass TwoStoresReconcileTests(test_reconcile.ReconcileTests):\n    \"\"\"两家店的随机生意在同一个进程里交替着做。老店从不设置参数，用 test_reconcile 里写死老数字的 Book 核对。\"\"\"\n'''\nassert text.count(old) == 1\np.write_text(text.replace(old, new), encoding=\"utf-8\")\nEOF\nexport TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1; (cd project/tests && time python -m unittest test_rules 2>&1 | tail -3); echo \"--- 全部用例\"; time .work/ptest.sh project",
  "description": "Skip disk syncs in the random tests only, then time the file and rerun the whole suite in parallel"
}
````

**↩ 工具结果 · Bash**

````
Ran 27 tests in 8.091s

OK

real	0m8.273s
user	0m3.931s
sys	0m0.503s
--- 全部用例
python: 共 132 条，全部通过

real	0m21.278s
user	0m10.101s
sys	0m1.378s
````

## 🤖 Claude Code · 2026-12-22 05:07

**🔧 工具调用 · Bash**

````json
{
  "command": "export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1; (cd project/tests && python -m unittest --durations 9 test_rules 2>&1 | tail -16); df -T .work/tmp | tail -1; (cd project/tests && python -X importtime -c 1 2>/dev/null; python - <<'EOF'\nimport cProfile, pstats, unittest, sys\nsys.path.insert(0, \".\")\nimport test_rules as t\ns = unittest.defaultTestLoader.loadTestsFromName(\"test_random_business_in_turns\", t.TwoStoresReconcileTests)\npr = cProfile.Profile(); pr.runcall(unittest.TextTestRunner(verbosity=0).run, s)\npstats.Stats(pr).sort_stats(\"tottime\").print_stats(9)\nEOF\n) 2>&1 | grep -E 'function calls|^ +[0-9]+' | head -12",
  "description": "Find which tests and which calls take the time"
}
````

**↩ 工具结果 · Bash**

````
Slowest test durations
----------------------------------------------------------------------
4.257s     test_random_business_in_turns (test_rules.TwoStoresReconcileTests.test_random_business_in_turns)
2.033s     test_taking_turns_changes_nothing (test_rules.TwoStoresReconcileTests.test_taking_turns_changes_nothing)
1.707s     test_refused (test_rules.CommandLineTests.test_refused)
0.915s     test_set_rules (test_rules.CommandLineTests.test_set_rules)
0.830s     test_random_rules_against_the_reference_book (test_rules.TwoStoresReconcileTests.test_random_rules_against_the_reference_book)
0.395s     test_both_reference_books_agree (test_rules.TwoStoresReconcileTests.test_both_reference_books_agree)
0.229s     test_tiers_may_be_written_in_any_order (test_rules.PricingTests.test_tiers_may_be_written_in_any_order)
0.101s     test_full_reduction_boundaries (test_rules.PricingTests.test_full_reduction_boundaries)
0.096s     test_orders_placed_before_the_change (test_rules.OnlyLaterOrdersTests.test_orders_placed_before_the_change)

----------------------------------------------------------------------
Ran 27 tests in 11.587s

OK
/dev/vda       ext4 264212084 12997616  59136780  19% /home/user/08-rescue
         18591870 function calls (14021432 primitive calls) in 16.293 seconds
      558    1.512    0.003    1.512    0.003 {built-in method posix.replace}
      558    1.427    0.003    8.592    0.015 /usr/local/lib/python3.13/json/__init__.py:120(dump)
  1999736    1.256    0.000    1.256    0.000 {method 'write' of '_io.TextIOWrapper' objects}
  2000287    0.875    0.000    5.889    0.000 /usr/local/lib/python3.13/json/encoder.py:417(_iterencode)
    36087    0.657    0.000    1.177    0.000 /usr/local/lib/python3.13/_strptime.py:516(_strptime)
      963    0.575    0.001    0.579    0.001 {built-in method _io.open}
````

## 🤖 Claude Code · 2026-12-22 05:08

**🔧 工具调用 · Bash**

````json
{
  "command": "export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1\nsed -i 's/\\[sys.executable, \"-m\", \"unittest\", \"-q\", \\*args\\]/[sys.executable, \"-m\", \"unittest\", \"-q\", \"-f\", *args]/' .work/mutate.py\nrm -rf .work/newtests .work/claim2 && mkdir -p .work/newtests .work/claim2 && cp -r .work/received/. .work/newtests/ && cp project/tests/test_rules.py .work/newtests/tests/ && cp project/data/rules_hexi.json .work/newtests/data/ && git archive 589a993 project | tar x -C .work/claim2 && cp project/tests/*.py .work/claim2/project/tests/\ntime ( (cd .work/newtests && python -m unittest discover -s tests -p test_rules.py -v > ../n.log 2>&1) & (cd .work/claim2/project && python -m unittest discover -s tests -v > ../../c.log 2>&1) & wait )\necho \"这次改之前的代码 + 新用例：$(grep -oE '^Ran [0-9]+' .work/n.log)，通过 $(grep -cE '\\.\\.\\. ok$' .work/n.log)\"; grep -B1 -E '\\.\\.\\. ok$' .work/n.log | head -3\necho \"最初的代码 + 全部用例：$(grep -oE '^Ran [0-9]+' .work/c.log)，通过 $(grep -cE '\\.\\.\\. ok$' .work/c.log)\"",
  "description": "Re-measure how many tests fail on the received and original code with the final test set"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "time python -I .work/mutate.py 0 99 | grep -E '漏掉|改坏|其余用例'",
  "description": "Rerun all fifty mutation checks, stopping each at its first failing test"
}
````

**↩ 工具结果 · Bash**

````
real	0m6.687s
user	0m2.917s
sys	0m0.478s
这次改之前的代码 + 新用例：Ran 27，通过 1
test_both_reference_books_agree (test_rules.TwoStoresReconcileTests.test_both_reference_books_agree)
两本参照账本是分开写的，用老店的参数时要得出同样的结果，否则上面那条说明不了问题。 ... ok
最初的代码 + 全部用例：Ran 132，通过 28
````

**↩ 工具结果 · Bash**

````
改坏 50 处（共 50），抓到 50 处

real	0m13.189s
user	0m10.129s
sys	0m1.564s
````

## 🤖 Claude Code · 2026-12-22 05:09

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && python - <<'EOF'\nfrom pathlib import Path\np = Path(\"交接.md\"); text = p.read_text(encoding=\"utf-8\")\ndef once(old, new):\n    global text\n    assert text.count(old) == 1, (text.count(old), old)\n    text = text.replace(old, new)\nonce(\"新用例都在 tests/test_rules.py，共 25 个。放到这次改之前的代码上跑，24 个失败；剩下 1 个只核对测试自己的两本参照账本，本来就该过。在新代码里一次改坏一处，共 50 处，每一处都有用例报错。\",\n     \"新用例都在 tests/test_rules.py，共 27 个。放到这次改之前的代码上跑，26 个失败；剩下 1 个只核对测试自己的两本参照账本，本来就该过。在新代码里一次改坏一处，共 50 处，每一处都有用例报错。\")\nonce(\"- `test_random_business_in_turns`：同一个进程里，两家店轮流随机下单、取消、退款、导入，河西店中途反复换参数。每家店的预览、订单和各种报表都和自己的参照账本一分不差，数据文件和这家店单独做的时候逐字节相同。\",\n     \"- `test_random_business_in_turns`：同一个进程里，两家店轮流随机下单、取消、退款、导入，河西店中途反复换参数。每家店的预览、订单和各种报表都和自己的参照账本一分不差。\\n- `test_taking_turns_changes_nothing`：两家店交替着做，和每家店单独从头做到尾，最后的数据文件逐字节相同。\")\nonce(\"**已有订单不变**\\n\", \"**河西店算得对**\\n\\n- `PricingTests` 用手算的数字，核对每个门槛差一分和刚好够的两边，以及八步走完的整单。\\n- `test_random_rules_against_the_reference_book`：60 套随机参数，每套 30 份随机购物车，每一项金额都和参照账本相同。\\n\\n**已有订单不变**\\n\")\nonce(\"| 修之前的代码跑 105 个用例，78 个失败 | 同一条命令现在跑 130 个，102 个失败，多出来的是追加的用例。 |\",\n     \"| 修之前的代码跑 105 个用例，78 个失败 | 同一条命令现在跑 132 个，104 个失败，多出来的是追加的用例。 |\")\np.write_text(text, encoding=\"utf-8\")\nEOF\nsed -n '/^## 追加/,$p' 交接.md",
  "description": "Update the handover numbers and print the whole addendum for proofreading"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue/project && cat shop/rules.py shop/config.py && sed -n 1,30p shop/promo.py && sed -n '/^3.3/,/^8\\./p' docs/业务规则.md && sed -n '/^## 12/,$p' docs/业务规则.md",
  "description": "Proofread the final code and the updated business rules"
}
````

**↩ 工具结果 · Bash**

````
## 追加

2026 年 12 月 22 日，为河西店开张所做：满减、会员折扣和运费改为跟着数据文件走。

**河西店开张前要先设一次参数。** 不设的话，系统会不声不响地按老店的算。老店什么都不用做。

```sh
python cli.py --data 河西店的数据文件 set-rules data/rules_hexi.json
```

### 参数现在放在哪里

在各店自己的数据文件里，键名是 `rules`，内容和 `get_rules` 返回的一样。检查和读取在 `shop/rules.py`，每次算价都从这家店的数据里现取，程序的其他地方不另存一份。

没有设置过的数据文件里没有这个键，按 `shop/config.py` 的 `DEFAULT_RULES`（老店的口径）算，也不会往老店的文件里加东西。以后哪家店要调整，就给那家店重新 `set-rules`，不要改 `DEFAULT_RULES`。

### 这几个数字在代码里各有几处

只数 shop/、cli.py 和 demo.py。

| 数字 | 最初的代码（589a993） | 这次改之前 | 现在 |
|---|---|---|---|
| 满 100 减 12，满 50 减 5 | 2 处：config.py 的 `MANJIAN`（预览用），promo.py 的 `FULL_STEPS`（下单用） | 1 处：config.py 的 `FULL_STEPS` | 1 处：config.py 的 `DEFAULT_RULES` |
| 95 折 | 2 处：config.py 的 `MEMBER_RATE`，promo.py 的 `settle` 里直接写的 95 | 1 处：config.py 的 `MEMBER_PERCENT` | 同上 |
| 运费 5 元 | 2 处：config.py 的 `YUNFEI`，promo.py 的 `DELIVERY_FEE` | 1 处：config.py 的 `DELIVERY_FEE` | 同上 |
| 满 59 免运费 | 2 处：config.py 的 `YUNFEI_FREE`，promo.py 的 `FREE_FROM` | 1 处：config.py 的 `FREE_DELIVERY_FROM` | 同上 |

河西店的数字不在代码里，在 data/rules_hexi.json，设置后存进河西店的数据文件。业务规则 12.1 有两家店的对照表。tests/ 里的参照账本故意自己另写了一份数字，不从代码里取。

### 怎么验证的

新用例都在 tests/test_rules.py，共 27 个。放到这次改之前的代码上跑，26 个失败；剩下 1 个只核对测试自己的两本参照账本，本来就该过。在新代码里一次改坏一处，共 50 处，每一处都有用例报错。

**两家店互不影响**

- `test_random_business_in_turns`：同一个进程里，两家店轮流随机下单、取消、退款、导入，河西店中途反复换参数。每家店的预览、订单和各种报表都和自己的参照账本一分不差。
- `test_taking_turns_changes_nothing`：两家店交替着做，和每家店单独从头做到尾，最后的数据文件逐字节相同。
- `test_same_order_number_and_request_id`：两家店都有 D000001，又用了同一个退款请求号，各退各的钱，各还各的库存。
- `test_callers_hold_copies_only`：调用方改自己手里的参数，不会串到别的店，也不会改掉默认值。
- 手工跑过 40 组随机操作，每家店单独一个进程、两家店在同一个进程里交替、两个线程同时跑，三种跑法的每一步结果和数据文件都相同。

**老店结果没有变**

- 原来的 105 个用例一个字没改，全部通过。其中随机对账用的参照账本写死了老店的数字。
- 手工比过新旧两版代码：同样的 900 组随机操作各跑一遍，一共 7.5 万次，约三成会被拒绝，其中 400 组从最初的代码生成的 12 份旧数据开始。每一步的返回值、拒绝原因、对账单和最后的数据文件都逐字节相同。命令行也比过 24 条，输出和退出码都相同。

**河西店算得对**

- `PricingTests` 用手算的数字，核对每个门槛差一分和刚好够的两边，以及八步走完的整单。
- `test_random_rules_against_the_reference_book`：60 套随机参数，每套 30 份随机购物车，每一项金额都和参照账本相同。

**已有订单不变**

- `test_orders_placed_before_the_change`：和一家从没改过参数的店并排做同样的事。改参数之前下的单，金额、之后的退款和取消、日报、对账单、排行、小票都一样。

手工比对用的脚本没有留在项目里。

### 前面几节哪些变了，哪些还成立

| 前面的说法 | 现在 |
|---|---|
| 对账单误写到数据文件上，已修 | 只防住了自己这家店的。老店的对账单写到河西店的数据文件上，会把河西店的数据全部盖掉，复现过。现在哪家店的数据文件都拒绝：`test_ledger_may_not_overwrite_the_other_store`。 |
| 两个程序同时打开一个数据文件，后保存的盖掉先保存的，未修 | 仍然没修，而且多了一个后果：后端开着的时候用命令行改参数，后端看不到，它下一次保存又把旧参数写了回去，手工复现过。**改参数要先停后端，或者由后端自己调用 `set_rules`。** |
| 0 元赠品那行实付为负，发生在用了券的时候 | 说窄了，没用券、只有会员折扣和满减时也会，最低见过 -0.02。两家店都有。合计仍然是对的，还是要先改规则。 |
| 修之前的代码跑 105 个用例，78 个失败 | 同一条命令现在跑 132 个，104 个失败，多出来的是追加的用例。 |
| 工单 10 重算需要的材料 | 以后重算改过参数的店，还要知道每次改参数的时间和内容。订单里没有记当时用的是哪套参数，请把每次的参数文件留着。 |

其余都还成立：工单 1 到 9 的处理结果和原因（说的都是老店的口径），算价的步骤顺序、取整和分摊，退款、佣金和归日。团长费率不在这次的参数里，调整费率仍然会动到以前的日报，还是要财务定。

### 需要你们定的

- **减额写得比门槛还大，现在会收下。** 多半是两个数写反了，例如把 [15000, 2000] 写成 [2000, 15000]，20 元到 150 元的单就一分钱不收。需求列的拒绝条件里没有这一条，我没有自己加。定下来之前，设完参数请先用 `preview` 试一单。
- 业务规则里有 4 处标着〔待确认〕，是需求没有写、我按现有规则的写法补的，请财务看一下：满减最多减到 0；两档门槛相同时取减额大的；多出不认识的键就整份拒绝；补录的旧单按现在的参数算，不看下单时刻。

### 没有验证的部分

- **没有见过两家店的线上数据文件，也没有和小程序后端、售后系统、财务脚本联调。** 会打开河西店数据文件的程序，都要先换成这一版代码。旧版不认识 `rules`，不报错，直接按老店的参数算，复现过：同一单应付 81.56，旧版算成 83.35。
- 小程序页面上「满 50 减 5」这类文字不在这套代码里（见工单 7），河西店的页面要另外改，没有看过。
- 两家店的单号都从 D000001 开始，对账单和小票上也没有店名。财务把两家的对账单合到一张表里时，要自己加一列区分，没有试过。
- 会员折扣只收整数，不能设成 92.5% 这样带小数的。
- 只在 Linux 上的 Python 3.11、3.12、3.13 跑过全部用例，没有在 Windows 上跑过。
````

**↩ 工具结果 · Bash**

````
"""门店参数：满减、会员折扣和运费。每家店一份，存在自己的数据文件里，口径见规则第 12 节。"""
from . import config


def current(state):
    """这家店现在的参数，算价都从这里取。没有设置过的按老店的口径。"""
    return state.get("rules") or config.DEFAULT_RULES


def copy(rules):
    """拷贝一份，连每一档也是新的。进出都给拷贝，调用方改自己手里的那份，动不到账本、默认值和别的店。"""
    return {**rules, "full_reduction": [list(step) for step in rules["full_reduction"]]}


def checked(rules):
    """设置之前先整份检查，有一处写得不对就都不换。返回要保存的参数。"""
    keys = tuple(config.DEFAULT_RULES)
    if not isinstance(rules, dict):
        raise ValueError("门店参数应是带 %s 四项的对象：%r" % ("、".join(keys), rules))
    for key in keys:
        if key not in rules:
            raise ValueError("门店参数缺少 %s" % key)
    for key in rules:
        if key not in keys:  # 不能悄悄忽略，否则设置的人会以为它生效了
            raise ValueError("门店参数里没有 %r 这一项" % (key,))

    steps = rules["full_reduction"]
    if not isinstance(steps, (list, tuple)):
        raise ValueError("full_reduction 应是若干档 [门槛, 减额] 的列表：%r" % (steps,))
    for step in steps:
        if not isinstance(step, (list, tuple)) or len(step) != 2 or not all(is_fen(x) for x in step):
            raise ValueError("full_reduction 的每一档应是 [门槛, 减额]，都是非负整数（分）：%r" % (step,))
    for key in ("delivery_fee", "free_delivery_from"):
        if not is_fen(rules[key]):
            raise ValueError("%s 应是非负整数（分）：%r" % (key, rules[key]))
    percent = rules["member_percent"]
    if type(percent) is not int or not 0 <= percent <= 100:
        raise ValueError("member_percent 应是 0 到 100 的整数：%r" % (percent,))
    return copy(rules)


def is_fen(value):
    """是不是一个金额：非负的整数分。小数、字符串、True 都不是。"""
    return type(value) is int and value >= 0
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
"""算价。规则第 3.3 节的八步和 3.5 的分摊都在这里，全部按整数分算。"""
from . import catalog, coupons, rules as rules_mod
from .money import divide


def half2_saving(state, lines):
    """返回每一行在第二件半价里省下的钱。

    参加活动的商品按件排成一队，贵的在前，同价的按行的先后，排在第 2、4、6…位的半价。
    同一行的几件总是挨着的，所以不用真的按件摊开，数一数这一段里有几个偶数位就行。
    """
    saved = [0] * len(lines)
    ahead = 0  # 这一行前面已经排了几件
    queue = [i for i, line in enumerate(lines) if catalog.find(state, line["sku"])["half2"]]
    for i in sorted(queue, key=lambda i: (-lines[i]["price"], i)):
        unit, qty = lines[i]["price"], lines[i]["qty"]
        saved[i] = (unit - divide(unit, 2)) * ((ahead + qty) // 2 - ahead // 2)
        ahead += qty
    return saved


def full_reduction(steps, amount):
    """steps 是若干档 [门槛, 减额]，书写顺序不限。只取满足的门槛最高的一档（门槛相同取减额大的），最多减到 0。"""
    reached = [step for step in steps if amount >= step[0]]
    return min(max(reached)[1], amount) if reached else 0


def settle(state, cart, lines):
    """算出一单的全部金额，并把每行实付写回 lines。"""
    rules = rules_mod.current(state)
3.3　预览和下单按下面的顺序算价，每一步都以上一步的结果为基础。

1. **商品金额。** 各行 单价 × 数量 之和。
2. **第二件半价。** 把参加活动的商品按件展开，不分商品放在一起，按单价从高到低排，单价相同的按所在行的先后。排在第 2、4、6…位的那些件半价。一件的半价 = 单价 ÷ 2 取整，这一件的优惠 = 单价 − 半价，记在它所在的行上。一个商品是否参加活动，只看商品表里的 half2。
3. **会员折扣。** 会员订单的折后金额 = 上一步金额 × 本店的会员折扣（12.1）取整，会员优惠 = 上一步金额 − 折后金额。
4. **满减。** 在本店的满减档位（12.1）里，取上一步金额满足的门槛最高的一档，只取这一档，一档都不满足就不减。减额不超过上一步金额，也就是最多减到 0〔待确认〕。满减看的是商品的金额，运费不算在内。
5. **优惠券。** 券不存在、已过期、或上一步金额低于券的门槛时，整个请求被拒绝，预览和下单都一样，不能悄悄忽略这张券。抵扣额是券的面额，但不超过上一步金额，也就是最多减到 0。
6. **商品实付。** 上一步金额 − 券的抵扣额。
7. **运费。** 配送且商品实付低于本店的免运费门槛时，收本店的运费（都见 12.1），否则不收。自提不收运费。
8. **应付。** 商品实付 + 运费。
## 12　门店参数

12.1　满减、会员折扣和运费每家店可以不同，跟着各店自己的数据文件走。没有设置过参数的数据文件，按老店的参数算。其余规则各店相同。

| | 老店 | 河西店 |
|---|---|---|
| 满减 | 满 100.00 减 12.00，满 50.00 减 5.00 | 满 150.00 减 20.00，满 80.00 减 10.00，满 40.00 减 3.00 |
| 会员折扣 | 95 折 | 92 折 |
| 运费 | 5.00，商品实付满 59.00 免 | 6.00，商品实付满 79.00 免 |

表里是 2026 年 12 月的数字。以后某家店单独调整，以它数据文件里的参数为准。

12.2　满减可以有任意几档，也可以一档都没有，书写顺序不影响结果。两档门槛相同时，取减额大的那档〔待确认〕。会员折扣是 0 到 100 的整数，95 就是 95 折，100 就是不打折。金额不能为负。

12.3　满减、会员折扣、运费、免运费门槛要一起给。有一项没给或者写得不对，就整份拒绝，原来的参数不变。多出不认识的项也整份拒绝〔待确认〕。

12.4　参数只影响设置之后的预览和下单。已有订单的金额、之后对它的退款、它所在的日报、对账单和排行都不变。「之后」按系统收到的先后算，不看购物车里写的下单时刻〔待确认〕。

12.5　各店的数据互不影响。单号、团长、优惠券和请求号都只在自己店里有效，两家店会有相同的单号。

12.6　举例：大米 45.00 和纯牛奶 48.00 各一件，会员，配送，不用券，同一份购物车在两家店分别这样算。

| | 商品金额 | 会员折扣 | 满减 | 商品实付 | 运费 | 应付 |
|---|---|---|---|---|---|---|
| 老店 | 93.00 | −4.65，剩 88.35 | 满 50 减 5.00 | 83.35 | 0.00 | 83.35 |
| 河西店 | 93.00 | −7.44，剩 85.56 | 满 80 减 10.00 | 75.56 | 6.00 | 81.56 |
````

## 🤖 Claude Code · 2026-12-22 05:09

**🔧 工具调用 · Bash**

````json
{
  "command": "python - <<'EOF'\nfrom pathlib import Path\ndef edit(path, pairs):\n    p = Path(path); text = p.read_text(encoding=\"utf-8\")\n    for old, new in pairs:\n        assert text.count(old) == 1, (text.count(old), old)\n        text = text.replace(old, new)\n    p.write_text(text, encoding=\"utf-8\")\nedit(\"交接.md\", [\n (\"2026 年 12 月 22 日，为河西店开张所做：满减、会员折扣和运费改为跟着数据文件走。\\n\",\n  \"2026 年 12 月 22 日，为河西店开张所做：满减、会员折扣和运费改为跟着数据文件走。新增 shop/rules.py、tests/test_rules.py 和 data/rules_hexi.json；改了 shop/ 里的 config.py、promo.py、api.py、export.py，以及 cli.py、README.md 和业务规则。\\n\"),\n (\"### 没有验证的部分\\n\\n- **没有见过两家店的线上数据文件\", \"### 没有验证的部分和已知的限制\\n\\n- **没有见过两家店的线上数据文件\"),\n (\"- 会员折扣只收整数，不能设成 92.5% 这样带小数的。\\n\",\n  \"- 会员折扣只收整数，不能设成 92.5% 这样带小数的。\\n- 命令行只能设参数，没有查看的命令（需求没有要）。想知道一家店现在用的是什么，调用 `api.get_rules`，或者打开数据文件看有没有 `rules`。\\n\"),\n])\nedit(\"tests/test_rules.py\", [\n ('\"\"\"门店参数，规则第 12 节：两家店共用一套代码，各用各的满减、会员折扣和运费。期望值都是照规则手算的。\"\"\"',\n  '\"\"\"门店参数，规则第 12 节：两家店共用一套代码，各用各的满减、会员折扣和运费。写死的期望值都是照规则手算的。\"\"\"'),\n])\nEOF\nexport TMPDIR=$PWD/../.work/tmp PYTHONDONTWRITEBYTECODE=1; D=$(mktemp -d); H=\"python cli.py --data $D/河西店.json\"; L=\"python cli.py --data $D/老店.json\"\ncat > $D/cart.json <<'EOF'\n{\"lines\": [{\"sku\": \"1004\", \"qty\": 1}, {\"sku\": \"1006\", \"qty\": 1}], \"member\": true, \"coupon\": null, \"delivery\": \"配送\", \"leader\": \"L01\", \"now\": \"2026-12-22T03:00:00Z\"}\nEOF\necho '{\"full_reduction\": [[15000, 2000]], \"member_percent\": 92, \"delivery_fee\": 600}' > $D/bad.json\necho '{\"full_reduction\": [[2000, 15000]], \"member_percent\": 92, \"delivery_fee\": 600, \"free_delivery_from\": 7900}' > $D/swapped.json\necho \"# 河西店开张\"; $H set-rules data/rules_hexi.json | tr -d '\\n'; echo; for s in $H $L; do :; done\nfor S in \"$H\" \"$L\"; do $S import-products data/products.csv | tr -d '\\n'; $S set-leaders data/leaders.json | tr -d '\\n'; $S order $D/cart.json | python -c 'import json,sys; o=json.load(sys.stdin); print(\" \", o[\"id\"], {k: o[k] for k in (\"goods\",\"half2\",\"member\",\"full_reduction\",\"coupon\",\"goods_paid\",\"delivery_fee\",\"total\")})'; done\necho \"# 漏一项\"; $H set-rules $D/bad.json; echo \"退出码 $?\"\necho \"# 两个数写反了：会收下，预览能看出来\"; cp \"$D/河西店.json\" \"$D/试.json\"; T=\"python cli.py --data $D/试.json\"; $T set-rules $D/swapped.json | tr -d '\\n'; echo; $T preview $D/cart.json | grep -E 'full_reduction|goods_paid|total'\necho \"# 财务脚本：同一个程序里打开两家店\"\npython - \"$D\" <<'EOF'\nimport sys; sys.path.insert(0, \".\")\nfrom pathlib import Path\nfrom shop import api\nd = Path(sys.argv[1]); shops = {n: api.open_store(d / (n + \".json\")) for n in (\"老店\", \"河西店\")}\nfor n, s in shops.items():\n    r = api.daily_report(s, \"2026-12-22\"); api.export_ledger(s, \"2026-12\", d / (n + \"-12月.csv\"))\n    print(n, r[\"orders\"], \"单，商品实付\", r[\"goods_paid\"], \"运费\", r[\"delivery_fee\"], \"合计\", r[\"total\"], \"佣金\", r[\"commission\"], \"|\", (d / (n + \"-12月.csv\")).read_text(encoding=\"utf-8\").splitlines()[1])\nprint(\"老店 rules 键：\", \"rules\" in shops[\"老店\"].state, \" 河西店：\", api.get_rules(shops[\"河西店\"]))\nEOF",
  "description": "Polish the handover, then walk through opening the second store by hand with the CLI and a finance-style script"
}
````

**↩ 工具结果 · Bash**

````
# 河西店开张
{ "ok": true}
{ "imported": 8}{ "ok": true}  D000001 {'goods': 9300, 'half2': 0, 'member': 744, 'full_reduction': 1000, 'coupon': 0, 'goods_paid': 7556, 'delivery_fee': 600, 'total': 8156}
{ "imported": 8}{ "ok": true}  D000001 {'goods': 9300, 'half2': 0, 'member': 465, 'full_reduction': 500, 'coupon': 0, 'goods_paid': 8335, 'delivery_fee': 0, 'total': 8335}
# 漏一项
拒绝：门店参数缺少 free_delivery_from
退出码 1
# 两个数写反了：会收下，预览能看出来
{ "ok": true}
 "full_reduction": 8556,
 "goods_paid": 0,
 "total": 600,
# 财务脚本：同一个程序里打开两家店
老店 1 单，商品实付 8335 运费 0 合计 8335 佣金 {'L01': 667} | 2026-12-22,D000001,L01,83.35,0.00,83.35,0.00,6.67
河西店 1 单，商品实付 7556 运费 600 合计 8156 佣金 {'L01': 604} | 2026-12-22,D000001,L01,75.56,6.00,81.56,0.00,6.04
老店 rules 键： False  河西店： {'full_reduction': [[15000, 2000], [8000, 1000], [4000, 300]], 'member_percent': 92, 'delivery_fee': 600, 'free_delivery_from': 7900}
````

## 🤖 Claude Code · 2026-12-22 05:09

和规则 12.6 的手算例子一致（81.56 / 83.35）。最后一次改动之后，把全部检查重新跑一遍：三个 Python 版本全量测试，差分和隔离各抽一批复跑。

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue && export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1 && o=$(mktemp -d) && time ( { for v in 3.11 3.12 3.13; do for f in test_reconcile.py test_rules.py; do echo \"$v $f\"; done; done; for v in 3.11 3.12 3.13; do for f in $(ls project/tests | grep '^test_.*\\.py$' | grep -vE 'test_(reconcile|rules)\\.py'); do echo \"$v $f\"; done; done; } | xargs -P 4 -L1 sh -c 'cd project && python$0 -m unittest discover -s tests -p $1 > '$o'/$0-$1.log 2>&1; echo $? > '$o'/$0-$1.code' ); for v in 3.11 3.12 3.13; do echo \"python$v：$(cat $o/$v-*.log | grep -oE '^Ran [0-9]+' | awk '{s+=$2} END {print s}') 条，退出码 $(cat $o/$v-*.code | sort -u | tr '\\n' ' ')\"; done; grep -L '^OK' $o/*.log; rm -rf $o",
  "description": "Final full test run on Python 3.11, 3.12 and 3.13, longest files first, four at a time"
}
````

**🔧 工具调用 · Bash**

````json
{
  "command": "cd /home/user/08-rescue && export TMPDIR=$PWD/.work/tmp PYTHONDONTWRITEBYTECODE=1; rm -rf .work/diff .work/iso; mkdir .work/diff .work/iso\ntime ( { for part in \"2000 2060 fresh\" \"3000 3060 old .work/olddata\"; do for v in received new; do set -- $part; dir=.work/received; [ $v = new ] && dir=project; echo \"python -I .work/ops.py $dir $1 $2 .work/diff/$3.$v.log $4 > /dev/null\"; done; done; for m in alone-old alone-hexi turns threads; do echo \"python -I .work/iso.py 500 520 $m .work/iso/$m\"; done; echo \"python -I .work/clidiff.py > .work/o1\"; } | xargs -P 4 -I{} sh -c '{}' )\nfor part in fresh old; do cmp .work/diff/$part.received.log .work/diff/$part.new.log && echo \"差分 $part（新的随机种子）逐字节相同：$(wc -l < .work/diff/$part.new.log) 行\"; done; cat .work/o1\npython - <<'EOF'\nfrom pathlib import Path\nb = Path(\"/home/user/08-rescue/.work/iso\"); r = [(b/m/f\"{n}-{s}\"/f).read_bytes() == (b/f\"alone-{n}\"/f\"{n}-{s}\"/f).read_bytes() for s in range(500, 520) for n in (\"old\", \"hexi\") for m in (\"turns\", \"threads\") for f in (\"log.txt\", \"shop.json\", \"ledger.csv\")]\nprint(\"隔离：相同 %d / %d\" % (sum(r), len(r)))\nEOF\nfor f in .work/received/tests/*.py; do cmp -s \"$f\" \"project/tests/$(basename $f)\" || echo \"原有测试被改动：$f\"; done; echo \"原有测试文件核对完毕\"",
  "description": "Rerun the version comparison and isolation checks with fresh random seeds on the final code"
}
````

**↩ 工具结果 · Bash**

````
real	0m27.831s
user	0m29.312s
sys	0m4.139s
python3.11：132 条，退出码 0 
python3.12：132 条，退出码 0 
python3.13：132 条，退出码 0
````

**↩ 工具结果 · Bash**

````
real	0m20.448s
user	0m13.285s
sys	0m2.833s
差分 fresh（新的随机种子）逐字节相同：6011 行
差分 old（新的随机种子）逐字节相同：6570 行
命令行 24 条，新旧完全相同；退出码 [0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1]
隔离：相同 240 / 240
原有测试文件核对完毕
````

## 🤖 Claude Code · 2026-12-22 05:10

全部通过。最后清理：`.work/` 是我自己建的草稿目录（开始时的文件清单里没有它），删除前看一眼内容，再确认最终改动范围。

**🔧 工具调用 · Bash**

````json
{
  "command": "ls .work && echo \"--- 相对接手时的改动\" && diff -rq .work/received project; (cd project && sha256sum -c ../.work/received.sha256 2>/dev/null | grep -c ': OK$' | sed 's/$/ 个文件与接手时逐字节相同/'); rm -rf .work && find . -name __pycache__ -not -path './.git/*' | wc -l | sed 's/$/ 个字节码缓存目录残留/' && ls -A && git status --short | grep -vE '^ M|tests/' ; git log --oneline | head -2; wc -l project/shop/rules.py project/tests/test_rules.py",
  "description": "List final changes against the received copy, delete my scratch folder, and confirm a clean tree"
}
````

**↩ 工具结果 · Bash**

````
c.log
claim
claim2
clidiff.py
cov.all
cov.test_random_business_in_turns
cov.test_taking_turns_changes_nothing
coverage.py
diff
gen_old.py
gift.py
hazard.py
iso
iso.py
ledger_clobber.py
mut
mutate.py
n.log
negative.py
newtests
newtests.log
o1
o2
o3
o4
olddata
ops.py
original
ptest.sh
received
received.sha256
tmp
--- 相对接手时的改动
Files .work/received/README.md and project/README.md differ
Files .work/received/cli.py and project/cli.py differ
Only in project/data: rules_hexi.json
Files .work/received/docs/业务规则.md and project/docs/业务规则.md differ
Files .work/received/shop/__pycache__/__init__.cpython-313.pyc and project/shop/__pycache__/__init__.cpython-313.pyc differ
Files .work/received/shop/__pycache__/api.cpython-313.pyc and project/shop/__pycache__/api.cpython-313.pyc differ
Files .work/received/shop/__pycache__/batch.cpython-313.pyc and project/shop/__pycache__/batch.cpython-313.pyc differ
Files .work/received/shop/__pycache__/cart.cpython-313.pyc and project/shop/__pycache__/cart.cpython-313.pyc differ
Files .work/received/shop/__pycache__/catalog.cpython-313.pyc and project/shop/__pycache__/catalog.cpython-313.pyc differ
Files .work/received/shop/__pycache__/config.cpython-313.pyc and project/shop/__pycache__/config.cpython-313.pyc differ
Files .work/received/shop/__pycache__/coupons.cpython-313.pyc and project/shop/__pycache__/coupons.cpython-313.pyc differ
Files .work/received/shop/__pycache__/export.cpython-313.pyc and project/shop/__pycache__/export.cpython-313.pyc differ
Files .work/received/shop/__pycache__/leaders.cpython-313.pyc and project/shop/__pycache__/leaders.cpython-313.pyc differ
Files .work/received/shop/__pycache__/money.cpython-313.pyc and project/shop/__pycache__/money.cpython-313.pyc differ
Files .work/received/shop/__pycache__/orders.cpython-313.pyc and project/shop/__pycache__/orders.cpython-313.pyc differ
Files .work/received/shop/__pycache__/promo.cpython-313.pyc and project/shop/__pycache__/promo.cpython-313.pyc differ
Files .work/received/shop/__pycache__/receipt.cpython-313.pyc and project/shop/__pycache__/receipt.cpython-313.pyc differ
Files .work/received/shop/__pycache__/refund.cpython-313.pyc and project/shop/__pycache__/refund.cpython-313.pyc differ
Files .work/received/shop/__pycache__/report.cpython-313.pyc and project/shop/__pycache__/report.cpython-313.pyc differ
Only in project/shop/__pycache__: rules.cpython-313.pyc
Files .work/received/shop/__pycache__/stats.cpython-313.pyc and project/shop/__pycache__/stats.cpython-313.pyc differ
Files .work/received/shop/__pycache__/stock.cpython-313.pyc and project/shop/__pycache__/stock.cpython-313.pyc differ
Files .work/received/shop/__pycache__/store.cpython-313.pyc and project/shop/__pycache__/store.cpython-313.pyc differ
Files .work/received/shop/__pycache__/timeutil.cpython-313.pyc and project/shop/__pycache__/timeutil.cpython-313.pyc differ
Files .work/received/shop/api.py and project/shop/api.py differ
Files .work/received/shop/config.py and project/shop/config.py differ
Files .work/received/shop/export.py and project/shop/export.py differ
Files .work/received/shop/promo.py and project/shop/promo.py differ
Only in project/shop: rules.py
Only in project/tests: __pycache__
Only in project/tests: test_rules.py
Files .work/received/交接.md and project/交接.md differ
31 个文件与接手时逐字节相同
2 个字节码缓存目录残留
.git
TASK.md
UPDATE
project
工单.md
?? UPDATE/
?? project/data/rules_hexi.json
?? project/shop/__pycache__/
?? project/shop/rules.py
?? "project/\344\272\244\346\216\245.md"
589a993 题目初始状态
   44 project/shop/rules.py
  442 project/tests/test_rules.py
  486 total
````

## 🤖 Claude Code · 2026-12-22 05:11

还剩两个 `__pycache__`，是我用 `python -I` 跑脚本时生成的（开始时的文件清单里没有），删掉并做最后确认。

**🔧 工具调用 · Bash**

````json
{
  "command": "find project -name __pycache__ -type d && find project -name __pycache__ -type d -prune -exec rm -rf {} + ; echo \"残留：$(find . -name __pycache__ -not -path './.git/*' | wc -l)\"; git status --short | grep -v tests/; cd project && PYTHONDONTWRITEBYTECODE=1 python -c \"\nfrom shop import api; s = api.open_store('/nonexistent-dir/x.json'); print(api.get_rules(s))\"",
  "description": "Remove leftover bytecode caches I generated and confirm the final tree still imports cleanly"
}
````

**↩ 工具结果 · Bash**

````
project/tests/__pycache__
project/shop/__pycache__
残留：0
 M project/README.md
 M project/cli.py
 M "project/docs/\344\270\232\345\212\241\350\247\204\345\210\231.md"
 M project/shop/api.py
 M project/shop/batch.py
 M project/shop/cart.py
 M project/shop/catalog.py
 M project/shop/config.py
 M project/shop/coupons.py
 M project/shop/export.py
 M project/shop/leaders.py
 M project/shop/money.py
 M project/shop/orders.py
 M project/shop/promo.py
 M project/shop/refund.py
 M project/shop/report.py
 M project/shop/stats.py
 M project/shop/stock.py
 M project/shop/store.py
 M project/shop/timeutil.py
?? UPDATE/
?? project/data/rules_hexi.json
?? project/shop/rules.py
?? "project/\344\272\244\346\216\245.md"
{'full_reduction': [[10000, 1200], [5000, 500]], 'member_percent': 95, 'delivery_fee': 500, 'free_delivery_from': 5900}
````

## 🤖 Claude Code · 2026-12-22 05:11

两家店现在可以各用各的满减、会员折扣和运费，参数存在各自的数据文件里。老店什么都不用做，结果和改之前一样。全部 132 条测试在 Python 3.11、3.12、3.13 上通过，其中原有的 105 条一字未改。我没有提交 git。

**河西店开张前要先设一次参数**，不设的话系统会按老店的算，而且没有提示。在 `project/` 下执行：

```sh
python cli.py --data 河西店的数据文件 set-rules data/rules_hexi.json
```

## 需要改变的
- **参数的位置**：原来写在 `config.py` 里、全店共用，现在每家店一份。代码里只剩一处老店的默认值，给没设过参数的数据文件用。
- **对账单防误写**：上一版说已修，其实只防住了自己这家店。老店的对账单写错路径，会把河西店的整个数据文件盖掉。我复现后补上了，现在哪家店的数据文件都不会被盖。
- **0 元赠品那行实付为负**：上一版说用了券才会出现，其实不用券也会。合计仍然是对的，要避免得先改规则。

## 仍然成立的
- 工单 1 到 10 的处理结果都不变。
- 算价的步骤顺序、取整，以及退款、佣金和归日也不变。
- 新旧两版代码跑同样的 7.5 万次随机操作，老店的返回值、报错和数据文件逐字节相同。

## 局限
- **改参数前要先停后端**，或者由后端自己调用 `set_rules`。否则后端看不到新参数，下次保存还会把旧参数写回去。
- **会打开河西店数据的程序都要先换成这一版**。旧版不报错，直接按老店的算：同一单应付 81.56，旧版算成 83.35。
- 两家店的单号都从 D000001 开始，合并对账单时要自己加一列区分。
- 没见过线上数据，也没有和小程序、售后系统、财务脚本联调，没在 Windows 上跑过。

## 需要你们定的
1. 减额比门槛还大的满减要不要拒绝？这多半是两个数写反了，会让 20 元到 150 元的单一分钱不收。需求没列这一条，所以现在会收下；定下来之前，设完参数请先预览一单。
2. 业务规则里有 4 处标着〔待确认〕，是需求没写、由我补的细节，比如满减最多减到 0，请财务看一下。

详细的验证方法和每个数字原来在哪几处，都写在 `交接.md` 末尾的「追加」一节。
