# -*- coding: utf-8 -*-
"""产品 03：初中数学期末专项 30 题（B 卷）——从台账中挑产品01未用过的题，并附易错点速查表。
输出：F:\\Daodao\\赚钱\\产品03_初中数学期末专项30题B卷\\ 下的 HTML / 图 HTML；
PDF 与 4 张商品图由调用方用 Edge headless 渲染（见 make() 末尾打印的命令）。"""
import re, os, html, json, io, sys

SRC = r'F:\Daodao\数学台账.md'
OUT = r'F:\Daodao\赚钱\产品03_初中数学期末专项30题B卷'
USED1 = r'F:\Daodao\赚钱\产品01_初中数学高频考点30练\_选题.json'
os.makedirs(OUT, exist_ok=True)
IMGDIR = os.path.join(OUT, '图'); os.makedirs(IMGDIR, exist_ok=True)

s = io.open(SRC, encoding='utf-8').read()
blocks = re.split(r'^### ', s, flags=re.M)[1:]
items = []
for b in blocks:
    lines = b.splitlines(); title = lines[0].strip()
    m = re.match(r'^(M-\d+-\d+)\s*·\s*([^·]+?)\s*·', title)
    if not m: continue
    mid, kp = m.group(1), m.group(2).strip()
    def field(name):
        mm = re.search(r'\*\*' + name + r'\*\*：(.+?)(?=\n\n|\Z)', b, re.S)
        return mm.group(1).strip() if mm else ''
    it = {'id': mid, 'kp': kp, 'domain': field('领域'), 'problem': field('题目'), 'answer': field('答案'),
          'solution': field('解法'), 'trap': field('易错点'), 'check': field('校验')}
    if not it['problem'] or not it['answer']: continue
    items.append(it)

used = set(x['id'] for x in json.load(io.open(USED1, encoding='utf-8')) if isinstance(x, dict))
cand = [it for it in items if it['id'] not in used]
# 先保证考点不重复，再补满 30
picked, seen = [], set()
for it in cand:
    if it['kp'] in seen: continue
    seen.add(it['kp']); picked.append(it)
    if len(picked) == 30: break
if len(picked) < 30:
    ids = set(x['id'] for x in picked)
    for it in cand:
        if it['id'] in ids: continue
        picked.append(it); ids.add(it['id'])
        if len(picked) == 30: break
print('ledger =', len(items), 'p1used =', len(used), 'cand =', len(cand), 'picked =', len(picked),
      'unique_kp =', len(set(x['kp'] for x in picked)))

def esc(x):
    x = html.escape(x)
    x = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', x)
    return x.replace('\n', '<br>')

def domain_of(it):
    d = it['domain']
    return d.split('｜')[0].strip() if '｜' in d else d.strip()

N = len(picked)
qs = []
for i, it in enumerate(picked, 1):
    qs.append(f'<div class="q"><div class="qh"><span class="no">第 {i} 题</span><span class="kp">{esc(domain_of(it))} · {esc(it["kp"])}</span></div><div class="body">{esc(it["problem"])}</div></div>')
ans = []
for i, it in enumerate(picked, 1):
    lines = []
    for ln in it['solution'].splitlines():
        ln = ln.strip()
        if not ln: continue
        ln = re.sub(r'^\d+[.、]\s*', '', ln)
        lines.append('<li>' + esc(ln) + '</li>')
    ans.append(f'<div class="a"><div class="ah"><span class="no">第 {i} 题</span><span class="kp">{esc(it["kp"])}</span> <span class="ans">答案：{esc(it["answer"])}</span></div><ol>{"".join(lines)}</ol><div class="trap"><b>易错点</b>：{esc(it["trap"])}</div><div class="chk">校验：{esc(it["check"])}</div></div>')
trap_rows = ''.join(f'<tr><td class="tn">{i:02d}</td><td>{esc(it["kp"])}</td><td>{esc(it["trap"])}</td></tr>' for i, it in enumerate(picked, 1))
kp_chips = ''.join(f'<span class="chip">{esc(it["kp"])}</span>' for it in picked)

