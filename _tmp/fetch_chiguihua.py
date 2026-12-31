# -*- coding: utf-8 -*-
import re, sys, html, urllib.request

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    raw = urllib.request.urlopen(req, timeout=30).read()
    for enc in ("utf-8", "gbk", "gb18030"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", "ignore")

def extract(page_html):
    m = re.search(r'<div[^>]*id="content"[^>]*>(.*?)</div>', page_html, re.S)
    if not m:
        raise SystemExit("no content div")
    s = m.group(1)
    s = re.sub(r'<script.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<a [^>]*>.*?</a>', '', s, flags=re.S)
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</p>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = s.replace('\u3000', ' ').replace('\xa0', ' ')
    lines = [ln.strip() for ln in s.splitlines()]
    return [ln for ln in lines if ln]

out = []
for u in ("https://www.diancang.xyz/wenxueyishu/chiguihua/156794.html",
          "https://www.diancang.xyz/wenxueyishu/chiguihua/156795.html"):
    out.extend(extract(fetch(u)))

dst = r"F:\Daodao\创作学习\原文\迟桂花_20261231.txt"
with open(dst, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out) + "\n")

text = "\n".join(out)
han = len(re.findall(r"[\u4e00-\u9fa5]", text))
print("lines=%d han=%d chars=%d" % (len(out), han, len(text)))
print("head:", out[0][:40])
print("tail:", out[-1][:60])
