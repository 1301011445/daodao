# -*- coding: utf-8 -*-
import io

F = r'F:\Daodao\src\_apk\assets\dao.html'
s = io.open(F, encoding='utf-8', errors='ignore').read()

# 1) mountGeom 增加每只坐骑的鞍面比例与横向偏移
old1 = """  function mountGeom() {
    var mh = TARGET_H * 0.62;
    var mw = mh;
    var im = mountImgs[mountState];
    if (im && im.naturalWidth) mw = mh * (im.naturalWidth / im.naturalHeight);
    var top = -mh * 0.86;
    return { mh: mh, mw: mw, top: top, saddle: top + mh * 0.36 };
  }"""
new1 = """  // 2026-12-02：鞍面不能一刀切 0.36——祥云/纸鹤/飞剑的"背"在轮廓上沿，木马/小鹿在body中线，
  // 各只按量出来的比例给；dx 是按马宽的比例把人往后坐一点，别骑在脖子上。
  var MOUNT_SEAT = [0, 0.15, 0.44, 0.24, 0.34, 0.22];
  var MOUNT_DX = [0, 0.00, 0.08, 0.02, 0.03, 0.02];
  // 每个形象骑姿图的"臀线"比例（照桌面端 RIDE_SEAT 标定的那套数）
  var RIDE_SEAT = [0.606, 0.668, 0.680, 0.665, 0.680, 0.652, 0.680,
                   0.579, 0.600, 0.667, 0.680, 0.608, 0.597, 0.680];
  function mountGeom() {
    var mh = TARGET_H * 0.62;
    var mw = mh;
    var im = mountImgs[mountState];
    if (im && im.naturalWidth) mw = mh * (im.naturalWidth / im.naturalHeight);
    var top = -mh * 0.86;
    var sf = MOUNT_SEAT[mountState] || 0.36;
    var dx = (MOUNT_DX[mountState] || 0) * mw;
    return { mh: mh, mw: mw, top: top, saddle: top + mh * sf, dx: dx };
  }"""
assert s.count(old1) == 1, 'mountGeom miss'
s = s.replace(old1, new1)

# 2) 骑乘绘制：按形象的臀线比例落鞍，带坐骑 dx
old2 = """        ctx.drawImage(SPR(rr), -rw / 2 - TARGET_H * 0.02,
                      g1.saddle - rh * 0.64 + bobR, rw, rh);"""
new2 = """        var seatR = RIDE_SEAT[(species >= 0 && species < 14) ? species : 0];
        ctx.drawImage(SPR(rr), -rw / 2 + g1.dx,
                      g1.saddle - rh * seatR + bobR, rw, rh);"""
assert s.count(old2) == 1, 'ride draw miss'
s = s.replace(old2, new2)

# 3) 版本号 180
s = s.replace("var HTML_VER = '179';", "var HTML_VER = '180';")
assert s.count("var HTML_VER = '180';") == 1, 'ver miss'
io.open(F, 'w', encoding='utf-8', newline='').write(s)
print('OK bytes', len(s.encode('utf-8')))