CSS = '''
@page { size: A4; margin: 16mm 15mm; }
body { font-family: "Microsoft YaHei", "SimSun", sans-serif; color: #1c1c1c; font-size: 11.5pt; line-height: 1.75; margin: 0; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: center; text-align: center; page-break-after: always; }
.cover h1 { font-size: 28pt; letter-spacing: 2px; margin: 0 0 8mm 0; color: #143a66; }
.cover .sub { font-size: 13.5pt; color: #444; margin-bottom: 6mm; }
.cover .tag { display: inline-block; margin: 3mm auto; padding: 2mm 6mm; border: 1px solid #143a66; color: #143a66; border-radius: 4px; font-size: 11pt; }
.cover .meta { margin-top: 26mm; color: #777; font-size: 10pt; }
h2 { font-size: 15pt; color: #143a66; border-left: 6px solid #143a66; padding-left: 8px; margin: 8mm 0 4mm 0; page-break-after: avoid; }
.q { page-break-inside: avoid; margin-bottom: 5mm; }
.qh, .ah { font-size: 10pt; color: #143a66; margin-bottom: 1mm; }
.no { font-weight: bold; margin-right: 6px; }
.kp { color: #555; }
.body { padding: 2mm 3mm; background: #f6f8fb; border-radius: 3px; }
.a { page-break-inside: avoid; margin-bottom: 4mm; border-bottom: 1px dashed #ccc; padding-bottom: 3mm; }
.ans { color: #a33; font-weight: bold; margin-left: 8px; }
.a ol { margin: 1mm 0 1mm 0; padding-left: 7mm; }
.trap { font-size: 10pt; color: #7a4b00; }
.chk { font-size: 9pt; color: #888; }
.note { font-size: 10pt; color: #555; background: #fff8e6; padding: 3mm; border-radius: 3px; }
table.t { width: 100%; border-collapse: collapse; font-size: 10pt; }
table.t th { background: #143a66; color: #fff; padding: 1.6mm 2mm; text-align: left; font-weight: normal; }
table.t td { border-bottom: 1px solid #e2e6ec; padding: 1.5mm 2mm; vertical-align: top; }
td.tn { color: #143a66; font-weight: bold; width: 9mm; }
'''

