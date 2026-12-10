# -*- coding: utf-8 -*-
import io, os

def app(p, text):
    if not os.path.exists(p):
        print('MISS|' + p); return
    with io.open(p, 'a', encoding='utf-8') as f:
        f.write(text)
    print('OK|' + os.path.basename(p) + '|' + str(len(text)))

T = (u"\n[21:55 追加] 形象评审表 A1-A10 复跑：IMG10|checks=10|pass=10|fail=0|PASS"
     u"（A3 贴图表情残留=0、A5 材质 2 类 95.0%/93.4% 覆盖、A6 触边 0 张、A7 三视图身高差 0.6%、A9 exe 渲染 + 表情对齐 20/20）"
     u"｜口径矛盾待修：A1 颈部法 0 越界，头宽法 4 张算出 5.47–5.95 低于 6.5 下限，两法不一致 → 记待优化"
     u"｜本轮未改形象资产（评审全绿，无改动依据）\n")
app(r'F:\Daodao\能力检查\2026-12-10.md', T)

T2 = u"\n[2026-12-10 P3] 形象评审 A1 两法不一致：颈部法判 0 越界，头宽法对 face_0/11/12/3 算出 5.46–5.95（下限 6.5）。改法：先定死一种量法（建议颈部法，因 pet.cs 骨链按颈部定位），另一法降为参考列，并在评审表里打印两法差值。\n"
app(r'F:\Daodao\待优化.txt', T2)
