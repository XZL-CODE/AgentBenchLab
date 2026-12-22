"""商品表，规则第 2 节。"""
from support import HEAD, RuleCase, api


class ImportTests(RuleCase):
    def load(self, content):
        return api.import_products(self.store, self.table(content))

    def refused(self, content, *lines):
        """整个文件拒绝，原因里写明这几行的行号。"""
        reason = self.rejected(api.import_products, self.table(content))
        for line in lines:
            self.assertIn("第 %d 行" % line, reason)
        return reason

    def test_every_price_converts_exactly(self):
        """2.3：0.00 到 99.99 的每个价格都要精确换成分，19.99 就是 1999。"""
        self.load(HEAD + "".join("%d,商品,%d.%02d,1,0\n" % (50000 + fen, fen // 100, fen % 100) for fen in range(10000)))
        self.assertEqual([api.get_product(self.store, str(50000 + fen))["price"] for fen in range(10000)],
                         list(range(10000)))

    def test_short_price_forms(self):
        """2.2：最多两位小数，不足两位也是合规的（守护）。"""
        self.products("2001,甲,12,1,0", "2002,乙,12.8,1,0", "2003,丙,0,1,0", "2004,丁,0.3,1,0")
        self.assertEqual([api.get_product(self.store, s)["price"] for s in ("2001", "2002", "2003", "2004")],
                         [1200, 1280, 0, 30])

    def test_bom_and_missing_last_newline(self):
        """2.1：开头带 BOM、最后一行没有换行符，都要正常读入，最后一行不能丢。"""
        for content in (HEAD + "2001,甲,1.00,7,0", "\ufeff" + HEAD + "2001,甲,1.00,7,0\n",
                        ("\ufeff" + HEAD + "2001,甲,1.00,7,0").replace("\n", "\r\n")):
            with self.subTest(content=content):
                self.setUp()
                self.assertEqual(self.load(content), 1)
                self.assertEqual(api.get_stock(self.store, "2001"), 7)

    def test_blank_lines_and_spaces(self):
        """2.1：完全空白的行忽略，各字段首尾的空白忽略（守护）。表格软件把空行导成一串逗号，也算空白。"""
        n = self.load("sku, name ,price,stock,half2\n\n 2001 ,\t苹果 , 1.50 , 7 , 1 \n   \n,,,,\n2002,梨,2.00,8,0\n\n")
        self.assertEqual(n, 2)
        self.assertEqual(api.get_product(self.store, "2001"),
                         {"sku": "2001", "name": "苹果", "price": 150, "stock": 7, "half2": True})

    def test_quoted_fields(self):
        """2.1：表格软件会给带逗号、引号、换行的名称加引号，要还原成原来的名称。"""
        self.load(HEAD + '2001,"牛奶, 12 盒",1.00,7,0\n2002,"15"" 披萨",2.00,8,0\n"2003","上\n下","3.00","9","1"\n')
        self.assertEqual([api.get_product(self.store, s)["name"] for s in ("2001", "2002", "2003")],
                         ["牛奶, 12 盒", '15" 披萨', "上\n下"])
        self.assertEqual(api.get_product(self.store, "2003")["price"], 300)

    def test_any_bad_row_rejects_the_whole_file(self):
        """2.2、2.4：有一行不合规，一个商品都不导入，原因里写明行号。空白行也占行号。"""
        for row in ("2009,,1.00,1,0", "2009,  ,1.00,1,0", ",甲,1.00,1,0", "A009,甲,1.00,1,0", "20 09,甲,1.00,1,0",
                    "２００９,甲,1.00,1,0", "2009,甲,,1,0", "2009,甲,abc,1,0", "2009,甲,1.005,1,0", "2009,甲,-1.00,1,0",
                    "2009,甲,1e2,1,0", "2009,甲,nan,1,0", "2009,甲,inf,1,0", "2009,甲,￥1,1,0", "2009,甲,1.00,-1,0",
                    "2009,甲,1.00,1.5,0", "2009,甲,1.00,,0", "2009,甲,1.00,1,2", "2009,甲,1.00,1,", "2009,甲,1.00,1,是",
                    "2009,甲,1.00,1", "2009", "2009,甲,乙,1.00,1,0", "2009,甲,1.00,1,0,多一列"):
            with self.subTest(row=row):
                self.refused(HEAD + "2001,好的,1.00,1,0\n\n" + row + "\n2002,也是好的,1.00,1,0\n", 4)

    def test_quote_that_never_closes(self):
        """2.4：引号没配对时，后面的行会被吞进同一个字段。不能悄悄少导商品，要拒绝并指出从哪一行开始。"""
        rows = "2002,乙,1.00,1,0\n"
        self.refused(HEAD + rows + '2001,"甲,1.00,1,0\n' + "2003,丙,1.00,1,0\n", 3)
        self.refused(HEAD + rows + '2001,"甲,1.00,1,0\n' + "2003,丙,1.00,1,0\n" * 10000, 3)

    def test_every_bad_row_is_listed(self):
        """2.4：有几行错就写几个行号，店员能一次改完。"""
        reason = self.refused(HEAD + "2001,甲,x,1,0\n2002,乙,1.00,1,0\n2003,丙,1.00,1,9\n", 2, 4)
        self.assertNotIn("第 3 行", reason)

    def test_duplicate_sku_in_one_file(self):
        """2.2：编码是商品的唯一编码，同一张表里出现两次，不知道该信哪一行，拒绝。"""
        self.refused(HEAD + "2001,甲,1.00,1,0\n2002,乙,1.00,1,0\n2001,甲,2.00,1,0\n", 4)

    def test_wrong_header(self):
        """2.1、2.4：首行必须是表头，表头是第 1 行。"""
        for content in ("", "\n\n", "sku,name,price,stock\n2001,甲,1.00,1\n", "2001,甲,1.00,1,0\n"):
            with self.subTest(content=content):
                self.refused(content, 1)

    def test_not_utf8(self):
        """2.1、2.4：不是 UTF-8 的文件拒绝，写明从哪一行开始读不懂。"""
        self.refused((HEAD + "2001,A,1.00,1,0\n").encode() + "2002,苹果,1.00,1,0\n".encode("gbk"), 3)

    def test_update_replaces_the_row_and_keeps_the_rest(self):
        """2.5：表里有的整条更新，没有的保持不变（守护）。"""
        eggs = api.get_product(self.store, "1001")
        self.assertEqual(self.products("1002,排骨,18.00,3,1", "2001,新品,1.00,2,0"), 2)
        self.assertEqual(api.get_product(self.store, "1002"),
                         {"sku": "1002", "name": "排骨", "price": 1800, "stock": 3, "half2": True})
        self.assertEqual(api.get_product(self.store, "1001"), eggs)
        self.assertEqual(len(api.list_products(self.store)), 9)

    def test_column_order_follows_the_header(self):
        """列的顺序以表头为准（守护，修之前就支持）。"""
        self.load("name,half2,sku,stock,price\n甲,1,2001,7,1.25\n")
        self.assertEqual(api.get_product(self.store, "2001"),
                         {"sku": "2001", "name": "甲", "price": 125, "stock": 7, "half2": True})
