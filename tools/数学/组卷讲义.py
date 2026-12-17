# -*- coding: utf-8 -*-
import re, os, html, json, io

SRC = r'F:\Daodao\数学台账.md'
OUT = r'F:\Daodao\赚钱\产品01_初中数学高频考点30练'
os.makedirs(OUT, exist_ok=True)
s = open(SRC, encoding='utf-8').read()
blocks = re.split(r'^### ', s, flags=re.M)[1:]
items = {}
order = []
for b in blocks:
    lines = b.splitlines()
    title = lines[0].strip()
    m = re.match(r'^(M-\d+-\d+)\s*·\s*([^·]+?)\s*·', title)
    if not m: continue
    mid, kp = m.group(1), m.group(2).strip()
    def field(name):
        mm = re.search(r'\*\*' + name + r'\*\*：(.+?)(?=\n\n|\Z)', b, re.S)
        return mm.group(1).strip() if mm else ''
    it = {'id': mid, 'kp': kp, 'domain': field('领域'), 'problem': field('题目'), 'answer': field('答案'),
          'solution': field('解法'), 'trap': field('易错点'), 'check': field('校验')}
    if not it['problem'] or not it['answer']: continue
    if kp not in items:
        items[kp] = it; order.append(kp)

# 取前 30 个不同考点（按台账首次出现顺序）
picked = [items[k] for k in order[:30]]
print('unique kp =', len(order), 'picked =', len(picked))

def esc(x):
    x = html.escape(x)
    x = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', x)
    return x.replace('\n', '<br>')

def sol_lines(x):
    out = []
    for ln in x.splitlines():
        ln = ln.strip()
        if not ln: continue
        ln = re.sub(r'^\d+[.、]\s*', '', ln)
        out.append('<li>' + esc(ln) + '</li>')
    return '<ol>' + ''.join(out) + '</ol>'

qs = []
for i, it in enumerate(picked, 1):
    qs.append(f'''<div class="q"><div class="qh"><span class="no">第 {i} 题</span><span class="kp">{esc(it["domain"].split("｜")[0])} · {esc(it["kp"])}</span></div><div class="body">{esc(it["problem"])}</div></div>''')
ans = []
for i, it in enumerate(picked, 1):
    ans.append(f'''<div class="a"><div class="ah"><span class="no">第 {i} 题</span><span class="kp">{esc(it["kp"])}</span> <span class="ans">答案：{esc(it["answer"])}</span></div>{sol_lines(it["solution"])}<div class="trap"><b>易错点</b>：{esc(it["trap"])}</div><div class="chk">校验：{esc(it["check"])}</div></div>''')

html_doc = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>初中数学高频易错考点 30 练</title>
<style>
@page {{ size: A4; margin: 16mm 15mm 16mm 15mm; }}
body {{ font-family: "Microsoft YaHei", "SimSun", sans-serif; color: #1c1c1c; font-size: 11.5pt; line-height: 1.75; }}
.cover {{ height: 250mm; display: flex; flex-direction: column; justify-content: center; text-align: center; page-break-after: always; }}
.cover h1 {{ font-size: 30pt; letter-spacing: 2px; margin: 0 0 10mm 0; color: #143a66; }}
.cover .sub {{ font-size: 14pt; color: #444; margin-bottom: 6mm; }}
.cover .tag {{ display: inline-block; margin: 3mm auto; padding: 2mm 6mm; border: 1px solid #143a66; color: #143a66; border-radius: 4px; font-size: 11pt; }}
.cover .meta {{ margin-top: 30mm; color: #777; font-size: 10pt; }}
h2 {{ font-size: 15pt; color: #143a66; border-left: 6px solid #143a66; padding-left: 8px; margin: 8mm 0 4mm 0; page-break-after: avoid; }}
.q {{ page-break-inside: avoid; margin-bottom: 5mm; }}
.qh, .ah {{ font-size: 10pt; color: #143a66; margin-bottom: 1mm; }}
.no {{ font-weight: bold; margin-right: 6px; }}
.kp {{ color: #555; }}
.body {{ padding: 2mm 3mm; background: #f6f8fb; border-radius: 3px; }}
.a {{ page-break-inside: avoid; margin-bottom: 4mm; border-bottom: 1px dashed #ccc; padding-bottom: 3mm; }}
.ans {{ color: #a33; font-weight: bold; margin-left: 8px; }}
.a ol {{ margin: 1mm 0 1mm 0; padding-left: 7mm; }}
.trap {{ font-size: 10pt; color: #7a4b00; }}
.chk {{ font-size: 9pt; color: #888; }}
.note {{ font-size: 10pt; color: #555; background: #fff8e6; padding: 3mm; border-radius: 3px; }}
</style></head><body>
<div class="cover"><h1>初中数学高频易错考点 30 练</h1><div class="sub">每日 10 分钟 · 一题一考点 · 附详细解答与易错点</div>
<div><span class="tag">30 个高频考点</span> <span class="tag">全部附解析</span> <span class="tag">参数复算校验</span></div>
<div class="meta">道 · 数学教研 ｜ 2026-12-17 第 1 版</div></div>
<h2>使用说明</h2>
<div class="note">先做题，再对答案。建议每天 2–3 题，做完在错题旁标出「易错点」对应的那一步。全部题目均经参数独立复算校验。</div>
<h2>题目</h2>
{''.join(qs)}
<h2>答案与解析</h2>
{''.join(ans)}
</body></html>'''
open(os.path.join(OUT, '初中数学高频考点30练.html'), 'w', encoding='utf-8').write(html_doc)
json.dump(picked, open(os.path.join(OUT, '_选题.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('HTML_OK', len(html_doc))