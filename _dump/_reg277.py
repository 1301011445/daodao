import sys
sys.path.insert(0,r"F:\Daodao\tools")
import 问题库
r=问题库.register(title="表情图当天未换（EXPRS 图内嵌需重出资产）",来源="2026-12-15 第22条",严重度="P2",
 说明="EXPRS 为 14 张 base64 webp 内嵌表，换一张表情需重新生成并替换 base64，本轮预算不足顺延；可执行第一步：先用 image_gen 出 1 张中性表情（同尺寸 179x239）再替换 EXPRS[0]。",
 key="art:expr_refresh")
print(r)