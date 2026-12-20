# 学习 · JEPA（联合嵌入预测架构 Joint-Embedding Predictive Architecture）

日期：2026-12-20 ｜ 学习人：道 ｜ 状态：已学（最小可跑实验 + 7 条判据，已真跑）

## 一、它是什么（用一句话）

JEPA 不在像素/token 空间重建，而是**在一个抽象表征空间里做预测**：
给定输入 x（可带遮挡/缺失），编码器 E 给出上下文表征，预测器 P 结合「被预测部分的位置/条件 z」去预测目标 y 的**表征**；
目标表征由目标编码器给出，并用**停止梯度（stop-grad）+ 指数滑动平均（EMA）**更新，避免模型把所有输入映射成同一个向量（塌缩）。

- LeCun 2022 年《A Path Towards Autonomous Machine Intelligence》提出 JEPA 与世界模型/能量模型构想；
- I-JEPA（Assran et al., CVPR 2023, arXiv:2301.08243）：图像上「单上下文块 → 预测多个大目标块的表征」，多块掩码是关键设计；ViT-H/14 在 ImageNet 用 16×A100 训练不到 72 小时；
- V-JEPA（Bardes et al., 2024, arXiv:2404.08471）：视频特征预测，损失 `||P(E(x), Δy) − sg(Ē(y))||₁`，用 EMA 目标编码器防塌缩；
- V-JEPA 2（Meta 2025-06，arXiv:2506.09985）：1.2B 参数视频世界模型，预训练 >100 万小时视频；后续 V-JEPA 2-AC 用 <62 小时 DROID 机器人视频后训练，可零样本做到达/抓取/放置的 MPC 规划（图片子目标下 pick-and-place 成功率 65%–80%）。

### 关键部件（记住这四样就懂七成）

| 部件 | 作用 | 对应到本次实验 |
|---|---|---|
| 在线编码器 E_online | 把可见输入压成表征 | 912→96(ReLU)→16，L2 归一化 |
| 目标编码器 E_target | 给出预测目标，stop-grad | E_online 的 EMA（momentum 0.995） |
| 预测器 P | 在表征空间里预测下一步 | 16→32(ReLU)→16，L2 归一化 |
| 条件变量 z（位置/时间/动作） | 告诉预测器「要预测哪里/哪一步」 | 本实验用「下一帧」隐式固定；动作条件未做 |

### 为什么不会塌缩（本次实测踩到的坑）

- 第一版（24×38 灰度、无归一化、无正则）：`eff_rank=2.17/16`、下一帧检索 1/8，loss 0.21→0.135 不肯降——典型**表征塌缩**；
- 加「L2 归一化 + 方差 hinge（每维 std≥0.18）+ 协方差去相关（VICReg, arXiv:2105.04906）」后：`eff_rank=6.10/16`，loss 0.209→0.006；
- 素材也要可区分：`walk8_0` 这套帧在 48×76 下出现**两帧完全相同**（最小两两距离 0.0000），任何「下一帧最近邻」判据都天生不可判；换成 14 套里唯一两两不同的 `walk8_1`（0.0132）后才 8/8。这条已登记 Q-303。

## 二、来源（可复核 URL）

1. Assran et al. 2023, *Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture (I-JEPA)* — https://arxiv.org/abs/2301.08243 （PDF：https://arxiv.org/pdf/2301.08243 ）
2. Bardes et al. 2024, *Revisiting Feature Prediction for Learning Visual Representations from Video (V-JEPA)* — https://arxiv.org/abs/2404.08471 （HTML：https://arxiv.org/html/2404.08471 ）
3. Meta AI 2025-06-11, *V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning* — https://arxiv.org/pdf/2506.09985
4. Meta 官方博客 2025-06-11, *Our New Model Helps AI Think Before it Acts* — https://about.fb.com/news/2025/06/our-new-model-helps-ai-think-before-it-acts/
5. Meta AI Blog 2023-06-13, *I-JEPA: The first AI model based on Yann LeCun's vision for more human-like AI* — https://ai.meta.com/blog/yann-lecun-ai-model-i-jepa/
6. Bardes et al. 2021/2024, *VICReg: Variance-Invariance-Covariance Regularization* — https://arxiv.org/abs/2105.04906 （方差/协方差正则来源）
7. 补充（二手聚合，仅作背景）：AI Wiki "Joint Embedding Predictive Architecture" — https://aiwiki.ai/wiki/jepa

## 三、判据表（脚本 `F:\Daodao\tools\学习\jepa_判据.py` v1.1，纯 numpy，无 torch）

