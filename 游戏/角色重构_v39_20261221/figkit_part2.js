// ==========================================================================
  // 角色重构 v3.9 —— DaoFig 统一手办质感角色套件（2 / 2：雨隘五怪 · MonKit 接口不变）
  // xiao 雨魈 · san 伞魅 · shi 石敢当 · deng 灯笼魅 · kite 纸鸢煞
  // ==========================================================================
  function rod(parent, a, b, r, m, seg) {
    var va = new T.Vector3(a[0], a[1], a[2]), vb = new T.Vector3(b[0], b[1], b[2]);
    var dir = vb.clone().sub(va), len = dir.length();
    var mesh = new T.Mesh(new T.CylinderGeometry(r, r, len, seg || 6), m);
    mesh.position.copy(va).add(vb).multiplyScalar(0.5);
    mesh.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), dir.normalize());
    parent.add(mesh); return mesh;
  }

  // ==========================================================================
  // 5. xiao · 雨魈 —— 披蓑衣、戴竹斗笠的蓝皮雨童（1.15m，蹲伏感）
  // ==========================================================================
  function makeXiao() {
    var root = new T.Group(), baseY = 0.14, lift = G(root, 0, -baseY, 0);
    var mSkin = mat(0x3d6fa2, { r: 0.55 }), mSkinD = mat(0x2a4f7c, { r: 0.6 }), mBelly = mat(0xa6cfdf, { r: 0.58 });
    var mCloth = mat(0x2a3f63, { r: 0.85, ds: true }), mClothD = mat(0x1c2b47, { r: 0.86, ds: true });
    var mStraw = mat(0xb28a50, { r: 0.86, ds: true }), mStrawD = mat(0x84643a, { r: 0.88, ds: true }), mStrawL = mat(0xd6b278, { r: 0.84, ds: true });
    var mEye = mat(0xffc24a, { r: 0.3, e: 0xff9a2e, ei: 1.8 });
    var mWhite = mat(0xfff4d8, { r: 0.4 }), mClaw = mat(0x152436, { r: 0.5 }), mTooth = mat(0xf3e9c8, { r: 0.5 });
    var mDrop = mat(0x9fe0ff, { r: 0.15, e: 0x66c8ff, ei: 0.9, t: true, o: 0.78 });
    var mHat = mat(0xffffff, { r: 0.82, ds: true, map: tex(256, 256, function (x, w, h) {
      var g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#d9b573'); g.addColorStop(1, '#a67c44');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
      x.strokeStyle = 'rgba(90,58,26,0.45)'; x.lineWidth = 2;
      for (var i = 0; i <= 24; i++) { x.beginPath(); x.moveTo(i * w / 24, 0); x.lineTo(i * w / 24, h); x.stroke(); }
      x.strokeStyle = 'rgba(70,42,16,0.55)'; x.lineWidth = 3;
      for (var j = 0; j <= 12; j++) { x.beginPath(); x.moveTo(0, j * h / 12); x.lineTo(w, j * h / 12); x.stroke(); }
      x.strokeStyle = 'rgba(255,236,190,0.35)'; x.lineWidth = 1.5;
      for (var k = 0; k <= 24; k++) { x.beginPath(); x.moveTo(k * w / 24 + 5, 0); x.lineTo(k * w / 24 + 5, h); x.stroke(); }
    }) });

    // ---- 腿 + 蹼足 ----
    function leg(sx) {
      var l = G(lift, 0.155 * sx, 0.44, 0);
      M(l, cyl(0.080, 0.066, 0.20, 12), mClothD, 0, -0.10, 0);
      M(l, box(0.05, 0.045, 0.02), mCloth, -0.058 * sx, -0.12, 0.062).rotation.z = 0.25;
      var sh = G(l, 0, -0.20, 0);
      M(sh, cap(0.045, 0.15, 10), mSkin, 0, -0.09, 0);
      var foot = M(sh, sph(0.5, 12, 10), mSkinD, 0, -0.215, 0.05, 0.125, 0.058, 0.24);
      for (var t = -1; t <= 1; t++) {
        M(sh, sph(0.5, 8, 6), mSkin, t * 0.046, -0.226, 0.165 + (t === 0 ? 0.018 : 0), 0.044, 0.036, 0.08);
        var cl = M(sh, cone(0.016, 0.05, 5), mClaw, t * 0.046, -0.234, 0.216 + (t === 0 ? 0.018 : 0)); cl.rotation.x = 1.8;
      }
      return { l: l, s: sh };
    }
    var lgL = leg(-1), lgR = leg(1);

    // ---- 躯干（髋为轴）----
    var body = G(lift, 0, 0.52, 0);
    lathe(body, mSkin, [[0.15, -0.06], [0.215, 0.02], [0.245, 0.14], [0.235, 0.26], [0.18, 0.37], [0.10, 0.42]], 22, 0, 0, 1, 1, 0.82);
    // 浅色腹甲 + 腹纹
    M(body, sph(0.5, 16, 12), mBelly, 0, 0.16, 0.118, 0.34, 0.36, 0.12);
    [0.09, 0.16, 0.23].forEach(function (yy) { M(body, box(0.19 - (yy - 0.09) * 0.5, 0.010, 0.012), mSkinD, 0, yy, 0.182).rotation.x = -0.12; });
    // 草绳腰带
    M(body, cyl(0.193, 0.205, 0.038, 20, true), mStrawD, 0, 0.005, 0).scale.z = 0.82;
    M(body, sph(0.032, 10, 8), mStrawD, -0.05, 0.0, 0.165, 1.2, 0.9, 0.7);
    // 蓑衣：两层草披肩
    lathe(body, mStrawD, [[0.24, 0.16], [0.275, 0.26], [0.30, 0.35], [0.21, 0.42], [0.10, 0.44]], 22, 0, 0, 1, 1, 0.86);
    var matS = [mStraw, mStrawL, mStrawD];
    for (var i = 0; i < 18; i++) {
      var a = i / 18 * Math.PI * 2 + 0.12, r = 0.295 + (i % 3) * 0.008;
      lock(body, matS[i % 3], 0.20 + (i % 4) * 0.035, 0.062, 0.014, Math.sin(a) * r, 0.355, Math.cos(a) * r * 0.86, -0.24 * Math.cos(a), a, 0.24 * Math.sin(a));
    }
    for (var i2 = 0; i2 < 14; i2++) {
      var a2 = i2 / 14 * Math.PI * 2 + 0.34, r2 = 0.262;
      lock(body, matS[(i2 + 1) % 3], 0.15 + (i2 % 3) * 0.03, 0.055, 0.013, Math.sin(a2) * r2, 0.275, Math.cos(a2) * r2 * 0.86, -0.22 * Math.cos(a2), a2, 0.22 * Math.sin(a2));
    }
    // 肩头草垫
    [-1, 1].forEach(function (sx) { M(body, sph(0.5, 10, 8), mStrawD, sx * 0.205, 0.375, 0, 0.17, 0.08, 0.16); });

    // ---- 双臂（肩为轴 → 前臂 fore）----
    function arm(sx) {
      var a = G(body, 0.232 * sx, 0.355, 0);
      M(a, sph(0.062, 12, 10), mSkin, 0, 0, 0);
      M(a, cap(0.040, 0.17, 10), mSkin, 0.004 * sx, -0.12, 0);
      lock(a, mStraw, 0.12, 0.075, 0.02, 0.035 * sx, 0.01, 0.02, 0, 0, 0.35 * sx);
      var f = G(a, 0, -0.24, 0);
      M(f, sph(0.046, 10, 8), mSkin, 0, 0, 0);
      M(f, cap(0.036, 0.16, 10), mSkin, 0, -0.10, 0);
      // 掌 + 三指 + 蹼 + 爪
      M(f, sph(0.5, 12, 10), mSkinD, 0, -0.215, 0.008, 0.085, 0.09, 0.052);
      [-1, 0, 1].forEach(function (t) {
        var fx = t * 0.030;
        var fg = G(f, fx, -0.24, 0.012);
        M(fg, cap(0.013, t === 0 ? 0.075 : 0.060, 6), mSkin, 0, -0.035, 0.006).rotation.x = -0.30;
        M(fg, cap(0.011, 0.045, 6), mSkinD, 0, -0.088 - (t === 0 ? 0.012 : 0), 0.028).rotation.x = -0.85;
        var cl = M(fg, cone(0.014, 0.045, 5), mClaw, 0, -0.125 - (t === 0 ? 0.014 : 0), 0.052); cl.rotation.x = -1.7;
      });
      // 蹼（指间薄片）
      M(f, box(0.07, 0.03, 0.008), mSkinD, 0, -0.30, 0.035).rotation.x = -0.6;
      var th = M(f, cap(0.013, 0.045, 6), mSkin, -0.046 * sx, -0.225, 0.012); th.rotation.z = 0.95 * sx; th.rotation.x = -0.4;
      return { a: a, f: f };
    }
    var amL = arm(-1), amR = arm(1);

    // ---- 头（挂在躯干上）----
    var head = G(body, 0, 0.40, 0.035);
    head.scale.setScalar(1.06);
    M(head, sph(0.125, 22, 16), mSkin, 0, 0, 0, 1.05, 1.0, 0.98);
    M(head, sph(0.5, 14, 10), mSkin, 0, -0.070, 0.028, 0.21, 0.14, 0.17);
    var fc = face(head, mSkin, { fem: false, iris: 0xffb23a, glow: true, glowEI: 1.8, white: 0xfff4d8, ew: 0.064, eh: 0.060, eyeGap: 0.047, eyeY: 0.010, eyeZ: 0.108, browCol: 0x18344f, browTilt: 0.02, browW: 0.062, lashCol: 0x12243a, mouth: 0x243350, mouthW: 0.050, mouthY: -0.056 });
    // 咧嘴 + 小虎牙
    M(head, sph(0.5, 12, 6), mat(0x1a2844, { r: 0.85 }), 0, -0.054, 0.116, 0.125, 0.036, 0.03);
    [-1, 1].forEach(function (sx) {
      var fang = M(head, cone(0.014, 0.050, 6), mTooth, sx * 0.038, -0.047, 0.128); fang.rotation.x = 0.10;
      rot(M(head, sph(0.5, 8, 6), mat(0x2a568a, { r: 0.6 }), sx * 0.056, 0.070, 0.108, 0.036, 0.024, 0.012), 0, 0, sx * 0.4);
    });
    // 鳍耳
    [-1, 1].forEach(function (sx) {
      var e = M(head, cone(0.042, 0.12, 6), mSkinD, sx * 0.140, 0.005, -0.012, 1, 1, 0.42); e.rotation.z = -sx * 1.25; e.rotation.x = -0.25;
      M(head, sph(0.5, 8, 6), mSkin, sx * 0.126, 0.005, 0.002, 0.04, 0.06, 0.02);
    });
    // 小角芽（魈）
    [-1, 1].forEach(function (sx) {
      var h1 = M(head, cone(0.024, 0.095, 6), mat(0x2c4f78, { r: 0.5 }), sx * 0.062, 0.128, 0.0, 1, 1, 0.84); h1.rotation.z = -sx * 0.35; h1.rotation.x = -0.20;
      var h2 = M(head, cone(0.014, 0.05, 5), mat(0x2c4f78, { r: 0.5 }), sx * 0.086, 0.168, -0.01); h2.rotation.z = -sx * 0.85;
    });

    // ---- 竹斗笠（挂在头上，微歪）----
    var hat = G(head, 0, 0.055, 0.0);
    hat.rotation.x = -0.08; hat.rotation.z = 0.06;
    lathe(hat, mHat, [[0.001, 0.300], [0.035, 0.282], [0.16, 0.16], [0.30, 0.040], [0.378, -0.022]], 28, 0, 0);
    lathe(hat, mat(0x7e5d35, { r: 0.9, ds: true }), [[0.001, 0.278], [0.16, 0.145], [0.355, 0.010]], 28, 0, 0, 1, 1, 1, 0, Math.PI * 2);
    var rim = M(hat, tor(0.376, 0.014, 40, 8), mStrawD, 0, -0.022, 0); rim.rotation.x = Math.PI / 2;
    var rim2 = M(hat, tor(0.30, 0.008, 36, 6), mStrawL, 0, 0.041, 0); rim2.rotation.x = Math.PI / 2;
    M(hat, sph(0.034, 12, 10), mStrawD, 0, 0.318, 0, 1, 0.8, 1);
    // 笠沿垂下的四缕雨珠
    var drips = [];
    [[0.22, 0.02, 0.20, 0.05], [-0.16, 0.02, 0.26, 0.045], [0.30, 0.0, -0.08, 0.04], [-0.26, 0.01, 0.06, 0.042]].forEach(function (d) {
      var dr = M(hat, sph(0.5, 8, 8), mDrop, d[0], d[1] - 0.03, d[2], d[3], d[3] * 1.7, d[3]);
      drips.push(dr);
    });
    // 斗笠系带（两缕细绳沿颊而下）
    [-1, 1].forEach(function (sx) { rod(hat, [sx * 0.30, 0.01, 0.0], [sx * 0.115, -0.10, 0.045], 0.006, mStrawD, 5); });

    var eyes = [fc.eyeL, fc.eyeR];
    return {
      kind: 'xiao', root: root, body: body, head: head, armL: amL.a, armR: amR.a, foreL: amL.f, foreR: amR.f,
      legL: lgL.l, legR: lgR.l, shinL: lgL.s, shinR: lgR.s, eyes: eyes, drips: drips, hover: false, baseY: baseY,
      mats: collectMats(root),
      cfg: { name: '雨魈', hp: 3, speed: 2.35, dmg: 12, range: 1.45, aggro: 5.6 }, sk: { name: '扑咬', pre: 0.30, cd: 3.5, dmg: 9, range: 2.6, kind: 'lunge' }
    };
  }

  // ==========================================================================
  // 6. san · 伞魅 —— 红嫁衣女鬼，擎一柄描金红油纸伞（浮空，裙下化纸绦）
  // ==========================================================================
  function makeSan() {
    var root = new T.Group(), baseY = 0.06, lift = G(root, 0, -baseY, 0);
    var mSkin = mat(0xece2dc, { r: 0.55 });
    var mRed = mat(0x8e2230, { r: 0.68, ds: true }), mRedD = mat(0x5a121e, { r: 0.7, ds: true }), mRedL = mat(0xb53a44, { r: 0.66, ds: true });
    var mCream = mat(0xeddcc4, { r: 0.8, ds: true }), mGold = mat(0xe8c474, { r: 0.32, m: 0.65 });
    var mHair = mat(0x121216, { r: 0.42, ds: true }), mHairHi = mat(0x2b2b36, { r: 0.38, ds: true });
    var mWood = mat(0x3a1f1c, { r: 0.5, m: 0.2 }), mJade = mat(0x8fd6b8, { r: 0.25, m: 0.1, e: 0x2f9b7a, ei: 0.35 });
    var mEye = mat(0xd03a48, { r: 0.3, e: 0xd0303e, ei: 1.7 }), mTooth = mat(0xf2ece0, { r: 0.5 });
    var mPaper = mat(0xf3e6cf, { r: 0.85, ds: true });

    // 油纸伞面贴图：朱红纸 + 墨骨 + 金边 + 白梅
    var umbMap = tex(512, 256, function (x, w, h) {
      var g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#b02a33'); g.addColorStop(0.55, '#8c1f2b'); g.addColorStop(1, '#5d1220');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
      // 纸纤维
      for (var i = 0; i < 260; i++) { x.strokeStyle = 'rgba(255,210,170,' + (0.03 + Math.random() * 0.07) + ')'; x.lineWidth = 1; var yy = Math.random() * h; x.beginPath(); x.moveTo(Math.random() * w, yy); x.lineTo(Math.random() * w, yy + (Math.random() * 14 - 7)); x.stroke(); }
      // 墨骨（纵向，对应伞骨）
      x.strokeStyle = 'rgba(40,10,12,0.55)'; x.lineWidth = 3;
      for (var k = 0; k < 16; k++) { var xx = k / 16 * w + 8; x.beginPath(); x.moveTo(xx, 8); x.lineTo(xx, h); x.stroke(); }
      // 近伞沿金边 + 云纹
      x.fillStyle = 'rgba(232,196,116,0.95)'; x.fillRect(0, h - 26, w, 7); x.fillRect(0, h - 15, w, 2.5);
      x.strokeStyle = 'rgba(232,196,116,0.75)'; x.lineWidth = 2.4;
      for (var c = 0; c < 16; c++) { var cx = c / 16 * w + 16, cy = 58; x.beginPath(); x.arc(cx, cy, 12, Math.PI * 0.2, Math.PI * 1.5); x.stroke(); x.beginPath(); x.arc(cx + 10, cy + 10, 8, Math.PI * 0.1, Math.PI * 1.2); x.stroke(); }
      // 白梅与金枝（两朵）
      function blossom(bx, by, s) {
        x.strokeStyle = 'rgba(60,24,18,0.9)'; x.lineWidth = 3; x.beginPath(); x.moveTo(bx - 34 * s, by + 34 * s); x.quadraticCurveTo(bx - 8 * s, by + 8 * s, bx + 30 * s, by - 30 * s); x.stroke();
        for (var p = 0; p < 5; p++) { var an = p / 5 * Math.PI * 2 - 0.3; x.fillStyle = 'rgba(255,238,230,0.95)'; x.beginPath(); x.ellipse(bx + Math.cos(an) * 13 * s, by + Math.sin(an) * 13 * s, 10 * s, 6.5 * s, an, 0, 6.3); x.fill(); }
        x.fillStyle = 'rgba(232,196,116,1)'; x.beginPath(); x.arc(bx, by, 4.5 * s, 0, 6.3); x.fill();
        for (var b = 0; b < 5; b++) { var a2 = b / 5 * Math.PI * 2 + 0.4; x.beginPath(); x.arc(bx + 40 * s + Math.cos(a2) * 12 * s, by - 18 * s + Math.sin(a2) * 12 * s, 8 * s, 0, 6.3); x.fill(); }
      }
      blossom(w * 0.25, h * 0.42, 1.0); blossom(w * 0.72, h * 0.50, 0.9);
    });
    var mCanopy = mat(0xffffff, { r: 0.62, ds: true, map: umbMap, e: 0x3a0d12, ei: 0.35 });

    // ---- 浮空裙摆（裙下化纸绦）----
    lathe(lift, mCream, [[0.335, 0.30], [0.30, 0.44], [0.242, 0.64], [0.198, 0.84], [0.170, 1.0]], 20, 14, 0.03);
    lathe(lift, mRed, [[0.415, 0.26], [0.368, 0.42], [0.288, 0.65], [0.212, 0.86], [0.172, 1.02]], 24, 12, 0.05);
    lathe(lift, mRedD, [[0.418, 0.26], [0.405, 0.32], [0.368, 0.42]], 24, 12, 0.05);
    var hem = M(lift, tor(0.412, 0.010, 46, 8), mGold, 0, 0.266, 0); hem.rotation.x = Math.PI / 2;
    // 裙下纸绦（一圈长短不齐，漂浮）
    for (var i = 0; i < 14; i++) {
      var a = i / 14 * Math.PI * 2 + 0.2, r = 0.385 + (i % 3) * 0.012;
      var mm = i % 3 === 0 ? mPaper : (i % 3 === 1 ? mRedD : mRedL);
      lock(lift, mm, 0.16 + (i % 4) * 0.055, 0.062, 0.012, Math.sin(a) * r, 0.265, Math.cos(a) * r, -0.16 * Math.cos(a), a, 0.16 * Math.sin(a));
    }

    var body = G(lift, 0, 0, 0);
    // ---- 上襦（红嫁衣 + 金领缘）----
    lathe(body, mRed, [[0.170, 1.0], [0.176, 1.12], [0.19, 1.30], [0.196, 1.38], [0.128, 1.44], [0.062, 1.452]], 24, 0, 0, 1, 1, 0.66);
    [-1, 1].forEach(function (sx) {
      rot(M(body, box(0.030, 0.20, 0.022), mCream, sx * 0.036, 1.375, 0.106), -0.08, 0, -sx * 0.42);
      rot(M(body, box(0.022, 0.225, 0.018), mGold, sx * 0.054, 1.368, 0.104), -0.08, 0, -sx * 0.42);
    });
    // 腰带 + 金扣 + 垂饰
    M(body, cyl(0.180, 0.186, 0.075, 22, true), mGold, 0, 1.02, 0).scale.z = 0.68;
    M(body, box(0.07, 0.06, 0.026), mRedD, 0, 1.02, 0.126);
    M(body, tor(0.028, 0.009, 18, 6), mJade, 0.135, 0.94, 0.10);
    M(body, cyl(0.004, 0.004, 0.08, 6), mGold, 0.135, 0.985, 0.10);
    lock(body, mGold, 0.30, 0.05, 0.014, 0.135, 0.905, 0.10, 0, 0, 0.05);
    // 肩
    M(body, sph(0.056, 12, 10), mRed, -0.182, 1.37, 0, 1, 0.93, 0.9);
    M(body, sph(0.056, 12, 10), mRed, 0.182, 1.37, 0, 1, 0.93, 0.9);

    // ---- 双臂：左垂广袖；右臂前抬执伞 ----
    function arm(sx, raise) {
      var a = G(body, 0.19 * sx, 1.36, 0);
      if (raise) { a.rotation.x = -0.62; a.rotation.z = -0.10; } else { a.rotation.z = 0.09 * sx; }
      M(a, sph(0.056, 12, 10), mRed, 0, 0, 0);
      M(a, cyl(0.052, 0.115, 0.42, 16, true), mRed, 0.003 * sx, -0.235, 0);
      M(a, cyl(0.080, 0.122, 0.14, 16, true), mRedD, 0.003 * sx, -0.385, 0);
      var cuff = M(a, tor(0.114, 0.012, 26, 8), mGold, 0.003 * sx, -0.45, 0); cuff.rotation.x = Math.PI / 2;
      M(a, cyl(0.098, 0.108, 0.05, 16, true), mCream, 0.003 * sx, -0.438, 0);
      lock(a, mRedL, 0.32, 0.075, 0.014, 0.075 * sx, -0.45, 0.04, 0, 0, 0.22 * sx);
      lock(a, mRedD, 0.25, 0.06, 0.012, 0.032 * sx, -0.455, 0.065, 0, 0, 0.5 * sx);
      var f = G(a, 0, -0.45, 0);
      M(f, cap(0.028, 0.11, 10), mSkin, 0, -0.06, 0.01);
      M(f, sph(0.5, 12, 10), mSkin, 0, -0.145, 0.025, 0.072, 0.105, 0.052);
      M(f, cap(0.010, 0.04, 8), mSkin, -0.026 * sx, -0.13, 0.045).rotation.z = 0.55 * sx;
      return { a: a, f: f };
    }
    var amL = arm(-1, false), amR = arm(1, true);

    // ---- 油纸伞（canopy 组：整组绕 Y 自转；轴心在伞柄）----
    var canopy = G(body, 0.165, 1.56, 0.10);
    // 伞柄（自手边直达伞顶）
    M(canopy, cyl(0.017, 0.020, 1.20, 10), mWood, 0, -0.17, 0);
    [-0.62, -0.20, 0.18, 0.40].forEach(function (yy) { var r = M(canopy, tor(0.022, 0.006, 12, 6), mGold, 0, yy, 0); r.rotation.x = Math.PI / 2; });
    // 柄尾金套 + 红穗
    M(canopy, cyl(0.026, 0.022, 0.07, 10), mGold, 0, -0.79, 0);
    M(canopy, sph(0.028, 10, 8), mGold, 0, -0.83, 0);
    M(canopy, cone(0.030, 0.22, 8), mRedL, 0, -0.97, 0);
    // 伞面（纸面 + 内侧稍暗）
    var dome = lathe(canopy, mCanopy, [[0.001, 0.44], [0.07, 0.43], [0.21, 0.36], [0.42, 0.205], [0.62, 0.045], [0.745, -0.02]], 32, 0, 0);
    // 伞骨 16 根
    for (var k = 0; k < 16; k++) {
      var ak = k / 16 * Math.PI * 2;
      rod(canopy, [0, 0.435, 0], [Math.sin(ak) * 0.742, -0.018, Math.cos(ak) * 0.742], 0.007, mWood, 5);
    }
    var orim = M(canopy, tor(0.745, 0.011, 48, 8), mGold, 0, -0.02, 0); orim.rotation.x = Math.PI / 2;
    // 伞顶金葫芦 + 伞沿垂穗（八枚）
    M(canopy, sph(0.042, 12, 10), mGold, 0, 0.462, 0);
    M(canopy, cone(0.022, 0.09, 8), mGold, 0, 0.525, 0);
    for (var t2 = 0; t2 < 8; t2++) {
      var at = t2 / 8 * Math.PI * 2 + 0.39;
      var tg = G(canopy, Math.sin(at) * 0.742, -0.03, Math.cos(at) * 0.742);
      M(tg, cyl(0.004, 0.004, 0.07, 5), mGold, 0, -0.04, 0);
      M(tg, sph(0.018, 8, 6), mGold, 0, -0.085, 0);
      M(tg, cone(0.020, 0.12, 6), t2 % 2 ? mRedL : mCream, 0, -0.16, 0);
    }

    // ---- 头 ----
    M(body, cyl(0.038, 0.046, 0.12, 12), mSkin, 0, 1.455, 0);
    var head = G(body, 0, 1.54, 0.028);
    head.scale.setScalar(1.10);
    M(head, sph(0.115, 20, 16), mSkin, 0, 0, 0, 0.94, 1.05, 0.96);
    var fc = face(head, mSkin, { fem: true, socket: true, glow: true, iris: 0xd23a48, glowEI: 1.7, ew: 0.058, eh: 0.060, lashCol: 0x140a0d, browCol: 0x1e1216, browTilt: 0.08, mouth: 0xa1222e, mouthW: 0.026 });
    // 眼尾一点绯（嫁衣妆，不是腮红）
    [-1, 1].forEach(function (sx) { rot(M(head, sph(0.5, 8, 6), mat(0x8e2632, { r: 0.7 }), sx * 0.072, 0.020, 0.098, 0.034, 0.012, 0.012), 0, 0, sx * 0.45); });
    // 黑长发
    hairShell(head, mHair, mHairHi, { len: 0.58, tilt: -0.30 });
    var bangCfg = [[-0.088, 0.066, 0.070, 0.032, 0.34], [-0.060, 0.084, 0.082, 0.036, 0.20], [-0.026, 0.092, 0.080, 0.036, 0.08], [0.006, 0.094, 0.076, 0.034, -0.04], [0.040, 0.090, 0.086, 0.036, -0.16], [0.068, 0.080, 0.074, 0.034, -0.28], [0.090, 0.066, 0.066, 0.030, -0.38]];
    bangCfg.forEach(function (b, i) { lock(head, i % 2 ? mHairHi : mHair, b[2], b[3], 0.016, b[0], b[1], 0.086, -0.36, 0, b[4]); });
    // 两缕极长鬓发（垂到腰）
    [-1, 1].forEach(function (sx) { lock(head, mHair, 0.50, 0.036, 0.018, sx * 0.104, 0.020, 0.042, -0.04, 0, sx * 0.05); });
    // 后发长垂
    [[-0.068, -0.045, -0.090, 0.62, 0.066, 0.05], [-0.034, -0.055, -0.110, 0.76, 0.074, 0.02], [0.004, -0.058, -0.116, 0.84, 0.078, 0.0], [0.042, -0.055, -0.110, 0.74, 0.074, -0.02], [0.072, -0.045, -0.088, 0.60, 0.062, -0.06]].forEach(function (b, i) {
      lock(head, i % 2 ? mHair : mHairHi, b[3], b[4], 0.032, b[0], b[1], b[2], 0.08, 0, b[5]);
    });
    // 金凤钗 + 红花 + 垂珠步摇
    M(head, sph(0.048, 14, 10), mHair, 0, 0.108, -0.060, 1.15, 0.9, 1.0);
    var pin = M(head, cyl(0.006, 0.003, 0.26, 6), mGold, 0.0, 0.160, -0.040); pin.rotation.z = Math.PI / 2; pin.rotation.y = 0.28;
    var phoenix = G(head, 0.085, 0.168, 0.030);
    for (var f2 = 0; f2 < 3; f2++) { var fc2 = M(phoenix, cone(0.014, 0.075, 5), mGold, f2 * 0.018 - 0.018, 0.02 + f2 * 0.008, 0); fc2.rotation.z = -0.5 + f2 * 0.5; fc2.rotation.x = 0.3; }
    M(phoenix, sph(0.018, 8, 6), mRedL, 0, 0, 0.006);
    // 右侧红花
    for (var p2 = 0; p2 < 5; p2++) { var an2 = p2 / 5 * Math.PI * 2; M(head, sph(0.018, 8, 6), mRedL, -0.082 + Math.cos(an2) * 0.022, 0.104 + Math.sin(an2) * 0.022, 0.040, 1, 1, 0.55); }
    M(head, sph(0.012, 8, 6), mGold, -0.082, 0.104, 0.050);
    // 步摇：两串垂珠
    [-1, 1].forEach(function (sx) {
      rod(head, [sx * 0.108, 0.095, 0.005], [sx * 0.128, -0.085, 0.02], 0.003, mGold, 4);
      M(head, sph(0.013, 8, 6), mRedL, sx * 0.128, -0.095, 0.02);
      M(head, cone(0.012, 0.05, 6), mGold, sx * 0.128, -0.135, 0.02);
    });

    // ---- 身后飘尾（2 红绸 + 2 束发；供动画轻摆）----
    var tails = [];
    [-1, 1].forEach(function (sx) {
      var tg = G(body, sx * 0.07, 1.0, -0.14); tg.rotation.x = 0.28; tg.rotation.z = sx * 0.10;
      ribbon(tg, sx < 0 ? mRedL : mRed, 0.72, 0.07, 0.07, 0, 0, 0, 0, 0, 0, sx);
      ribbon(tg, mCream, 0.58, 0.035, 0.05, sx * 0.035, 0, 0.004, 0, 0, 0, 1 + sx);
      tails.push(tg);
    });
    [-1, 1].forEach(function (sx) {
      var hg = G(head, sx * 0.055, 0.02, -0.11); hg.rotation.x = 0.22;
      lock(hg, mHair, 0.55, 0.05, 0.024, 0, 0, 0, 0, 0, 0);
      lock(hg, mHairHi, 0.42, 0.03, 0.016, sx * 0.02, 0, 0.01, 0, 0, sx * 0.08);
      tails.push(hg);
    });

    return {
      kind: 'san', root: root, body: body, head: head, armL: amL.a, armR: amR.a, foreL: amL.f, foreR: amR.f,
      legL: null, legR: null, shinL: null, shinR: null, eyes: [fc.eyeL, fc.eyeR], hover: true, baseY: baseY,
      canopy: canopy, tails: tails, mats: collectMats(root),
      cfg: { name: '伞魅', hp: 4, speed: 1.95, dmg: 16, range: 1.7, aggro: 6.2 }, sk: { name: '掷土块', pre: 0.40, cd: 4.0, dmg: 5, range: 8.0, minR: 3.0, kind: 'throw' }
    };
  }

  // ==========================================================================
  // 7. shi · 石敢当 —— 青石镇山石灵（2.1m 巨躯 / 苔痕 / 琥珀符文 / 石狮面 / 镇符）
  // ==========================================================================
  function makeShi() {
    var root = new T.Group(), baseY = 0.15, lift = G(root, 0, -baseY, 0);
    var mStone = mat(0x7d8179, { r: 0.93, fs: true }), mStoneD = mat(0x555a54, { r: 0.95, fs: true }), mStoneL = mat(0x9aa096, { r: 0.9, fs: true });
    var mMoss = mat(0x4f6c3c, { r: 0.95, fs: true }), mGrass = mat(0x6f8f4a, { r: 0.9, fs: true });
    var mGlow = mat(0xff9a3c, { r: 0.3, e: 0xff7418, ei: 1.7 });
    var mCrack = mat(0x2c2f2b, { r: 0.95 }), mTooth = mat(0xd9d2b8, { r: 0.6 });
    var mTalis = mat(0xffffff, { r: 0.85, ds: true, map: tex(128, 256, function (x, w, h) {
      var g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#f6e6a8'); g.addColorStop(1, '#e2c877');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
      x.strokeStyle = '#a3271f'; x.lineWidth = 6; x.strokeRect(8, 8, w - 16, h - 16);
      x.fillStyle = '#a3271f'; x.textAlign = 'center'; x.textBaseline = 'middle';
      x.font = 'bold 62px "Noto Serif CJK SC", "Noto Sans CJK SC", serif';
      x.fillText('石', w / 2, 62); x.fillText('敢', w / 2, 130); x.fillText('當', w / 2, 198);
      x.font = 'bold 18px serif'; x.fillText('镇', 24, 232); x.fillText('山', w - 24, 30);
    }) });

    // ---- 腿（巨石柱 + 石板脚 + 三趾）----
    function leg(sx) {
      var l = G(lift, 0.33 * sx, 0.72, 0);
      M(l, dode(0.23, 0), mStone, 0.01 * sx, -0.14, 0, 1.0, 1.22, 1.05).rotation.y = sx * 0.4;
      M(l, sph(0.5, 10, 8), mMoss, 0.11 * sx, -0.08, 0.17, 0.22, 0.10, 0.14);
      M(l, dode(0.13, 0), mStoneD, -0.03 * sx, -0.31, 0.07);
      var sh = G(l, 0, -0.32, 0);
      M(sh, ico(0.21, 0), mStoneD, 0, -0.16, 0, 1.0, 1.15, 1.02).rotation.y = sx * 0.7;
      M(sh, box(0.036, 0.20, 0.036), mCrack, 0.07 * sx, -0.14, 0.20).rotation.z = 0.35;
      // 石板大脚
      var ft = M(sh, dode(0.30, 0), mStoneL, 0, -0.30, 0.08, 0.80, 0.36, 1.08);
      for (var t = -1; t <= 1; t++) M(sh, dode(0.085, 0), mStone, t * 0.115, -0.345, 0.34 + (t === 0 ? 0.04 : 0), 1.05, 0.85, 1.15);
      return { l: l, s: sh };
    }
    var lgL = leg(-1), lgR = leg(1);

    // ---- 躯干（以地为轴：受击/蓄力整体后仰）----
    var body = G(lift, 0, 0, 0);
    // 胯部与腰封
    M(body, dode(0.42, 0), mStoneD, 0, 0.80, 0, 1.05, 0.55, 0.84);
    M(body, cyl(0.44, 0.47, 0.14, 10), mStone, 0, 0.82, 0, 1, 1, 0.8);
    // 镇符（黄纸朱砂，垂于腰前）
    var talis = M(body, new T.PlaneGeometry(0.16, 0.34), mTalis, 0.0, 0.64, 0.365); talis.rotation.x = -0.10;
    M(body, cyl(0.006, 0.006, 0.08, 5), mat(0xa3271f, { r: 0.7 }), 0.0, 0.815, 0.37);
    // 巨岩胸身
    lathe(body, mStone, [[0.36, 0.78], [0.48, 0.96], [0.55, 1.20], [0.50, 1.44], [0.36, 1.58], [0.22, 1.64]], 10, 0, 0, 1, 1, 0.78);
    // 胸甲石板 + 肩岩
    M(body, dode(0.34, 0), mStoneL, 0, 1.27, 0.28, 1.24, 0.92, 0.50).rotation.y = 0.3;
    M(body, dode(0.30, 0), mStoneL, -0.53, 1.46, 0.0, 1.05, 1.0, 0.95).rotation.y = 0.5;
    M(body, dode(0.30, 0), mStoneL, 0.53, 1.46, 0.0, 1.05, 1.0, 0.95).rotation.y = 0.9;
    M(body, dode(0.17, 0), mStone, -0.50, 1.60, 0.06, 1.0, 0.8, 0.9);
    // 苔痕
    M(body, ico(0.20, 1), mMoss, -0.36, 1.60, 0.14, 1.1, 0.35, 0.8);
    M(body, ico(0.16, 0), mMoss, 0.42, 1.36, 0.26, 1.0, 0.42, 0.55);
    M(body, ico(0.14, 0), mMoss, 0.10, 1.02, 0.42, 1.2, 0.4, 0.4);
    // 草簇
    [[-0.30, 1.68, 0.10], [-0.42, 1.63, 0.02], [0.34, 1.64, 0.06]].forEach(function (g) {
      for (var k = -1; k <= 1; k++) { var bl = M(body, cone(0.018, 0.10, 4), mGrass, g[0] + k * 0.03, g[1] + 0.05, g[2]); bl.rotation.z = k * 0.35; }
    });
    // 琥珀符文裂纹（胸口 5 段折线）
    [[-0.12, 1.28, 0.445, 0.30, 0.20], [-0.03, 1.18, 0.452, -0.45, 0.13], [0.09, 1.08, 0.452, 0.55, 0.14], [0.15, 1.34, 0.440, -0.25, 0.12], [-0.20, 1.12, 0.430, 0.70, 0.10]].forEach(function (r) {
      var m = M(body, box(0.028, r[4], 0.02), mGlow, r[0], r[1], r[2]); m.rotation.z = r[3];
    });
    // 深色石缝
    [[-0.28, 1.06, 0.40, 0.25, 0.26], [0.30, 1.20, 0.38, -0.4, 0.30], [0.0, 0.90, 0.40, 0.15, 0.20]].forEach(function (r) {
      var m = M(body, box(0.022, r[4], 0.02), mCrack, r[0], r[1], r[2]); m.rotation.z = r[3];
    });

    // ---- 双臂（肩为轴 → 前臂 fore；石拳 + 发光指缝）----
    function arm(sx) {
      var a = G(body, 0.55 * sx, 1.42, 0);
      M(a, ico(0.25, 0), mStoneL, 0, 0, 0, 1.05, 1.0, 0.95).rotation.y = sx * 0.8;
      M(a, dode(0.19, 0), mStone, 0.02 * sx, -0.27, 0, 0.92, 1.35, 1.0).rotation.y = sx * 1.3;
      M(a, ico(0.12, 0), mMoss, 0.14 * sx, -0.10, 0.12, 1.0, 0.5, 0.7);
      var f = G(a, 0, -0.50, 0);
      M(f, ico(0.22, 0), mStoneD, 0, -0.20, 0, 0.9, 1.35, 1.0).rotation.y = sx * 0.4;
      // 巨拳
      M(f, dode(0.27, 0), mStoneL, 0, -0.52, 0.02, 1.0, 0.95, 1.05).rotation.y = sx * 0.6;
      for (var k = -1.5; k <= 1.5; k++) M(f, dode(0.078, 0), mStone, k * 0.10, -0.60, 0.225 - Math.abs(k) * 0.02, 1.05, 1.0, 1.1);
      // 指缝琥珀光
      [-1, 0, 1].forEach(function (k) { M(f, box(0.016, 0.11, 0.02), mGlow, k * 0.10 + 0.0, -0.60, 0.292).rotation.z = 0.08 * k; });
      // 腕部石箍（暗色 + 符文）
      M(f, cyl(0.20, 0.21, 0.10, 8), mStoneD, 0, -0.06, 0).rotation.y = 0.4;
      return { a: a, f: f };
    }
    var amL = arm(-1), amR = arm(1);

    // ---- 头（石狮面：巨眉、方鼻、獠牙、石角、苔顶）----
    var head = G(body, 0, 1.66, 0.06);
    M(head, ico(0.265, 1), mStone, 0, 0.12, 0, 1.0, 0.96, 0.95).rotation.y = 0.35;
    // 额顶苔帽 + 草
    M(head, ico(0.20, 1), mMoss, -0.04, 0.345, 0.01, 1.25, 0.34, 1.05);
    [[-0.10, 0.40, 0.0], [0.03, 0.42, 0.04], [-0.20, 0.37, 0.05]].forEach(function (g) { var bl = M(head, cone(0.018, 0.09, 4), mGrass, g[0], g[1], g[2]); bl.rotation.z = g[0] * 2; });
    // 眉骨 + 斜压石眉（威而不怒：靠眉形与眼神）
    M(head, box(0.44, 0.085, 0.14), mStoneD, 0, 0.205, 0.205).rotation.x = -0.10;
    [-1, 1].forEach(function (sx) { var bm = M(head, box(0.17, 0.065, 0.10), mStoneL, sx * 0.105, 0.195, 0.265); bm.rotation.z = -sx * 0.26; });
    // 方鼻
    M(head, box(0.10, 0.135, 0.11), mStoneL, 0, 0.085, 0.285).rotation.x = 0.10;
    // 眼窝 + 琥珀瞳
    var eL = null, eR = null;
    [-1, 1].forEach(function (sx) {
      M(head, sph(0.5, 12, 10), mat(0x101210, { r: 0.95 }), sx * 0.102, 0.130, 0.236, 0.135, 0.092, 0.06);
      var pu = M(head, sph(0.5, 12, 10), mGlow, sx * 0.102, 0.130, 0.268, 0.064, 0.052, 0.03);
      if (sx < 0) eL = pu; else eR = pu;
    });
    // 石颚 + 阔口 + 齿 + 獠牙
    M(head, box(0.34, 0.13, 0.20), mStoneD, 0, -0.025, 0.155);
    M(head, box(0.21, 0.065, 0.06), mat(0x130f0d, { r: 0.95 }), 0, 0.012, 0.255);
    [-1.5, -0.5, 0.5, 1.5].forEach(function (k) { M(head, box(0.038, 0.050, 0.03), mTooth, k * 0.055, 0.032, 0.272).rotation.x = 0.05; });
    [-1, 1].forEach(function (sx) { var tusk = M(head, cone(0.038, 0.155, 6), mTooth, sx * 0.118, 0.028, 0.272); tusk.rotation.x = 0.20; tusk.rotation.z = -sx * 0.12; });
    // 石角（双叉）
    [-1, 1].forEach(function (sx) {
      var h1 = M(head, cone(0.078, 0.30, 6), mStoneD, sx * 0.20, 0.36, 0.0, 1, 1, 0.85); h1.rotation.z = -sx * 0.58; h1.rotation.x = -0.12;
      var h2 = M(head, cone(0.045, 0.16, 5), mStoneL, sx * 0.28, 0.40, 0.01); h2.rotation.z = -sx * 0.95;
      // 颊侧碎岩
      M(head, dode(0.075, 0), mStone, sx * 0.235, -0.03, 0.07, 1.0, 1.1, 0.9);
    });
    // 眉心符印（琥珀菱）
    var mark = M(head, octa(0.036), mGlow, 0, 0.285, 0.238); mark.scale.z = 0.38;
    // 侧颊裂纹
    [-1, 1].forEach(function (sx) { var cr = M(head, box(0.018, 0.13, 0.02), mCrack, sx * 0.20, 0.09, 0.195); cr.rotation.z = sx * 0.4; });

    return {
      kind: 'shi', root: root, body: body, head: head, armL: amL.a, armR: amR.a, foreL: amL.f, foreR: amR.f,
      legL: lgL.l, legR: lgR.l, shinL: lgL.s, shinR: lgR.s, eyes: [eL, eR], hover: false, baseY: baseY,
      mats: collectMats(root),
      cfg: { name: '石敢当', hp: 6, speed: 1.5, dmg: 22, range: 1.9, aggro: 6.6 }, sk: { name: '捶地', pre: 0.60, cd: 6.0, dmg: 12, range: 3.0, radius: 3.0, kb: 1.5, kind: 'slam' }
    };
  }

  // ==========================================================================
  // 8. deng · 灯笼魅 —— 竹骨纸灯化灵：暖光纸灯身 + 俏皮灯面 + 飘纸袖 + 五缕垂穗
  // ==========================================================================
  function makeDeng() {
    var root = new T.Group(), baseY = 0.10, lift = G(root, 0, -baseY, 0);
    var mBamboo = mat(0x4e2f1c, { r: 0.55, m: 0.1 }), mWoodD = mat(0x2e1a10, { r: 0.6 }), mGold = mat(0xe8bd62, { r: 0.3, m: 0.7 });
    var mRedP = mat(0xa8262e, { r: 0.8, ds: true }), mRedD = mat(0x6f1820, { r: 0.82, ds: true }), mCreamP = mat(0xf6e7c8, { r: 0.82, ds: true });
    var mGoldP = mat(0xf0c56a, { r: 0.7, m: 0.3, ds: true }), mHand = mat(0xfbe9cf, { r: 0.55 });
    var mDark = mat(0x2a1408, { r: 0.8 }), mTooth = mat(0xf5ecd8, { r: 0.5 }), mRed = mat(0xc2302e, { r: 0.5 });
    var mEye = mat(0xffc24a, { r: 0.3, e: 0xffb030, ei: 1.8 });

    // 灯笼纸贴图：暖黄纸 + 云纹 + 暗纹
    var paperMap = tex(256, 256, function (x, w, h) {
      var g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#ffd790'); g.addColorStop(0.5, '#ffe6ad'); g.addColorStop(1, '#f7b95e');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
      for (var i = 0; i < 200; i++) { x.strokeStyle = 'rgba(180,110,40,' + (0.04 + Math.random() * 0.08) + ')'; x.lineWidth = 1; var yy = Math.random() * h; x.beginPath(); x.moveTo(Math.random() * w, yy); x.lineTo(Math.random() * w, yy + (Math.random() * 16 - 8)); x.stroke(); }
      // 金云纹两圈
      x.strokeStyle = 'rgba(214,120,40,0.45)'; x.lineWidth = 3;
      for (var c = 0; c < 6; c++) { var cx = c / 6 * w + 20; [40, 116, 196].forEach(function (cy) { x.beginPath(); x.arc(cx, cy, 14, Math.PI * 0.15, Math.PI * 1.55); x.stroke(); x.beginPath(); x.arc(cx + 13, cy + 12, 9, Math.PI * 0.1, Math.PI * 1.3); x.stroke(); }); }
      // 上下暗边
      x.fillStyle = 'rgba(140,60,20,0.35)'; x.fillRect(0, 0, w, 10); x.fillRect(0, h - 12, w, 12);
    });
    var mLamp = new T.MeshStandardMaterial({ color: 0xffc46c, map: paperMap, emissive: 0xff7a20, emissiveIntensity: 1.5, roughness: 0.58, metalness: 0.0, side: T.DoubleSide });

    // 灯笼纸身（lamp：动画驱动其 emissiveIntensity）
    var body = G(lift, 0, 0.82, 0);
    var lampGeo = latheGeo([[0.085, -0.28], [0.195, -0.245], [0.275, -0.13], [0.305, 0.02], [0.285, 0.15], [0.205, 0.25], [0.095, 0.295]], 28);
    var lamp = new T.Mesh(lampGeo, mLamp); body.add(lamp);
    // 竹骨：五道横箍 + 八根纵骨
    [[-0.245, 0.197], [-0.13, 0.278], [0.02, 0.308], [0.15, 0.288], [0.25, 0.208]].forEach(function (b) {
      var ho = M(body, tor(b[1], 0.009, 36, 6), mBamboo, 0, b[0], 0); ho.rotation.x = Math.PI / 2;
    });
    for (var k = 0; k < 8; k++) {
      var ak = k / 8 * Math.PI * 2;
      var prof = [[0.09, -0.29], [0.20, -0.245], [0.28, -0.13], [0.31, 0.02], [0.29, 0.15], [0.21, 0.25], [0.10, 0.30]];
      var pts = prof.map(function (p) { return new T.Vector3(Math.sin(ak) * p[0], p[1], Math.cos(ak) * p[0]); });
      M(body, new T.TubeGeometry(new T.CatmullRomCurve3(pts), 14, 0.0065, 4, false), mBamboo, 0, 0, 0);
    }
    // 上下木盖 + 金箍 + 提环
    M(body, cyl(0.125, 0.15, 0.07, 14), mWoodD, 0, 0.325, 0);
    M(body, tor(0.135, 0.014, 24, 6), mGold, 0, 0.362, 0).rotation.x = Math.PI / 2;
    var ring = M(body, tor(0.055, 0.011, 20, 6), mGold, 0, 0.435, 0); ring.rotation.y = 0.0;
    M(body, cyl(0.15, 0.125, 0.065, 14), mWoodD, 0, -0.315, 0);
    M(body, tor(0.135, 0.014, 24, 6), mGold, 0, -0.35, 0).rotation.x = Math.PI / 2;
    var knob = M(body, cone(0.045, 0.08, 8), mGold, 0, -0.395, 0); knob.rotation.x = Math.PI;
    // 顶上一缕红绳（挂）
    rod(body, [0, 0.46, 0], [0, 0.56, 0], 0.008, mRed, 5);

    // 灯面（head：挂点在灯正面中心）
    var head = G(body, 0, 0.0, 0.292);
    // 眼：墨圈 + 金瞳 + 竖瞳（灯上画出来的灵目）
    var eyeL = null, eyeR = null;
    [-1, 1].forEach(function (sx) {
      var es = G(head, sx * 0.105, 0.052, 0);
      M(es, sph(0.5, 14, 10), mDark, 0, 0, 0.0, 0.165, 0.135, 0.03);
      M(es, sph(0.5, 12, 10), mat(0xfff3d6, { r: 0.5 }), 0, 0, 0.012, 0.128, 0.10, 0.024);
      var pu = M(es, sph(0.5, 12, 10), mEye, 0, 0, 0.022, 0.082, 0.088, 0.024);
      if (sx < 0) eyeL = pu; else eyeR = pu;
      rot(M(es, sph(0.5, 8, 8), mDark, 0, 0.002, 0.034, 0.020, 0.074, 0.016), 0, 0, 0.12 * sx);
      M(es, sph(0.5, 6, 6), mat(0xffffff, { r: 0.2, e: 0xffffff, ei: 0.8 }), -0.020 * sx, 0.030, 0.036, 0.022, 0.022, 0.012);
      // 上挑睫线 + 外眼角一点朱
      var lash = M(es, box(0.175, 0.022, 0.02), mDark, 0, 0.072, 0.006); lash.rotation.z = sx * 0.12;
      var wing2 = M(es, cone(0.016, 0.06, 5), mDark, sx * 0.088, 0.070, 0.004); wing2.rotation.z = -sx * 1.05;
      var rs = M(es, sph(0.5, 8, 6), mRed, sx * 0.082, 0.022, 0.008, 0.036, 0.016, 0.012); rs.rotation.z = sx * 0.55;
      // 眉（两道弯弯的金眉）
      var br = M(head, tor(0.055, 0.008, 14, 5, Math.PI), mGold, sx * 0.108, 0.148, 0.004); br.rotation.x = 0.12;
      // 眉尾朱点
      M(head, sph(0.5, 8, 6), mRed, sx * 0.170, 0.128, 0.0, 0.024, 0.014, 0.01);
    });
    // 嘴：弯弯笑口 + 小虎牙
    var smile = M(head, new T.TorusGeometry(0.065, 0.011, 6, 18, Math.PI), mDark, 0, -0.035, 0.006); smile.rotation.z = Math.PI;
    [-1, 1].forEach(function (sx) { var fg = M(head, cone(0.012, 0.034, 5), mTooth, sx * 0.036, -0.038, 0.016); fg.rotation.x = Math.PI; });
    // 额间金焰纹
    M(head, octa(0.028), mRed, 0, 0.165, 0.004).scale.z = 0.3;

    // 飘纸袖（armL / armR）
    function arm(sx) {
      var a = G(body, 0.305 * sx, 0.06, 0);
      M(a, sph(0.042, 10, 8), mGold, 0, 0.01, 0);
      M(a, cyl(0.028, 0.098, 0.30, 14, true), sx < 0 ? mRedP : mGoldP, 0.004 * sx, -0.165, 0);
      M(a, cyl(0.07, 0.102, 0.09, 14, true), mRedD, 0.004 * sx, -0.27, 0);
      var cf = M(a, tor(0.096, 0.011, 22, 6), mGold, 0.004 * sx, -0.316, 0); cf.rotation.x = Math.PI / 2;
      lock(a, mCreamP, 0.20, 0.045, 0.010, 0.07 * sx, -0.315, 0.03, 0, 0, 0.28 * sx);
      lock(a, mGoldP, 0.15, 0.035, 0.010, 0.025 * sx, -0.32, 0.05, 0, 0, 0.48 * sx);
      var f = G(a, 0, -0.32, 0);
      M(f, sph(0.038, 10, 8), mHand, 0, -0.03, 0.006);
      for (var t = -1; t <= 1; t++) { var fgr = M(f, cone(0.011, 0.055, 5), mHand, t * 0.020, -0.075, 0.010); fgr.rotation.x = Math.PI - 0.15; fgr.rotation.z = t * 0.15; }
      return { a: a, f: f };
    }
    var amL = arm(-1), amR = arm(1);

    // 五缕垂穗（tails：动画驱动轻轻摆动）
    var tails = [];
    for (var i = 0; i < 5; i++) {
      var tg = G(body, (i - 2) * 0.078, -0.36, 0);
      M(tg, cyl(0.005, 0.005, 0.06, 5), mGold, 0, -0.03, 0);
      M(tg, sph(0.028, 10, 8), mGold, 0, -0.075, 0);
      M(tg, cyl(0.022, 0.030, 0.045, 10), mRedP, 0, -0.112, 0);
      M(tg, cyl(0.012, 0.034, 0.20 + (i % 2) * 0.04, 10), i % 2 ? mRedP : mRedD, 0, -0.235, 0);
      M(tg, cone(0.020, 0.06, 8), mGoldP, 0, -0.365 - (i % 2) * 0.04, 0).rotation.x = Math.PI;
      tails.push(tg);
    }
    // 三点暖光尘
    var mSpark = mat(0xffe2a0, { r: 0.3, e: 0xffb84a, ei: 2.2 });
    M(body, sph(0.016, 6, 6), mSpark, 0.40, 0.26, 0.10); M(body, sph(0.012, 6, 6), mSpark, -0.38, 0.18, -0.08); M(body, sph(0.010, 6, 6), mSpark, 0.24, -0.06, 0.28);

    return {
      kind: 'deng', root: root, body: body, head: head, armL: amL.a, armR: amR.a, foreL: amL.f, foreR: amR.f,
      legL: null, legR: null, shinL: null, shinR: null, eyes: [eyeL, eyeR], hover: true, baseY: baseY,
      lamp: lamp, tails: tails, mats: collectMats(root),
      cfg: { name: '灯笼魅', hp: 3, speed: 2.05, dmg: 13, range: 1.55, aggro: 6.4 }, sk: { name: '灯焰', pre: 0.50, cd: 5.0, dmg: 7, range: 6.0, minR: 2.0, half: 0.61, burn: 1.0, tickDmg: 7, tickEvery: 0.5, kind: 'flame' }
    };
  }

  // ==========================================================================
  // 9. kite · 纸鸢煞 —— 竹骨纸鸢猛禽：朱金羽翼 / 琉璃目 / 三缕长尾鸢尾带
  // ==========================================================================
  function makeKite() {
    var root = new T.Group(), baseY = 0.35;
    var mPaperRed = mat(0xffffff, { r: 0.7, ds: true, map: tex(256, 256, function (x, w, h) {
      var g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#c23a30'); g.addColorStop(0.5, '#a52a28'); g.addColorStop(1, '#7c1a22');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
      // 金羽鳞
      for (var r = 0; r < 9; r++) for (var c = 0; c < 9; c++) {
        var cx = c * 30 + (r % 2 ? 15 : 0), cy = r * 28 + 10;
        x.strokeStyle = 'rgba(240,196,110,0.75)'; x.lineWidth = 2.2;
        x.beginPath(); x.arc(cx, cy, 15, 0.15 * Math.PI, 0.95 * Math.PI); x.stroke();
        x.fillStyle = 'rgba(255,214,140,0.16)'; x.beginPath(); x.arc(cx, cy, 13, 0, 6.3); x.fill();
      }
      // 中线竹骨墨线
      x.fillStyle = 'rgba(50,20,14,0.55)'; x.fillRect(w / 2 - 3, 0, 6, h);
      x.fillStyle = 'rgba(240,196,110,0.9)'; x.fillRect(0, 0, w, 8); x.fillRect(0, h - 8, w, 8);
    }) });
    var mPaperGold = mat(0xffffff, { r: 0.72, ds: true, map: tex(128, 128, function (x, w, h) {
      var g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#f3d38a'); g.addColorStop(1, '#d9a548');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
      x.strokeStyle = 'rgba(160,70,30,0.65)'; x.lineWidth = 3;
      for (var i = 0; i < 5; i++) { x.beginPath(); x.arc(w / 2, 30 + i * 20, 40, 0.15 * Math.PI, 0.85 * Math.PI); x.stroke(); }
    }) });
    var mCream = mat(0xf6ead0, { r: 0.75, ds: true }), mBamboo = mat(0x4e2f1c, { r: 0.55, m: 0.1 }), mGold = mat(0xe8bd62, { r: 0.3, m: 0.7 });
    var mRedP = mat(0xb52c2c, { r: 0.72, ds: true }), mRedD = mat(0x7a1b22, { r: 0.75, ds: true });
    var mEye = mat(0xffc24a, { r: 0.3, e: 0xffa62e, ei: 1.9 }), mDark = mat(0x1c100c, { r: 0.75 }), mBeak = mat(0xe2b055, { r: 0.4, m: 0.35 });

    // 翼面贴图（透明底，画成朱红金翎的纸鸢大翼）
    var wingMap = tex(512, 256, function (x, w, h) {
      x.clearRect(0, 0, w, h);
      // 翼形：内缘 (0,150) → 前缘上拱至翼尖 (500,40) → 后缘羽尖锯齿回到内缘
      x.beginPath();
      x.moveTo(4, 150);
      x.bezierCurveTo(120, 96, 300, 40, 498, 34);
      x.bezierCurveTo(470, 74, 430, 96, 404, 108);
      x.bezierCurveTo(438, 122, 438, 146, 386, 150);
      x.bezierCurveTo(412, 170, 400, 194, 340, 188);
      x.bezierCurveTo(356, 212, 330, 232, 270, 214);
      x.bezierCurveTo(276, 238, 238, 246, 190, 222);
      x.bezierCurveTo(160, 236, 108, 222, 84, 202);
      x.bezierCurveTo(52, 208, 20, 186, 4, 150);
      x.closePath();
      var g = x.createLinearGradient(0, 40, 500, 240); g.addColorStop(0, '#b92a2c'); g.addColorStop(0.55, '#cc4a30'); g.addColorStop(1, '#e9b256');
      x.fillStyle = g; x.fill(); x.strokeStyle = '#f6d896'; x.lineWidth = 5; x.stroke();
      x.save(); x.clip();
      // 翎羽分层（沿翼向后的弧形羽片）
      for (var i = 0; i < 9; i++) {
        var px = 40 + i * 52;
        x.strokeStyle = 'rgba(255,226,160,0.85)'; x.lineWidth = 4;
        x.beginPath(); x.moveTo(px, 70 + i * 4); x.quadraticCurveTo(px + 46, 150, px + 18, 236); x.stroke();
        x.strokeStyle = 'rgba(80,20,16,0.45)'; x.lineWidth = 2;
        x.beginPath(); x.moveTo(px + 14, 90 + i * 3); x.quadraticCurveTo(px + 56, 160, px + 34, 232); x.stroke();
        // 羽眼
        x.fillStyle = 'rgba(250,214,130,0.9)'; x.beginPath(); x.ellipse(px + 26, 150 + (i % 2) * 14, 9, 13, 0.3, 0, 6.3); x.fill();
        x.fillStyle = 'rgba(70,20,14,0.85)'; x.beginPath(); x.ellipse(px + 26, 150 + (i % 2) * 14, 4, 6.5, 0.3, 0, 6.3); x.fill();
      }
      // 前缘金线
      x.strokeStyle = 'rgba(246,214,140,0.95)'; x.lineWidth = 9;
      x.beginPath(); x.moveTo(4, 150); x.bezierCurveTo(120, 96, 300, 40, 498, 34); x.stroke();
      x.restore();
    });
    var mWing = new T.MeshStandardMaterial({ map: wingMap, transparent: true, alphaTest: 0.08, side: T.DoubleSide, roughness: 0.7, metalness: 0.04, emissive: 0x4a120e, emissiveIntensity: 0.35 });

    // ---- 鸢身（body 挂在 root 上方，中心约在 local y 0.92）----
    var body = G(root, 0, 0.92, 0);
    // 躯干（纸鸢鸟身）
    M(body, sph(0.5, 22, 14), mPaperRed, 0, 0, 0.02, 0.34, 0.50, 0.74);
    M(body, sph(0.5, 18, 12), mCream, 0, -0.035, 0.10, 0.25, 0.38, 0.58);
    M(body, sph(0.5, 16, 10), mPaperGold, 0, 0.04, 0.16, 0.30, 0.20, 0.42);
    // 竹骨：脊骨 + 横骨 + 两侧扎线
    rod(body, [0, 0.265, -0.52], [0, 0.25, 0.56], 0.013, mBamboo, 6);
    rod(body, [-0.20, 0.19, 0.0], [0.20, 0.19, 0.0], 0.012, mBamboo, 6);
    M(body, sph(0.032, 10, 8), mGold, 0, 0.19, 0.0);
    // 胸前金扎结 + 流苏
    M(body, sph(0.036, 10, 8), mGold, 0, 0.16, 0.30);
    M(body, cone(0.03, 0.16, 8), mRedP, 0.02, 0.07, 0.325);

    // ---- 首（鸢首：金喙、琉璃目、三翎冠、朱颊）----
    var head = G(body, 0, 0.21, 0.31);
    M(head, sph(0.5, 18, 14), mCream, 0, 0, 0, 0.30, 0.29, 0.33);
    M(head, sph(0.5, 16, 10), mPaperGold, 0, 0.075, -0.02, 0.28, 0.14, 0.28);
    // 金喙（上喙 + 下喙）
    var bk1 = M(head, cone(0.058, 0.24, 8), mBeak, 0, -0.005, 0.19); bk1.rotation.x = Math.PI / 2; bk1.scale.y = 0.78;
    var bk2 = M(head, cone(0.045, 0.15, 7), mDark, 0, -0.045, 0.15); bk2.rotation.x = Math.PI / 2; bk2.scale.y = 0.6;
    // 眼（暗眶 + 金琉璃瞳 + 竖瞳）
    var eyeL = null, eyeR = null;
    [-1, 1].forEach(function (sx) {
      M(head, sph(0.5, 12, 10), mDark, sx * 0.082, 0.030, 0.102, 0.115, 0.105, 0.045);
      M(head, sph(0.5, 12, 10), mat(0xfff2d2, { r: 0.5 }), sx * 0.082, 0.030, 0.114, 0.088, 0.080, 0.032);
      var pu = M(head, sph(0.5, 12, 10), mEye, sx * 0.082, 0.030, 0.126, 0.060, 0.064, 0.03);
      if (sx < 0) eyeL = pu; else eyeR = pu;
      rot(M(head, sph(0.5, 8, 8), mDark, sx * 0.082, 0.030, 0.140, 0.016, 0.054, 0.02), 0, 0, 0.1 * sx);
      // 朱眉纹 + 朱颊圆
      var bw = M(head, box(0.115, 0.036, 0.03), mRedP, sx * 0.086, 0.098, 0.096); bw.rotation.z = -sx * 0.42;
      M(head, sph(0.5, 10, 8), mRedP, sx * 0.108, -0.036, 0.086, 0.06, 0.05, 0.02);
    });
    // 三翎冠
    [[0, 0.14, 0.02, -0.15, 1.05], [-0.04, 0.13, -0.02, -0.55, 0.85], [0.04, 0.13, -0.02, 0.45, 0.85]].forEach(function (c2, i) {
      var lk = lock(head, i === 0 ? mRedP : mPaperGold, 0.28, 0.06, 0.016, c2[0], c2[1], c2[2], 1.05, 0, c2[3]);
    });
    M(head, sph(0.03, 10, 8), mGold, 0, 0.14, 0.04);

    // ---- 双翼（wingL / wingR：绕翼根 Z 摆；翼面向 ±X 展开并后掠）----
    var wingR = G(body, 0.115, 0.03, 0.0);
    var wingL = G(body, -0.115, 0.03, 0.0);
    wingR.rotation.y = 0.20; wingL.rotation.y = -0.20;
    var geoR = new T.PlaneGeometry(0.86, 0.50); geoR.translate(0.43, 0, 0);
    var mR = M(wingR, geoR, mWing, 0, -0.01, 0); mR.renderOrder = 1;
    var mL = M(wingL, geoR, mWing, 0, -0.01, 0); mL.scale.x = -1; mL.renderOrder = 1;
    // 翼前缘竹骨（沿前缘上拱）+ 翼尖金坠
    var sparR = new T.CatmullRomCurve3([new T.Vector3(0, 0.17, 0.0), new T.Vector3(0.38, 0.21, 0.0), new T.Vector3(0.80, 0.16, 0.0)]);
    M(wingR, new T.TubeGeometry(sparR, 12, 0.012, 5, false), mBamboo, 0, 0, 0);
    var sparL = new T.CatmullRomCurve3([new T.Vector3(0, 0.17, 0.0), new T.Vector3(-0.38, 0.21, 0.0), new T.Vector3(-0.80, 0.16, 0.0)]);
    M(wingL, new T.TubeGeometry(sparL, 12, 0.012, 5, false), mBamboo, 0, 0, 0);
    [wingR, wingL].forEach(function (wg, i) {
      var sx = i === 0 ? 1 : -1;
      M(wg, sph(0.036, 10, 8), mGold, sx * 0.80, 0.15, 0.01);
      lock(wg, mRedP, 0.22, 0.045, 0.010, sx * 0.81, 0.14, 0.01, 0, 0, -sx * 0.35);
      // 翼下三枚纸羽（叠层，增加立体羽缘）
      [0.30, 0.50, 0.68].forEach(function (px, j) {
        lock(wg, j % 2 ? mPaperGold : mRedD, 0.16, 0.07, 0.012, sx * px, -0.12, 0.012, 0.1, 0, -sx * (0.25 + j * 0.12));
      });
    });

    // ---- 三缕长鸢尾（tails：动画驱动轻摆）----
    var tails = [];
    for (var ti = 0; ti < 3; ti++) {
      var tg = G(body, (ti - 1) * 0.11, -0.16, -0.30);
      tg.rotation.x = 0.55; tg.rotation.z = (ti - 1) * 0.16;
      ribbon(tg, ti === 1 ? mRedP : (ti === 0 ? mRedD : mPaperGold), 0.86, 0.075, 0.08, 0, 0, 0, 0, 0, 0, ti * 1.4);
      ribbon(tg, mGold, 0.70, 0.020, 0.06, 0.026, 0, 0.004, 0, 0, 0, ti + 0.6);
      // 尾上纸结（三枚）
      [0.22, 0.48, 0.72].forEach(function (dy, j) {
        M(tg, sph(0.030, 10, 8), mGold, 0, -dy, 0.018);
        [-1, 1].forEach(function (sx) { var bow = M(tg, cone(0.040, 0.11, 4), j % 2 ? mPaperGold : mRedP, sx * 0.062, -dy, 0.018, 1, 1, 0.32); bow.rotation.z = sx * Math.PI / 2; });
      });
      M(tg, cone(0.045, 0.16, 4), mRedD, 0, -0.92, 0.01).rotation.x = Math.PI;
      tails.push(tg);
    }

    return {
      kind: 'kite', root: root, body: body, head: head, armL: wingL, armR: wingR, foreL: null, foreR: null,
      legL: null, legR: null, shinL: null, shinR: null, eyes: [eyeL, eyeR], hover: true, baseY: baseY,
      wings: [wingL, wingR], tails: tails, mats: collectMats(root),
      cfg: { name: '纸鸢煞', hp: 2, speed: 3.15, dmg: 10, range: 1.5, aggro: 7.4 }, sk: { name: '俯冲', pre: 0.50, cd: 5.0, dmg: 11, range: 9.0, minR: 3.0, dist: 6.0, kind: 'dive' }
    };
  }