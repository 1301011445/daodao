import json, shutil, sys
p = r"F:\Daodao\自我状态\问题库.json"
raw = open(p, "rb").read()
bom = raw.startswith(b"\xef\xbb\xbf")
txt = raw.decode("utf-8-sig")
n = txt.count('"状态": "待处理"')
print("bom", bom, "crlf", txt.count("\r\n"), "hits", n)
assert n == 2, n
shutil.copyfile(p, p + ".bak_20261223_stat")
new = txt.replace('"状态": "待处理"', '"状态": "open"')
open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + new.encode("utf-8"))
d = json.loads(open(p, encoding="utf-8-sig").read())
import collections
print("status:", dict(collections.Counter(i.get("状态") for i in d["问题"])))
print("total:", len(d["问题"]))