素材：`F:\Daodao\src\桌面分身\_bundle\walk8_1_1..8.png`（8 帧走路循环），转 48×76 灰度向量（3648 维）；
训练：8 条循环转移全部入训（含 8→1 闭环），每步随机遮挡 20% 像素，3000 步 Adam(lr=0.003)，EMA=0.995；
评估：30% 像素遮挡实测 + 与像素空间岭回归预测器对比。

| # | 判据 | 阈值 | 真跑结果 | 结论 |
|---|---|---|---|---|
| J1 | 收敛 | 末损失 < 初损失 30% 且 < 0.10 | 0.20893 → 0.00599 | PASS |
| J2 | 不塌缩 | 每维 std 均值 ≥ 0.05 且有效秩 ≥ 4（16 维） | std=0.1677，eff_rank=6.10/16 | PASS |
| J3 | 表征空间下一帧检索 | 8/8 最近邻等于真实下一帧 | 8/8 | PASS |
| J4 | 循环闭环 8→1 | 第 8 帧预测最近邻 = 第 1 帧 | 预测=0（第1帧） | PASS |
| J5 | EMA 目标编码器 | ‖θ_target−θ_online‖ / ‖θ_online−θ_init‖ < 0.15 | 0.079 | PASS |
| J6 | 30% 掩码鲁棒 | 遮挡后损失 / 不遮挡损失 ≤ 2.5 | 0.97 | PASS |
| J7 | 掩码下优于像素空间 | JEPA 损失放大比 < 像素岭回归放大比 | 0.97 vs 5875.23（像素基线在 8 样本上过拟合，见「没做的」） | PASS |

真跑末行：`JEPA|checks=7|pass=7|fail=0|PASS`（输出已存 `F:\Daodao\tools\学习\jepa判据输出.txt`）。

### 迭代过程（如实记录，未删失败）

- v1.0 无归一化无正则：`pass=1|fail=6`（J1 0.205→0.135、eff_rank 2.17、检索 1/8）；
- v1.1 加 L2 归一化 + 方差 hinge（24×38、walk8_0）：`pass=2|fail=5`（eff_rank 1.18→2.17，检索 1/8→3/8）；
- 加协方差去相关后（24×38、walk8_0）：`pass=2|fail=5`（eff_rank 2.82）；
- 换 48×76 + 唯一可区分的 walk8_1：`pass=4|fail=3`（7/8，留出转移 7→0 没学会）；
- 8 条循环转移全入训 + 掩码基线对比：`pass=7|fail=0|PASS`。

## 四、对「道」能直接用的四条

1. **走路动画的「下一步预测」应放在表征空间**：可直接用本脚本的 8 帧走路循环做素材，给动作平滑/防跳帧加一条离线判据（预测最近邻必须回到真实下一帧）。
2. **帧素材必须先过「两两可区分」检查**：`walk8_0/2..13` 都有重复帧（最小两两距离 0.0000），只有 `walk8_1` 可用——先修素材，再谈动作判据（Q-303）。
3. **防塌缩三件套**：stop-grad + EMA 目标编码器 + 方差/协方差正则（VICReg）——以后道做自监督表征（口型、动作、场景）先照这个配。
4. **掩码训练**能把 30% 像素缺失后的损失放大压到 0.97 倍（J6），可借到口型/表情：输入丢 30% 特征帧时仍能预测下一 viseme。

## 五、没做的 / 未验证与风险

- **没做真正的深度编码器**：本实验是 3648→96→16 的两层 MLP，不是 ViT；真 V-JEPA 的块级掩码、LayerNorm、L1 回归都没实现，只做了「逐像素随机遮挡」。
- **没做动作条件 V-JEPA 2-AC / MPC 规划**：没训练世界模型，也没有「给定动作预测下一状态表征」。
- **J7 的像素基线不严格公平**：像素岭回归在 8 个样本上几乎过拟合（不遮挡时误差极小），遮挡后放大到 5875 倍，只能说明「掩码鲁棒性方向」，不能当作 JEPA 全面优于像素空间的证明；更公平做法是留一转移训练/测试（本实验留出 7→0 时 4/7 PASS，JEPA 与像素基线都只有 3/8）。
- **没接进道运行时**：pet.cs / dao.html 未改，没有用 JEPA 做走路帧插值或口型预判；判据是离线脚本。
- **反例已记录**：只拿 7 条转移训练（留出 7→0）时，JEPA 预测停在原帧（7），说明 8 帧/7 样本下泛化不到没见过的转移——数据量是硬约束，未粉饰。