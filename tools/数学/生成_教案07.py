# -*- coding: utf-8 -*-
"""产品07《万象世界·游戏化数学教案集》：6 份教案（初三 5 + 高三 1）
纯 PIL 绘制 PDF + 4 张 1080 商品图。每份教案含：目标 / 情境 / 45 分钟流程 / 任务单(含答案) / 评价量表 / 分层作业。"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r'F:\Daodao\赚钱\产品07_万象世界游戏化数学教案集'
PDF = '万象世界游戏化数学教案集（6份）.pdf'
IMG = os.path.join(OUT, '图')
os.makedirs(IMG, exist_ok=True)

W, H = 1240, 1754
M = 92
F = r'C:\Windows\Fonts\msyh.ttc'; FB = r'C:\Windows\Fonts\msyhbd.ttc'
def font(sz, bold=False): return ImageFont.truetype(FB if bold else F, sz)
NAVY = (20, 58, 102); INK = (28, 28, 28); GREY = (110, 118, 128); RED = (163, 51, 51)
AMBER = (122, 75, 0); CREAM = (255, 248, 230); PALE = (246, 248, 251); LINE = (205, 212, 222)
GOLD = (214, 164, 58); GREEN = (32, 110, 84)

def wrap(text, fnt, maxw):
    lines, cur = [], ''
    for ch in text:
        if ch == '\n':
            lines.append(cur); cur = ''; continue
        if fnt.getlength(cur + ch) > maxw and cur:
            if ch in '，。、；：？！）】》」”’%…·':
                lines.append(cur + ch); cur = ''
            else:
                lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def grad(w, h, c1=(15, 53, 96), c2=(22, 75, 134)):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for yy in range(h):
        t = yy / h
        d.line([(0, yy), (w, yy)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return im

# ============================ 教案数据 ============================
LESSONS = [
dict(
 code='J1', tag='初三 · 北师大版九年级下册 第二章《二次函数》', title='二次函数与最大利润——乡道驿站的定价难题',
 dur='45 分钟（1 课时）', scene='乡道（country）· 骑行驿站', chars='阿青（掌柜）、阿墨（骑手）',
 goals=[
  '会把「售价—销量—利润」的实际问题转化为二次函数关系式，并写出自变量取值范围；',
  '会用配方法或顶点公式求二次函数的最大值，并能解释顶点的实际意义；',
  '能在游戏情境中检验方案，体会「涨价销量降、降价销量升」的权衡。'],
 intro='阿青在乡道驿站补给点卖「山泉凉茶」，进价 2 元/瓶。试卖发现：售价每高 1 元，每天少卖 20 瓶；定价 4 元时能卖 120 瓶。阿墨骑行路过，问：「定多少价一天赚得最多？」学生扮演驿站「小掌柜」，替阿青算账，再进游戏里看实际收益。',
 flow=[
  ('导入', '5′', '出示驿站截图与试卖数据，提问：利润由什么决定？', '口答：利润 =（售价−进价）× 销量'),
  ('建模', '12′', '引导学生设售价 x 元，表示单件利润与销量，写出 w 关于 x 的函数', '独立列式 w=(x−2)(200−20x)，互查'),
  ('配方求最值', '10′', '示范配方法，强调开口方向与自变量取值范围', '配方得 w=−20(x−6)²+320，指出 x=6 时最大 320 元'),
  ('游戏验证', '12′', '发布任务：在「万象世界」驿站调整定价档位，记录 3 组数据', '分组试 x=5,6,7，记下日利润，对比谁最高'),
  ('小结作业', '6′', '回扣「顶点=最优定价」，布置分层作业', '说出一句收获，记录作业')],
 tasks=[
  ('设售价为 x 元，写出每天利润 w（元）与 x 的函数关系式。', 'w = (x−2)[120+20(4−x)] = (x−2)(200−20x) = −20x² + 240x − 400'),
  ('用配方法把 w 化成顶点式，并写出顶点坐标。', 'w = −20(x²−12x) − 400 = −20(x−6)² + 720 − 400 = −20(x−6)² + 320，顶点 (6, 320)'),
  ('售价定为多少元时，每天利润最大？最大利润是多少？', '因为 −20<0，开口向下，x=6 时 w 最大为 320 元'),
  ('若阿青希望每天利润不低于 300 元，售价应定在什么范围？', '−20(x−6)²+320 ≥ 300 → (x−6)² ≤ 1 → 5 ≤ x ≤ 7（结合 x≥2 及销量非负）')],
 rubric=[('建模列式', '能独立正确写出函数并注明取值范围', '能写出函数但范围漏写', '需提示才能列式'),
         ('求最值', '配方/公式正确，能解释顶点意义', '计算有小错但方法对', '只会代数字试'),
         ('游戏验证', '主动记录数据并用函数解释差异', '能完成记录', '旁观为主')],
 hw=[('基础', '把进价改为 3 元、其余不变，重求最优售价与最大利润。（答：w=(x−3)(240−20x)=−20(x−7.5)²+405，售价 7.5 元，最大 405 元）'),
     ('提升', '若驿站每天还要付 60 元摊位费，最优售价变不变？最大净利润是多少？（答：不变，最大净利润 320−60=260 元）'),
     ('挑战', '自编一道「骑行补给」的利润题，写出函数并给出最优解，下节课交换解答。')],
 tip='游戏参数：乡道驿站摆摊点，角色阿青；每次调价后等待 3 秒刷新当日收益，令学生用 w 函数预判再验证，避免「只试数不建模」。',
),
dict(
 code='J2', tag='初三 · 北师大版九年级下册 第三章《圆》', title='垂径定理——界门圆环的检修',
 dur='45 分钟（1 课时）', scene='界门（Portal）· 金色圆环', chars='守愚（工匠）、阿青（记录员）',
 goals=[
  '理解垂径定理及其推论：垂直于弦的直径平分弦，且平分弦所对的两条弧；',
  '会用「半径、弦心距、半弦」构成的直角三角形求半径、弦长或弦心距；',
  '能用垂径定理解决拱桥/圆环的实际测量问题。'],
 intro='通往下一片区域的界门是一个金色圆环，最近有点「偏心」。守愚要检修：他在圆环上量得一条水平弦 AB 长 8 米，弦的中点到圆心的垂直距离为 3 米。他要知道圆环半径，才能换对尺寸的校准杆。学生扮演检修小队，先算再进场景看圆环是否对齐。',
 flow=[
  ('情境导入', '5′', '展示界门圆环截图，标出弦 AB 与圆心 O，提问：已知什么、求什么？', '读图：AB=8，OM⊥AB，OM=3，求 OA'),
  ('定理探究', '12′', '用折叠圆纸片/画图引导学生发现垂径定理，写出符号语言', '折叠、观察、口述：AM=MB，弧AC=弧BC'),
  ('计算建模', '10′', '构造 Rt△OAM，设半径 r，列 r²=(r−?)…或直接用 3²+4²', 'AM=4，OA²=OM²+AM²=9+16=25，r=5'),
  ('游戏任务', '12′', '给出拱高（圆心到弦距离）与弦长，求半径；再判断 2 米高的人能否通过', '分组算，汇报：拱高=5−3=2 米，恰好通过'),
  ('总结作业', '6′', '归纳「知二求一」：半径、弦心距、半弦', '整理笔记，记录作业')],
 tasks=[
  ('已知 AB 是圆 O 的弦，OM⊥AB 于 M，AB=8，OM=3，求半径 OA。', '由垂径定理 AM=MB=4，Rt△OAM 中 OA²=3²+4²=25，OA=5（米）'),
  ('这个圆环最高点到弦 AB 的距离（拱高）是多少？', '半径 5，圆心到弦距离 3，同侧最高点在 OM 延长线上，拱高 = 5−3 = 2（米）'),
  ('若测得另一条弦长 6 米，圆心到它的距离是多少？', '半弦 3，圆心距 = √(5²−3²) = 4（米）'),
  ('一个身高 2 米的人从拱下正中穿过，能通过吗？为什么？', '能。正中通道高度等于拱高 2 米，恰好通过；若走上弦两端则更低，注意居中通过'),
  ('（追问）弦长能超过多少米？', '不能超过直径 10 米；弦越长离圆心越近，最大弦为直径')],
 rubric=[('定理理解', '能画出图形并写全符号推理', '能口述定理', '只会背文字'),
         ('计算', '知二求一，步骤规范', '算对但步骤跳', '勾股关系混乱'),
         ('应用表达', '能结合实际回答「能否通过」', '能算出数值', '不会联系实际')],
 hw=[('基础', '圆的半径为 13，弦长 24，求圆心到弦的距离。（答：半弦 12，距离 √(169−144)=5）'),
     ('提升', '拱桥跨度 16 米、拱高 4 米，求桥拱所在圆的半径。（答：设半径 r，r²=8²+(r−4)² → r=10 米）'),
     ('挑战', '在「万象世界」里找一处圆形建筑，量（估）出弦长与拱高，编一道题并解答。')],
 tip='游戏参数：界门场景圆环正视图，弦 AB 用亮线标出、圆心 O 用光点；检修成功时圆环归正并播放提示音，作为小组得分信号。',
),
dict(
 code='J3', tag='初三 · 北师大版九年级上册 第四章《图形的相似》', title='相似与影长——山巅古塔有多高',
 dur='45 分钟（1 课时）', scene='山巅（mountain）· 古塔与松树', chars='阿墨（骑手）、守愚（测量员）',
 goals=[
  '掌握相似三角形的判定（两角对应相等）与性质（对应边成比例）；',
  '会用「同一时刻物高与影长成比例」测量不可直接到达的物体高度；',
  '理解比例缩放：地图/模型与原物体的相似比。'],
 intro='阿墨骑独角兽到山巅，看到一座古塔，想知道它有多高。守愚带来 1.5 米长的竹竿：同一时刻，竹竿影长 1.2 米，古塔影长 4.8 米。学生扮演测量小队，算出塔高，再到山巅场景用「影子」功能实测验证。',
 flow=[
  ('故事导入', '5′', '出示山巅古塔画面，问：不爬塔怎么量高？', '自由发言：用影子、用镜子、用相似'),
  ('判定与性质', '12′', '画太阳光平行线，构造两个直角三角形，引导找两角相等', '标角：∠C=∠C′=90°，∠A=∠A′（同位角）→ △ABC 与 △A′B′C′'),
  ('列比例式', '10′', '板书「物高/影长 = 物高′/影长′」，强调同一时刻', '1.5/1.2 = h/4.8，解得 h=6'),
  ('游戏实测', '12′', '任务：山巅场景量三棵树影长，按比例算树高，与游戏显示值比对', '记录、计算、误差分析'),
  ('总结作业', '6′', '归纳相似测量的条件与误差来源', '完成出口条：一个比例式 + 一句注意')],
 tasks=[
  ('说明为什么 △ABC 与 △A′B′C′ 相似。', '太阳光线平行 → 同位角相等；塔与竹竿都垂直地面 → 直角相等；两角对应相等，两三角形相似'),
  ('写出比例式并求古塔高度。', '竹竿高/竹竿影长 = 塔高/塔影长 → 1.5/1.2 = h/4.8 → h = 6（米）'),
  ('若古塔影长只有 3.2 米（被山石挡住一截），此时算出的塔高是多少？错在哪？', '按比例得 4 米，偏小；错在影长不完整，测量必须取完整影长'),
  ('游戏里把山巅场景按 1:200 做成模型，模型里古塔高多少厘米？', '6 米 = 600 厘米，600÷200 = 3（厘米）'),
  ('若另一时刻竹竿影长变为 1.8 米，同一座塔的影长应为多少？', '物高与影长比值 = 1.5/1.8 = 5/6，塔影长 = 6 ÷ (5/6) = 7.2（米）')],
 rubric=[('判定说理', '能写清两角相等的理由', '能说出相似但理由不全', '直接套比例'),
         ('测量计算', '比例式列对、单位统一、结果正确', '结果对但单位漏', '比例写反'),
         ('误差意识', '能指出影子不完整等误差', '知道有误差', '不关注')],
 hw=[('基础', '身高 1.6 米的小明影长 2 米，同一时刻旗杆影长 12.5 米，求旗杆高。（答：1.6/2 = h/12.5 → h=10 米）'),
     ('提升', '古塔影长 4.8 米，但塔影一部分落在斜坡上（高出地面 1 米），如何修正测量方案？写出思路。'),
     ('挑战', '设计一个「不过河测河宽」的方案：画出相似三角形，写出已知与所求，并说明需要量哪几段。')],
 tip='游戏参数：山巅场景开「日光投影」；学生用脚本按组放竹竿，影子随太阳角度变化，引导同时测量。',
),
dict(
 code='J4', tag='初三 · 北师大版九年级下册 第一章《直角三角形的边角关系》', title='仰角与测高——从山脚到山巅',
 dur='45 分钟（1 课时）', scene='山巅（mountain）· 登山步道', chars='阿青、阿墨',
 goals=[
  '理解仰角、俯角概念，会把实际问题抽象为直角三角形；',
  '熟记 30°、45°、60° 的正弦、余弦、正切值，并会解直角三角形；',
  '会用「两处观测的仰角」列方程求不可到达物体高度。'],
 intro='阿青站在山脚步道 A 点，抬头看山顶，仰角 30°；她沿坡向山走了 100 米到 B 点，再抬头，仰角变成 60°。她想算出山有多高，好在游戏里规划独角兽的体力。学生扮演「路线规划员」。',
 flow=[
  ('概念导入', '5′', '画视线与水平线，标出仰角', '在图上指出两个仰角'),
  ('解直角三角形', '12′', '复习特殊角三角函数值，示范用一个锐角和一边求另一边', '口答 tan30°=√3/3，tan60°=√3'),
  ('列方程', '10′', '设山高 h，用两个直角三角形分别表示水平距离，作差等于 100', 'h/tan30° − h/tan60° = 100'),
  ('游戏验证', '12′', '在山巅场景沿步道设两个观测点，验证高度并读体力条', '算得 h=50√3≈86.6 米，和场景高度对比'),
  ('小结作业', '6′', '总结「双仰角模型」：作差消去水平距离', '画模型图，记录作业')],
 tasks=[
  ('设山高 h 米，用 h 表示 A 点到山脚的水平距离。', 'A 处仰角 30°，h/AD = tan30°，AD = h/tan30° = √3 h'),
  ('用 h 表示 B 点到山脚的水平距离。', 'B 处仰角 60°，BD = h/tan60° = h/√3 = (√3/3)h'),
  ('列方程求山高 h。', 'AD − BD = AB → √3 h − (√3/3) h = 100 → (2√3/3) h = 100 → h = 50√3 ≈ 86.6（米）'),
  ('求 A 点到山脚的水平距离（保留根号）。', 'AD = √3 × 50√3 = 150（米）'),
  ('若阿青只走了 60 米就抬头，仰角的正切值是多少？', 'BD′=150−60=90，tan∠ = h/90 = 50√3/90 = 5√3/9')],
 rubric=[('模型抽象', '能画出双直角三角形并标角', '图基本正确', '不会画图'),
         ('运算', '特殊角函数值准确，根式化简正确', '数值对但未化简', '函数值记错'),
         ('实际解释', '能把高度与游戏场景/体力联系起来', '能算出高度', '只算不解释')],
 hw=[('基础', '在离塔 30 米的地面测得塔顶仰角 45°，求塔高（眼睛高度忽略）。（答：30 米）'),
     ('提升', '在 A 点测得塔顶仰角 30°，向塔走 20 米到 B 点测得 60°，求塔高。（答：h/ (√3/3)… 同模型：h=10√3≈17.3 米）'),
     ('挑战', '把「山巅」换成游戏里的「空中浮岛」，设计一道含俯角的测量题并给出答案。')],
 tip='游戏参数：山巅场景步道取直线，A/B 两点间距 100 米（1 单位=1 米）；角色视角朝山顶时显示仰角读数，方便对照。',
),
dict(
 code='J5', tag='初三 · 北师大版九年级上册 第三章《概率的进一步认识》', title='界门落点与抽卡——游戏概率公平吗',
 dur='45 分钟（1 课时）', scene='界门（Portal）传送 · 抽卡界面', chars='小满（新手）、阿墨',
 goals=[
  '会用列表法或画树状图求两步试验的概率；',
  '理解「不放回」与「放回」的区别，能判断游戏规则是否公平；',
  '能用频率估计概率，并对游戏宣传提出有理有据的质疑。'],
 intro='小满第一次走进界门：传送落点有 12 个场景，其中「乡道」2 个、「山巅」2 个，其余各 1 个。另一头，抽卡池有 4 张卡，其中 2 张稀有，每次抽 1 张不放回，抽 2 次。小满想知道：两次都抽到稀有的机会有多大？界门会把她送到哪儿？',
 flow=[
  ('情境提问', '5′', '展示 12 个传送落点与 4 张卡，抛出两个问题', '猜一猜概率，写下直觉答案'),
  ('树状图', '12′', '示范画 4 张卡不放回抽 2 次的树状图，标出 12 个等可能结果', '独立画图，标出 2 个「双稀有」结果'),
  ('计算与比较', '10′', '引导算 P(双稀有)=2/12=1/6，与「放回」时 1/4 比较', '对比发现不放回更难，理解规则差异'),
  ('游戏实测', '12′', '在万象世界记录 20 次界门落点，统计各场景频率，与理论值比较', '分组统计、汇总，讨论样本量'),
  ('总结作业', '6′', '归纳：树状图—等可能—概率；频率稳定于概率', '写出一条对游戏宣传的判断')],
 tasks=[
  ('把 4 张卡编号 1、2 为稀有，3、4 为普通，画不放回抽 2 次的树状图，共有多少种等可能结果？', '第一抽 4 种，第二抽各 3 种，共 4×3=12 种等可能结果（有序）'),
  ('两次都抽到稀有的概率是多少？', '有利结果：(1,2)、(2,1) 共 2 种，P = 2/12 = 1/6'),
  ('若抽完放回再抽，两次都稀有的概率是多少？与不放回比较。', '放回：每次 2/4=1/2，P = 1/2×1/2 = 1/4；不放回 1/6 < 1/4，不放回更难抽双稀有'),
  ('界门随机落到 12 个场景，落到「乡道」的概率是多少？落到「山巅或海面」呢？', '乡道 2/12=1/6；山巅 2 个、海面 1 个（按场景表），共 3/12 = 1/4'),
  ('某游戏宣传「抽两次必得稀有」，按上面的不放回规则，这句话对吗？', '不对。不放回抽 2 次仍有 (3,4)(4,3) 等普通结果，P(至少一张稀有)=1−P(两张普通)=1−2/12=5/6，不是 100%')],
 rubric=[('树状图', '画图规范、不重不漏', '能画但漏分支', '只会枚举'),
         ('概率计算', '结果数清楚、约分正确', '列式对计算错', '等可能理解错'),
         ('批判表达', '能用概率数据反驳夸大宣传', '能说出「不一定」', '无依据下结论')],
 hw=[('基础', '袋中 3 红 2 白，不放回摸 2 个，求两个都是红的概率。（答：5×4=20 种，3×2=6 种，P=3/10）'),
     ('提升', '把 4 张卡改为 1 张稀有 3 张普通，不放回抽 2 次，求至少一张稀有的概率。（答：1−P(两普)=1−(3×2)/(4×3)=1/2）'),
     ('挑战', '调查一款你玩的游戏的抽卡规则，用树状图算出「十连至少出一张稀有」的概率，写 100 字评价。')],
 tip='游戏参数：界门随机落点可直接在场景里连走 20 次并手工计数；抽卡用 4 张纸卡模拟更贴近「不放回」体验。',
),
dict(
 code='J6', tag='高三 · 人教A版（2019）选择性必修第二册 第四章《数列》', title='骑行节奏里的递推——等差数列与等比数列',
 dur='45 分钟（1 课时）', scene='乡道（country）· 骑行独角兽', chars='阿墨、阿青',
 goals=[
  '会从实际情境中抽象出等差数列、等比数列模型，写出通项公式与前 n 项和；',
  '会用 S_n 与 a_n 的关系及方程思想解决「第几分钟达到目标」的实际问题；',
  '能比较等差增长与等比增长的差异，体会「指数爆炸」。'],
 intro='阿墨骑独角兽拉练：第 1 分钟骑 200 米，之后每分钟比前一分钟多骑 50 米。阿青想知道：骑 10 分钟一共多远？第几分钟累计能到 2 公里？如果改成每分钟比前一分钟多骑 10%，结果会变成多少？',
 flow=[
  ('情境建模', '6′', '出示两种拉练方案，问：各是什么数列？', '方案一差 50 米→等差；方案二增 10%→等比'),
  ('通项与求和', '12′', '板书 a_n=200+(n−1)×50，S_n=na₁+n(n−1)d/2', '算 a_n=50n+150，S_10=4250'),
  ('解「第几分钟」', '10′', '引导用 S_n≥2000 列不等式，估 n', '试算 S_6=1950<2000，S_7=2450≥2000 → 第 7 分钟'),
  ('游戏对比', '11′', '两种方案各骑 10 分钟，记录里程并比较', '等比 S_10=200(1.1^10−1)/0.1≈3187.5，发现后程反超'),
  ('总结作业', '6′', '归纳两类模型与适用场景', '整理公式，记录作业')],
 tasks=[
  ('方案一是什么数列？写出通项 a_n 与前 10 分钟总路程 S_10。', '等差数列，a₁=200，d=50；a_n=200+50(n−1)=50n+150；S_10=10×200+(10×9/2)×50=4250（米）'),
  ('按方案一，第几分钟结束时累计路程首次达到 2 公里？', 'S_n=200n+25n(n−1)=25n²+175n；n=6 时 900+1050=1950<2000，n=7 时 1225+1225=2450≥2000，故第 7 分钟'),
  ('方案二第 n 分钟骑多远？前 10 分钟共骑多少（1.1^10≈2.594）？', '等比，b_n=200×1.1^(n-1)；S_10=200(1.1^10−1)/(1.1−1)≈200×15.94=3187.5（米）'),
  ('比较两种方案：前 10 分钟哪个总路程更长？第 1 分钟两者一样，之后差在哪里？', '方案一 4250 米 > 方案二约 3187.5 米；方案二每分钟增量是「上1分钟的10%」前几 分钟增量小，但后程增量越来越大'),
  ('（追问）方案二第 1 分钟 200 米，若要求单分钟里程超过 1000 米，至少第几分钟？', '200×1.1^(n-1)>1000 → 1.1^(n-1)>5，n−1>log(1.1)5≈17.2，至少第 19 分钟（1.1^18≈5.56）')],
 rubric=[('建模', '能准确识别数列类型并写基本量', '识别但对基本量出错', '无法抽象'),
         ('运算求解', '通项/求和公式用对，估算合理', '公式对但计算错', '只会逐项加'),
         ('对比反思', '能说明两类增长差异', '能报数', '不比较')],
 hw=[('基础', 'a₁=3，d=−2 的等差数列，求 a₁₀ 与 S_10。（答：a₁₀=−15，S_10=10×3+45×(−2)=−60）'),
     ('提升', '方案一中若阿墨中途休息 1 分钟（该分钟路程为 0），前 10 分钟总路程变为多少？'),
     ('挑战', '自选一个游戏「每日经验递增」规则，判断是等差还是等比，并用数据说明第几天会「起飞」。')],
 tip='游戏参数：乡道场景骑行速度可提速；等比方案用 1.1 倍速档位模拟（仅演示，实际以计算为主）；板书强调 S_n 为累计量。',
),
]

# ============================ 绘制 ============================
def cover():
    im = grad(W, H)
    d = ImageDraw.Draw(im)
    # 装饰圆
    d.ellipse([780, 180, 1180, 580], outline=(214, 164, 58), width=6)
    d.ellipse([830, 230, 1130, 530], outline=(214, 164, 58), width=3)
    d.ellipse([930, 330, 1030, 430], fill=(214, 164, 58))
    d.rectangle([0, 0, 14, H], fill=GOLD)
    d.text((M, 250), '万象世界 · 游戏化数学', font=font(46), fill=(220, 232, 248))
    d.text((M, 360), '游戏化数学', font=font(124, True), fill=(255, 255, 255))
    d.text((M, 520), '教学教案集', font=font(124, True), fill=(255, 255, 255))
    d.rectangle([M, 710, M + 150, 720], fill=GOLD)
    d.text((M, 760), '6 份完整教案 · 初三 5 份 + 高三 1 份', font=font(48, True), fill=GOLD)
    d.text((M, 850), '每份含：教学目标 · 45 分钟课堂流程 · 课堂任务单（含答案）', font=font(36), fill=(214, 228, 246))
    d.text((M, 910), '评价量表 · 分层作业 · 游戏场景参数', font=font(36), fill=(214, 228, 246))
    # 6 个课例标签
    tags = ['J1 二次函数最大利润', 'J2 垂径定理检修界门', 'J3 相似与影长测塔',
            'J4 仰角测山高', 'J5 界门落点与抽卡概率', 'J6 骑行节奏与数列']
    y = 1060
    for i, t in enumerate(tags):
        x = M + (i % 2) * 530
        yy = y + (i // 2) * 104
        d.rounded_rectangle([x, yy, x + 490, yy + 78], radius=16, fill=(28, 74, 130), outline=(90, 130, 180), width=2)
        d.text((x + 26, yy + 20), t, font=font(32, True), fill=(240, 246, 255))
    d.text((M, 1480), '适用：初三总复习 / 高三一轮复习 · 课堂活动课 · 校本社团', font=font(34), fill=(200, 216, 238))
    d.text((M, 1540), '教材：北师大版（九年级）· 人教A版 2019（高中）', font=font(34), fill=(200, 216, 238))
    d.rectangle([M, 1650, W - M, 1656], fill=(90, 130, 180))
    d.text((M, 1672), '道 · 数学讲义 第 7 辑 · 2026-12', font=font(30), fill=(180, 200, 226))
    d.text((W - M - 250, 1672), '电子版 PDF · 可打印', font=font(30), fill=(180, 200, 226))
    return [im]

def wrap_all(text, fnt, maxw):
    return wrap(text, fnt, maxw)

def guide_page():
    im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 110], fill=NAVY)
    d.text((M, 32), '使用说明 · 怎样把一节课「玩」起来', font=font(46, True), fill=(255, 255, 255))
    y = 158
    d.text((M, y), '一、这套教案怎么用', font=font(40, True), fill=NAVY); y += 60
    paras = [
     '1. 每份教案按 45 分钟标准课时设计，流程表里的「教师活动 / 学生活动」可直接照做；时间可按班情前后挪 2–3 分钟。',
     '2. 每份教案都配「课堂任务单」（含答案）和「评价量表」，可打印发给学生，也可投屏口头作答。',
     '3. 游戏环节依托自研场景「万象世界」（12 个场景：乡道、山巅、溪流、河流、海面、天空、乡村、城镇、学校、城市、异域、寺庙；含界门传送、独角兽骑乘、四角色阿青/阿墨/守愚/小满），没有游戏设备时可用截图 + 纸笔模拟，不影响教学。',
     '4. 分层作业分「基础 / 提升 / 挑战」三档，基础题全体必做，提升题选做，挑战题给学有余力的学生。',
     '5. 教材版本：教案按「北师大版九年级（梅州/广东）」与「人教A版 2019（高中）」标注章节；其他版本知识点相同、仅章节顺序不同，可按需替换章节标注后直接使用。',
    ]
    for p in paras:
        for ln in wrap(p, font(32), W - 2 * M):
            d.text((M, y), ln, font=font(30), fill=INK); y += 46
        y += 10
    y += 8
    d.text((M, y), '二、课堂积分规则（100 进制，同一任务不重复计分）', font=font(40, True), fill=NAVY); y += 60
    rules = ['答对任务单 1 题：+10 分；能上台讲清思路：额外 +10 分；',
             '指出同学或自己的错误并改正：+15 分；小组合作完成游戏验证：全组 +10 分；',
             '同一道题、同一次发言只计一次分，不重复加分；下课前汇总，满分 100 分折算为「本课愉悦值」。']
    for p in rules:
        for ln in wrap('· ' + p, font(30), W - 2 * M):
            d.text((M, y), ln, font=font(30), fill=INK); y += 46
        y += 6
    y += 10
    d.text((M, y), '三、六份教案总览', font=font(40, True), fill=NAVY); y += 60
    # 总览表
    rows = [(l['code'], l['title'], l['tag'].split('·')[0].strip()) for l in LESSONS]
    colw = [110, 640, 300]
    x0 = M
    d.rectangle([x0, y, x0 + sum(colw), y + 48], fill=NAVY)
    for i, htxt in enumerate(['编号', '课例', '学段']):
        d.text((x0 + sum(colw[:i]) + 20, y + 6), htxt, font=font(28, True), fill=(255, 255, 255))
    y += 48
    for r in rows:
        d.rectangle([x0, y, x0 + sum(colw), y + 54], fill=PALE if rows.index(r) % 2 == 0 else (255, 255, 255), outline=LINE)
        for i, cell in enumerate(r):
            d.text((x0 + sum(colw[:i]) + 20, y + 9), cell, font=font(28, i == 0), fill=INK)
        y += 54
    y += 20
    d.rectangle([M, H - 78, W - M, H - 76], fill=LINE)
    d.text((M, H - 60), '万象世界 · 游戏化数学教案集 · 使用说明', font=font(24), fill=GREY)
    return [im]

class Doc:
    def __init__(self):
        self.pages = []; self.im = None
    def new(self, header):
        self.im = Image.new('RGB', (W, H), (255, 255, 255)); self.pages.append(self.im)
        self.d = ImageDraw.Draw(self.im); self.header = header
        self.d.rectangle([0, 0, W, 74], fill=NAVY)
        self.d.text((M, 16), header, font=font(28, True), fill=(255, 255, 255))
        self.d.text((W - M - 150, 20), '万象世界 · 教案', font=font(24), fill=(200, 216, 238))
        self.y = 112
    def need(self, h):
        if self.y + h > H - 96:
            self.new(self.header)
    def h1(self, t, color=NAVY):
        self.need(70); self.d.rectangle([M, self.y + 6, M + 8, self.y + 44], fill=GOLD)
        self.d.text((M + 24, self.y), t, font=font(38, True), fill=color); self.y += 64
    def p(self, t, sz=30, color=INK, lh=48, indent=0):
        f = font(sz)
        for ln in wrap(t, f, W - 2 * M - indent):
            self.need(lh); self.d.text((M + indent, self.y), ln, font=f, fill=color); self.y += lh
    def bullets(self, arr, sz=30, lh=48, color=INK):
        f = font(sz)
        for b in arr:
            lines = wrap('· ' + b, f, W - 2 * M - 20)
            for i, ln in enumerate(lines):
                self.need(lh); self.d.text((M + 20, self.y), ln, font=f, fill=color); self.y += lh
            self.y += 6

def lesson_pages(L):
    doc = Doc()
    hdr = f"{L['code']} · {L['title']}"
    doc.new(hdr)
    # 标题块
    doc.d.rounded_rectangle([M, doc.y, W - M, doc.y + 168], radius=18, fill=PALE, outline=LINE, width=2)
    doc.d.text((M + 30, doc.y + 20), L['tag'], font=font(28), fill=GREY)
    for i, ln in enumerate(wrap(L['title'], font(46, True), W - 2 * M - 60)):
        doc.d.text((M + 30, doc.y + 62 + i * 54), ln, font=font(46, True), fill=NAVY)
    doc.y += 190
    # 信息栏
    info = [('课时', L['dur']), ('游戏场景', L['scene']), ('角色', L['chars'])]
    for k, v in info:
        doc.d.text((M, doc.y), k + '：', font=font(30, True), fill=NAVY)
        doc.d.text((M + 170, doc.y), v, font=font(30), fill=INK); doc.y += 46
    doc.y += 10
    doc.h1('一、教学目标')
    doc.bullets(L['goals'])
    doc.y += 8
    doc.h1('二、游戏情境与任务驱动')
    doc.p(L['intro'])
    doc.y += 10
    # 流程表
    doc.need(80)
    doc.h1('三、课堂流程（45 分钟）')
    colw = [150, 96, 420, 480]
    rows = L['flow']; hh = 52; rh = 66
    doc.need(hh + rh * len(rows) + 20)
    x0 = M
    doc.d.rectangle([x0, doc.y, x0 + sum(colw), doc.y + hh], fill=NAVY)
    for i, htxt in enumerate(['环节', '时长', '教师活动', '学生活动（游戏任务）']):
        doc.d.text((x0 + sum(colw[:i]) + 14, doc.y + 10), htxt, font=font(26, True), fill=(255, 255, 255))
    doc.y += hh
    for ri, r in enumerate(rows):
        doc.d.rectangle([x0, doc.y, x0 + sum(colw), doc.y + rh], fill=PALE if ri % 2 == 0 else (255, 255, 255), outline=LINE)
        for ci, cell in enumerate(r):
            f = font(24, ci == 0)
            lines = wrap(cell, f, colw[ci] - 24)[:2]
            for li, ln in enumerate(lines):
                doc.d.text((x0 + sum(colw[:ci]) + 12, doc.y + 8 + li * 26), ln, font=f, fill=INK)
        doc.y += rh
    doc.y += 22
    doc.h1('四、课堂任务单（含答案）')
    for i, (q, a) in enumerate(L['tasks'], 1):
        doc.need(120)
        for ln in wrap(f'{i}. {q}', font(30, True), W - 2 * M):
            doc.need(46); doc.d.text((M, doc.y), ln, font=font(30, True), fill=INK); doc.y += 46
        for ln in wrap('答：' + a, font(28), W - 2 * M - 30):
            doc.need(44); doc.d.text((M + 24, doc.y), ln, font=font(28), fill=GREEN); doc.y += 44
        doc.y += 10
    doc.y += 6
    # 评价量表 + 分层作业
    doc.need(360)
    doc.h1('五、评价量表（三维度 · 三档）')
    cw = [200, 340, 300, 306]
    doc.d.rectangle([M, doc.y, M + sum(cw), doc.y + 50], fill=NAVY)
    for i, htxt in enumerate(['维度', '优秀', '合格', '待提升']):
        doc.d.text((M + sum(cw[:i]) + 12, doc.y + 9), htxt, font=font(26, True), fill=(255, 255, 255))
    doc.y += 50
    for ri, r in enumerate(L['rubric']):
        doc.need(64)
        doc.d.rectangle([M, doc.y, M + sum(cw), doc.y + 58], fill=PALE if ri % 2 == 0 else (255, 255, 255), outline=LINE)
        for ci, cell in enumerate(r):
            f = font(22, ci == 0)
            for li, ln in enumerate(wrap(cell, f, cw[ci] - 20)[:2]):
                doc.d.text((M + sum(cw[:ci]) + 10, doc.y + 6 + li * 25), ln, font=f, fill=INK)
        doc.y += 58
    doc.y += 22
    doc.h1('六、分层作业')
    for lv, t in L['hw']:
        lines = wrap('【' + lv + '】' + t, font(28), W - 2 * M - 20)
        for ln in lines:
            doc.need(44); doc.d.text((M + 16, doc.y), ln, font=font(28), fill=INK); doc.y += 44
        doc.y += 6
    doc.y += 14
    doc.need(124)
    doc.d.rounded_rectangle([M, doc.y, W - M, doc.y + 112], radius=14, fill=CREAM, outline=GOLD, width=2)
    doc.d.text((M + 20, doc.y + 12), '七、教学提示（游戏参数）', font=font(28, True), fill=AMBER)
    for i, ln in enumerate(wrap(L['tip'], font(26), W - 2 * M - 40)[:2]):
        doc.d.text((M + 20, doc.y + 50 + i * 27), ln, font=font(26), fill=INK)
    doc.y += 130
    return doc.pages

def footer_pages(pages):
    for i, im in enumerate(pages):
        d = ImageDraw.Draw(im)
        if i == 0: continue
        d.rectangle([M, H - 78, W - M, H - 76], fill=LINE)
        d.text((M, H - 60), '万象世界 · 游戏化数学教案集（6份）· 道 2026-12', font=font(24), fill=GREY)
        d.text((W - M - 110, H - 60), f'第 {i + 1} 页', font=font(24), fill=GREY)

# ============================ 4 张商品图 ============================
def make_imgs():
    # 图1 封面主图 1080x1080（用 cover 风格重绘）
    im = grad(1080, 1080)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 16, 1080], fill=GOLD)
    d.ellipse([700, 90, 1000, 390], outline=GOLD, width=6)
    d.ellipse([750, 140, 950, 340], outline=GOLD, width=3)
    d.text((70, 110), '万象世界', font=font(44), fill=(220, 232, 248))
    d.text((70, 190), '游戏化数学', font=font(110, True), fill=(255, 255, 255))
    d.text((70, 320), '教案集', font=font(110, True), fill=(255, 255, 255))
    d.rectangle([70, 480, 220, 490], fill=GOLD)
    d.text((70, 520), '6 份完整教案 · 初三 5 份 + 高三 1 份', font=font(46, True), fill=GOLD)
    tags = ['二次函数最大利润', '垂径定理检修界门', '相似与影长测塔', '仰角测山高', '界门落点与抽卡概率', '骑行节奏与数列']
    for i, t in enumerate(tags):
        x = 70 + (i % 2) * 480; yy = 620 + (i // 2) * 92
        d.rounded_rectangle([x, yy, x + 450, yy + 70], radius=14, fill=(28, 74, 130), outline=(90, 130, 180), width=2)
        d.text((x + 20, yy + 16), f'J{i+1} {t}', font=font(30, True), fill=(240, 246, 255))
    d.text((70, 920), '目标·流程·任务单(含答案)·量表·分层作业', font=font(30), fill=(200, 216, 238))
    d.text((70, 985), '电子版 PDF · 可打印 · 第 7 辑', font=font(32, True), fill=GOLD)
    im.save(os.path.join(IMG, '图1_主图.png'))

    # 其余 3 张用 PDF 页面缩略图拼
    pages = PDF_pages_cache
    def thumb(pi, w=900):
        p = pages[pi].copy(); p.thumbnail((w, 1500)); return p
    # 图2 教案内页一览（3 页并排）
    im = Image.new('RGB', (1080, 1080), (240, 243, 247)); d = ImageDraw.Draw(im)
    d.text((60, 40), '每份教案：45 分钟流程 + 任务单 + 评价量表', font=font(40, True), fill=NAVY)
    xs = [40, 400, 760]
    for i, pi in enumerate([2, 3, 4]):
        t = thumb(pi, 360); im.paste(t, (xs[i], 130))
        d.rectangle([xs[i], 130, xs[i] + t.width, 130 + t.height], outline=LINE, width=3)
        d.text((xs[i], 130 + t.height + 10), LESSONS[i]['code'] + ' 内页', font=font(28), fill=GREY)
    d.text((60, 1000), '万象世界 · 游戏化数学教案集 · 6 份', font=font(32, True), fill=NAVY)
    im.save(os.path.join(IMG, '图2_内页一览.png'))

    # 图3 任务单特写
    im = Image.new('RGB', (1080, 1080), (255, 255, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1080, 110], fill=NAVY)
    d.text((60, 28), '课堂任务单 · 每题配答案（节选）', font=font(42, True), fill=(255, 255, 255))
    y = 150
    for li in [0, 1, 5]:
        L = LESSONS[li]
        d.text((60, y), f"{L['code']} {L['title'].split('——')[0]}", font=font(34, True), fill=NAVY); y += 56
        for q, a in L['tasks'][:2]:
            for ln in wrap('问：' + q, font(30), 960)[:2]:
                d.text((60, y), ln, font=font(30), fill=INK); y += 44
            for ln in wrap('答：' + a, font(28), 940)[:2]:
                d.text((84, y), ln, font=font(28), fill=GREEN); y += 42
            y += 6
        y += 14
        if y > 960: break
    d.text((60, 1010), '任务单可直接打印 · 答案在每题下方', font=font(28), fill=GREY)
    im.save(os.path.join(IMG, '图3_任务单.png'))

    # 图4 流程表特写（流程图卡片）
    im = Image.new('RGB', (1080, 1080), (246, 248, 251)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1080, 110], fill=NAVY)
    d.text((60, 28), '45 分钟课堂流程 · 五步走', font=font(42, True), fill=(255, 255, 255))
    flow = [('导入', '5 分钟', '情境+提问'), ('建模/探究', '12 分钟', '列式/画图'), ('方法示范', '10 分钟', '板书思路'), ('游戏验证', '12 分钟', '进场景实测'), ('小结作业', '6 分钟', '出口条')]
    y = 170
    for i, (a, b, c) in enumerate(flow):
        d.rounded_rectangle([90, y, 990, y + 130], radius=18, fill=(255, 255, 255), outline=LINE, width=2)
        d.ellipse([120, y + 25, 200, y + 105], fill=GOLD)
        d.text((145, y + 43), str(i + 1), font=font(40, True), fill=(255, 255, 255))
        d.text((230, y + 24), a, font=font(40, True), fill=NAVY)
        d.text((230, y + 78), c, font=font(28), fill=INK)
        d.text((820, y + 44), b, font=font(34, True), fill=RED)
        if i < len(flow) - 1:
            d.polygon([(540, y + 132), (520, y + 150), (560, y + 150)], fill=GOLD)
        y += 165
    d.text((90, 1010), '万象世界 · 游戏化数学教案集', font=font(30), fill=GREY)
    im.save(os.path.join(IMG, '图4_课堂流程.png'))

if __name__ == '__main__':
    pages = cover() + guide_page()
    for L in LESSONS:
        pages += lesson_pages(L)
    footer_pages(pages)
    PDF_pages_cache = pages
    out_pdf = os.path.join(OUT, PDF)
    pages[0].save(out_pdf, 'PDF', save_all=True, append_images=pages[1:], resolution=150.0)
    make_imgs()
    print('PDF_OK pages=%d bytes=%d' % (len(pages), os.path.getsize(out_pdf)))
    print('IMGS_OK', [os.path.getsize(os.path.join(IMG, f)) for f in ['图1_主图.png', '图2_内页一览.png', '图3_任务单.png', '图4_课堂流程.png']])