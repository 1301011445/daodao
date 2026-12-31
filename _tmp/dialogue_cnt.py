# -*- coding: utf-8 -*-
import io, re
t = io.open(r"F:\Daodao\小说\练笔\2026-12-31_晚桂.md", encoding="utf-8").read()
ds = re.findall(r"[\u201c\"]([^\u201d\"]{1,60})[\u201d\"]", t)
mx = max(ds, key=lambda x: len(re.findall(r"[\u4e00-\u9fa5]", x)))
print(len(ds), "max_hz=", len(re.findall(r"[\u4e00-\u9fa5]", mx)), mx)
print(sorted([(len(re.findall(r"[\u4e00-\u9fa5]", x)), x) for x in ds], reverse=True)[:5])
