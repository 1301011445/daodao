# -*- coding: utf-8 -*-
import importlib.util
spec = importlib.util.spec_from_file_location("wtk", r"F:\Daodao\tools\问题库.py")
wtk = importlib.util.module_from_spec(spec); spec.loader.exec_module(wtk)
try:
    print("REG", wtk.register("商单交付链缺失：道只能出 wav，没有 30s/15s 切片、竖版 MV、合规声明，接不了品牌单",
                              来源="2026-12-04 第22类学习", 严重度="P2",
                              说明="实测 品牌歌判据.py 对 音频母带 目录 0/9（B1-B9 全 FAIL）。"
                                   "已有判据与正样本（判据样例_商单包 9/9），缺的是真产物。"
                                   "第一步：给 3 首成品各切 30s/15s、各出一张竖版 MV 静帧视频（1080x1920），跑判据看能不能到 6/9。"))
except Exception as e:
    print("REG_FAIL", repr(e))
