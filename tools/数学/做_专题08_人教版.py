# -*- coding: utf-8 -*-
"""产品08：初三数学·中考专题分类30题（人教版）
1) 把 专题_初三30题.json 的「ver」逐题改标人教版章节（题目/答案/解析原样复用，30 题已复算校验）；
2) 复用 生成_专题05_06.py 的排版，产出 PDF + 4 张 1080 商品图到 产品08 目录。"""
import io, os, json, copy, importlib.util

BASE = r'F:\Daodao\tools\数学'
ROOT = r'F:\Daodao\赚钱'
SRC = os.path.join(BASE, '专题_初三30题.json')
DST = os.path.join(BASE, '专题_初三30题_人教版.json')

# 逐题：人教版对应章节（1~30 与题库顺序一致）
PEP_VER = (
    ['人教版 九年级上册 第二十一章 一元二次方程'] * 5
    + ['人教版 九年级上册 第二十二章 二次函数'] * 5
    + ['人教版 九年级下册 第二十六章 反比例函数'] * 5
    + ['人教版 八年级下册 第十八章 特殊的平行四边形；九年级下册 第二十七章 相似'] * 5
    + ['人教版 九年级上册 第二十四章 圆'] * 5
    + ['人教版 九年级下册 第二十八章 锐角三角函数；九年级上册 第二十五章 概率初步'] * 5
)

def make_json():
    items = json.load(io.open(SRC, encoding='utf-8'))
    assert len(items) == 30 and len(PEP_VER) == 30
    out = []
    for i, it in enumerate(items):
        n = copy.deepcopy(it)
        n['ver'] = PEP_VER[i]
        # 专题六 用北师叫法「直角三角形的边角关系与概率」，人教版叫「锐角三角函数与概率」
        n['domain'] = n['domain'].replace('专题六 直角三角形的边角关系与概率', '专题六 锐角三角函数与概率')
        out.append(n)
    io.open(DST, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
    doms = []
    for it in out:
        if it['domain'] not in doms: doms.append(it['domain'])
    print('JSON_OK', DST, 'doms=', doms)

def build_pdf():
    spec = importlib.util.spec_from_file_location('gen0506', os.path.join(BASE, '生成_专题05_06.py'))
    g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    g.CFG['p08'] = dict(
        json='专题_初三30题_人教版.json',
        out=os.path.join(ROOT, '产品08_初三数学中考专题分类30题_人教版'),
        pdf='初三数学中考专题分类30题_人教版.pdf',
        head='初三数学 · 中考专题分类 30 题（人教版）',
        c1='初三数学', c2='中考专题分类', c3='30 题',
        sub='按人教版九年级（上册+下册）章节分类 · 六大专题',
        sub2='附详细解答步骤 · 易错点 · 参数复算校验',
        sub3='文末附「易错点速查表」，考前 10 分钟过一遍',
        tags=['电子版 PDF', '可打印 · A4', '30 道 · 全部附解析'],
        foot1='人教版 · 九年级（含八下18章）· 中考复习 / 专题布置', foot2='第 8 辑 · 2026-12',
        note='本卷 30 题按人教版九年级（上册+下册）章节分为六大专题（一元二次方程、二次函数、反比例函数、特殊平行四边形与图形的相似、圆、锐角三角函数与概率），每个专题 5 题；其中「特殊的平行四边形」在人教版八年级下册第 18 章，已逐题标注。适合初三总复习按专题布置作业：每天一个专题，做完对答案；解析末尾的「易错点」就是丢分点，最后可用文末的「易错点速查表」再过一遍。全部题目均经独立复算校验。',
        cover_note='人教版 · 初三总复习',
    )
    g.build('p08')

if __name__ == '__main__':
    make_json()
    build_pdf()