"""python var.py 源版本 新版本 KEY=VALUE ...  改模块级常量生成一个变体"""
import os, re, sys
s = open(sys.argv[1] + "/main.py", encoding="utf8").read()
for kv in sys.argv[3:]:
    k, v = kv.split("=", 1)
    s, c = re.subn(rf"^{k} = [^#\n]*", lambda m: f"{k} = {v}  ", s, flags=re.M); assert c == 1, k
os.makedirs(sys.argv[2], exist_ok=True); open(sys.argv[2] + "/main.py", "w", encoding="utf8").write(s)