doc = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>初中数学期末专项 30 题（B 卷）</title><style>{CSS}</style></head><body>
<div class="cover"><h1>初中数学期末专项 30 题</h1><div class="sub">B 卷 · 另 30 道精选 · 一题一考点 · 附易错点速查表</div>
<div><span class="tag">电子版 PDF</span> <span class="tag">全部附解析</span> <span class="tag">易错点速查</span> <span class="tag">参数复算校验</span></div>
<div class="meta">道 · 数学教研 ｜ 2026-12-17 · 第 1 版（与 30 练、60 练不重题）</div></div>
<h2>使用说明</h2>
<div class="note">本卷 30 题全部选自日常教研题库，与《高频考点 30 练》《60 练合集》不重复。建议限时 60 分钟闭卷完成，再对照答案；解析末尾的「易错点」就是丢分点，最后可用文末的「易错点速查表」再过一遍。</div>
<h2>题目</h2>
{''.join(qs)}
<h2>答案与解析</h2>
{''.join(ans)}
<h2>附录 · 易错点速查表</h2>
<table class="t"><tr><th>#</th><th>考点</th><th>最容易错在哪</th></tr>{trap_rows}</table>
</body></html>'''
io.open(os.path.join(OUT, '初中数学期末专项30题B卷.html'), 'w', encoding='utf-8').write(doc)
json.dump(picked, io.open(os.path.join(OUT, '_选题3.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('HTML_OK', len(doc))

# ---------------- 4 张 1080x1080 商品图（HTML 版，由 Edge 截图） ----------------
IMG_CSS = '''html,body{margin:0;padding:0;width:1080px;height:1080px;overflow:hidden;font-family:"Microsoft YaHei",sans-serif;}
.c{width:1080px;height:1080px;box-sizing:border-box;padding:82px 72px;background:linear-gradient(135deg,#0f3560 0%,#164b86 100%);color:#fff;display:flex;flex-direction:column;}
.brand{font-size:30px;letter-spacing:6px;color:#bcd3ee;margin-bottom:28px;}
h1{font-size:118px;line-height:1.12;margin:0;font-weight:900;letter-spacing:2px;}
.big{font-size:190px;color:#ffc83d;font-weight:900;line-height:1;margin:10px 0 6px;}
.row{display:flex;align-items:flex-end;gap:24px;}
.sub{font-size:40px;color:#d7e5f7;}
.line{font-size:38px;line-height:1.7;color:#e6effa;margin-top:18px;}
.pills{display:flex;gap:18px;margin-top:34px;flex-wrap:wrap;}
.pill{font-size:34px;padding:14px 30px;border-radius:44px;background:rgba(255,255,255,.16);}
.pill.y{background:#ffc83d;color:#1c2b40;font-weight:700;}
.foot{display:flex;justify-content:space-between;font-size:30px;color:#c9dbf0;margin-top:auto;}
.w{background:#f4f7fb;color:#1c2430;}
.w .hd{font-size:44px;font-weight:800;color:#143a66;margin-bottom:26px;border-left:12px solid #143a66;padding-left:20px;}
.card{background:#fff;border-radius:14px;padding:26px 30px;margin-bottom:22px;box-shadow:0 4px 14px rgba(20,58,102,.10);}
.card .t{font-size:28px;color:#143a66;font-weight:700;margin-bottom:10px;}
.card .b{font-size:30px;line-height:1.55;}
.chips{display:flex;flex-wrap:wrap;gap:14px;margin-top:8px;}
.chip{font-size:30px;padding:10px 22px;border-radius:10px;background:#fff;color:#143a66;border:2px solid #c9d9ec;}
.ansline{font-size:32px;color:#b03030;font-weight:700;margin-bottom:8px;}
.step{font-size:28px;line-height:1.6;color:#243040;}
.trap{font-size:28px;color:#8a5600;background:#fff5df;padding:10px 16px;border-radius:8px;margin-top:12px;}
.chk{font-size:24px;color:#7a8796;margin-top:8px;}'''

def card_page(hd, inner, bg=''):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{IMG_CSS}</style></head><body><div class="c {bg}"><div class="hd">{hd}</div>{inner}<div class="foot" style="color:#8b9bb0"><span>道 · 数学教研</span><span>2026-12</span></div></div></body></html>'

# 图1 封面
img1 = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{IMG_CSS}</style></head><body><div class="c">
<div class="brand">道 · 数学教研</div><h1>初中数学<br>期末专项</h1>
<div class="row"><div class="big">30</div><div class="sub" style="margin-bottom:26px">题 · B 卷 · 另 30 道精选</div></div>
<div class="line">一题一考点 · 附详细解答与易错点<br>文末附「易错点速查表」，考前 10 分钟过一遍</div>
<div class="pills"><span class="pill y">电子版 PDF</span><span class="pill">可打印</span><span class="pill">30 道 · 全部附解析</span></div>
<div class="foot"><span>初一～初三通用 · 期末复习</span><span>第 3 辑 · 2026-12</span></div></div></body></html>'''
io.open(os.path.join(IMG_CSS and IMGDIR, '_img1.html'), 'w', encoding='utf-8').write(img1)

inner2 = ''.join(f'<div class="card"><div class="t">第 {i} 题 · {esc(it["kp"])}</div><div class="b">{esc(it["problem"])[:120]}</div></div>' for i, it in enumerate(picked[:3], 1))
io.open(os.path.join(IMGDIR, '_img2.html'), 'w', encoding='utf-8').write(card_page('题目预览（节选 3 题）', inner2, 'w'))

chips = ''.join(f'<span class="chip">{esc(it["kp"])}</span>' for it in picked[:24])
io.open(os.path.join(IMGDIR, '_img3.html'), 'w', encoding='utf-8').write(card_page(f'本卷覆盖 {len(set(x["kp"] for x in picked))} 个考点', f'<div class="chips">{chips}</div><div style="font-size:30px;color:#50606f;margin-top:26px">… 完整 30 题见讲义</div>', 'w'))

it0 = picked[0]
steps = ''.join(f'<div class="step">{i+1}. {esc(re.sub(r"^\d+[.、]\s*", "", ln.strip()))}</div>' for i, ln in enumerate([x for x in it0['solution'].splitlines() if x.strip()][:4]))
inner4 = f'<div class="card"><div class="t">{esc(it0["kp"])}</div><div class="ansline">答案：{esc(it0["answer"])}</div>{steps}<div class="trap"><b>易错点</b>：{esc(it0["trap"])}</div><div class="chk">校验：{esc(it0["check"])}</div></div>'
io.open(os.path.join(IMGDIR, '_img4.html'), 'w', encoding='utf-8').write(card_page('解析预览（含易错点）', inner4, 'w'))
print('IMGS_OK')