/* ==========================================================================
   第 3 部分：雨隘五怪（雨魈 / 伞魅 / 石敢当 / 灯笼魅 / 纸鸢煞）
   骨骼命名与 MonKit.animate 完全兼容：body / head / armL / armR / foreL / foreR /
   legL / legR / shinL / shinR / eyes[] / wings[] / tails[] / canopy / drips[] / lamp
   ========================================================================== */

  /* ============================ 5. 雨魈 ============================ */
  function makeXiao() {
    var baseY = 0.04;
    var root = new T.Group(), body = G(root, 0, 0, 0);
    var mSkin = mat(0x4a86b8, { r: 0.55 }), mSkinDk = mat(0x3a6f9e, { r: 0.6 }), mBelly = mat(0xbfe0ec, { r: 0.6 });
    var mStraw = mat(0xd9b36a, { r: 0.72, ds: true }), mStraw2 = mat(0xb98f4c, { r: 0.74, ds: true }), mStrawHi = mat(0xf0d18e, { r: 0.68, ds: true });
    var mHatMat = mat(0xffffff, { r: 0.7, ds: true });
    var mEye = mat(0xffd257, { r: 0.25, e: 0xffc23a, ei: 1.4 });
    var mDark = mat(0x18222c, { r: 0.5 }), mIvory = mat(0xf4ecd8, { r: 0.4 }), mRope = mat(0x8a6a3c, { r: 0.7 });
    var mBead = mat(0x9fe8f0, { r: 0.12, e: 0x7fd8ea, ei: 0.9, t: true, o: 0.88 });

    // 腿：短壮 + 蹼足
    function leg(sx) {
      var l = G(body, sx * 0.112, 0.50, 0);
      limb(l, mSkin, 0.22, 0.090, 0.076, 0.085, 14);
      var k = G(l, 0, -0.22, 0);
      M(k, sph(0.078, 14, 10), mSkinDk, 0, 0, 0);
      limb(k, mSkinDk, 0.22, 0.080, 0.060, 0.078, 14);
      var f = G(k, 0, -0.235, 0.02);
      M(f, sph(0.5, 16, 10), mSkinDk, 0, 0.025, 0.055, 0.185, 0.085, 0.30);
      for (var t = -1; t <= 1; t++) M(f, sph(0.5, 12, 8), mSkin, t * 0.062, 0.018, 0.165, 0.062, 0.05, 0.105);
      return { l: l, k: k };
    }
    var lgL = leg(-1), lgR = leg(1);

    // 身：圆肚
    lathe(body, mSkin, [[0.185, 0.44], [0.265, 0.50], [0.300, 0.62], [0.288, 0.74], [0.242, 0.84], [0.170, 0.92], [0.120, 0.97], [0.100, 1.00]], 22);
    M(body, sph(0.5, 20, 14), mBelly, 0, 0.655, 0.185, 0.34, 0.36, 0.16);

    // 蓑衣：三层草编披肩（褶皱旋转体）+ 一圈垂草（柳叶形草片）
    lathe(body, mStraw2, [[0.385, 0.575], [0.372, 0.62], [0.315, 0.74], [0.235, 0.84], [0.160, 0.885]], 40, 22, 0.075);
    lathe(body, mStraw, [[0.360, 0.685], [0.348, 0.725], [0.295, 0.83], [0.215, 0.915], [0.150, 0.965]], 40, 20, 0.07);
    lathe(body, mStrawHi, [[0.335, 0.805], [0.322, 0.84], [0.262, 0.925], [0.175, 0.985], [0.112, 1.01]], 36, 18, 0.06);
    lathe(body, mStraw2, [[0.342, 0.795], [0.352, 0.812], [0.338, 0.832]], 40, 18, 0.06);
    for (var s = 0; s < 18; s++) {
      var a = s / 18 * Math.PI * 2 + 0.17;
      var rr = 0.33 + (s % 3) * 0.018;
      var dep = 0.24 + (s % 4) * 0.045;
      var g = G(body, Math.sin(a) * rr, 0.70 + (s % 3) * 0.035, Math.cos(a) * rr * 0.92);
      g.rotation.y = a; g.rotation.x = 0.24 + (s % 2) * 0.08;
      lock(g, s % 3 === 0 ? mStrawHi : (s % 3 === 1 ? mStraw : mStraw2), dep, 0.070, 0.024, 0, 0, 0, 0, 0, 0);
    }
    // 肩绳结
    var knot = M(body, tor(0.148, 0.016, 20, 6), mRope, 0, 0.985, 0); knot.rotation.x = Math.PI / 2 - 0.12;

    // 臂：短臂 + 三指爪（armL/armR + foreL/foreR）
    function arm(sx) {
      var a = G(body, sx * 0.265, 0.855, 0);
      a.rotation.z = sx * -0.18;
      M(a, sph(0.085, 16, 12), mSkin, 0, 0.0, 0, 1.0, 0.95, 0.95);
      limb(a, mSkin, 0.235, 0.070, 0.058, 0.064, 14);
      var f = G(a, 0, -0.235, 0);
      M(f, sph(0.060, 14, 10), mSkinDk, 0, 0, 0);
      limb(f, mSkin, 0.225, 0.064, 0.070, 0.062, 14);
      var h = G(f, 0, -0.235, 0);
      M(h, sph(0.5, 14, 10), mSkinDk, 0, -0.032, 0.0, 0.115, 0.10, 0.075);
      for (var k = 0; k < 3; k++) {
        var fg = M(h, cap(0.021, 0.062, 6), mSkin, (k - 1) * 0.038, -0.095, 0.014); fg.rotation.x = -0.25;
        var cl = M(h, cone(0.014, 0.040, 6), mIvory, (k - 1) * 0.038, -0.146, 0.030); cl.rotation.x = Math.PI - 0.25;
      }
      var th = M(h, cap(0.020, 0.045, 6), mSkin, -0.055 * sx, -0.048, 0.022); rot(th, -0.3, 0, sx * 0.8);
      return { a: a, f: f };
    }
    var amL = arm(-1), amR = arm(1);

    // 头：大圆头 + 尖耳 + 咧嘴小獠牙
    var head = G(body, 0, 1.045, 0.015);
    M(head, sph(0.232, 30, 22), mSkin, 0, 0.02, 0, 1.06, 0.96, 0.98);
    M(head, sph(0.185, 24, 16), mSkinDk, 0, -0.085, 0.045, 0.98, 0.82, 0.92);
    // 耳（竖向鳍耳）
    [-1, 1].forEach(function (sx) {
      var ear = M(head, sph(0.5, 14, 10), mSkin, sx * 0.252, 0.035, -0.005, 0.075, 0.185, 0.085); ear.rotation.z = sx * -0.30;
      var earIn = M(head, sph(0.5, 12, 8), mat(0x2f628f, { r: 0.6 }), sx * 0.262, 0.035, 0.03, 0.036, 0.12, 0.045); earIn.rotation.z = sx * -0.30;
    });
    // 头顶小鳍
    M(head, new T.ConeGeometry(0.045, 0.11, 6), mSkinDk, 0, 0.235, 0.02, 1, 1, 0.4);
    // 眼：琥珀发光 + 竖瞳 + 深眼眶
    var eyes = [];
    [-1, 1].forEach(function (sx) {
      M(head, sph(0.5, 16, 12), mat(0x2a5578, { r: 0.65 }), sx * 0.098, 0.030, 0.196, 0.115, 0.098, 0.05);
      var e = beastEye(head, sx * 0.098, 0.028, 0.212, 0, sx * 0.12, 0, 0.078, 0.070, 0xffd257, 1.4, mEye);
      eyes.push(e);
      M(head, sph(0.5, 12, 8), mDark, sx * 0.098, 0.026, 0.246, 0.020, 0.058, 0.012);
      M(head, sph(0.5, 8, 6), mat(0xffffff, { r: 0.1, e: 0xffffff, ei: 0.8 }), sx * 0.098 - 0.024, 0.052, 0.247, 0.016, 0.016, 0.008);
      // 眉脊
      curve(head, [[sx * 0.045, 0.098, 0.215], [sx * 0.10, 0.112, 0.212], [sx * 0.165, 0.092, 0.185]], 0.016, mSkinDk, 8, 6);
    });
    // 鼻
    M(head, sph(0.5, 12, 10), mat(0x356a94, { r: 0.55 }), 0, -0.030, 0.236, 0.055, 0.042, 0.04);
    // 咧嘴 + 两颗下獠牙
    curve(head, [[-0.135, -0.082, 0.185], [-0.075, -0.118, 0.215], [0, -0.128, 0.225], [0.075, -0.118, 0.215], [0.135, -0.082, 0.185]], 0.014, mDark, 14, 6);
    curve(head, [[-0.135, -0.082, 0.185], [-0.075, -0.140, 0.208], [0, -0.150, 0.218], [0.075, -0.140, 0.208], [0.135, -0.082, 0.185]], 0.011, mat(0x2f628f, { r: 0.55 }), 14, 6);
    [-1, 1].forEach(function (sx) {
      var fg = M(head, cone(0.022, 0.062, 6), mIvory, sx * 0.082, -0.112, 0.216); fg.rotation.x = 0.12;
    });

    // 竹编斗笠：弧面 + 编织纹理 + 笠箍 + 顶钮 + 垂雨珠
    var hatTex = tex(512, 256, function (g, w, h) {
      var gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, '#d8b26a'); gr.addColorStop(0.55, '#e6c480'); gr.addColorStop(1, '#b98d4a');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      // 同心编织圈
      g.strokeStyle = 'rgba(120,84,38,0.45)'; g.lineWidth = 2.5;
      for (var i = 0; i < 18; i++) { g.beginPath(); g.moveTo(0, i * 15 + 4); g.lineTo(w, i * 15 + 4); g.stroke(); }
      // 放射竹篾
      g.strokeStyle = 'rgba(105,72,30,0.40)'; g.lineWidth = 3;
      for (i = 0; i < 48; i++) { var x = i / 48 * w; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 6, h); g.stroke(); }
      // 交叉纹
      g.strokeStyle = 'rgba(255,240,205,0.28)'; g.lineWidth = 2;
      for (i = 0; i < 24; i++) { var xx = i / 24 * w; g.beginPath(); g.moveTo(xx, 0); g.lineTo(xx - 22, h); g.stroke(); }
      g.fillStyle = 'rgba(70,46,18,0.25)'; g.fillRect(0, h - 26, w, 26);
    });
    mHatMat.map = hatTex;
    var hat = G(head, 0, 0.148, -0.012); hat.rotation.x = -0.10;
    lathe(hat, mHatMat, [[0.470, -0.045], [0.452, 0.0], [0.360, 0.045], [0.245, 0.108], [0.130, 0.168], [0.055, 0.206], [0.020, 0.222]], 44, 26, 0.016);
    var rim = M(hat, tor(0.458, 0.016, 44, 8), mat(0x8a6432, { r: 0.6 }), 0, -0.018, 0); rim.rotation.x = Math.PI / 2;
    M(hat, cyl(0.030, 0.042, 0.05, 10), mat(0x8a6432, { r: 0.6 }), 0, 0.235, 0);
    M(hat, sph(0.024, 10, 8), mat(0xe2c070, { r: 0.35, m: 0.4 }), 0, 0.268, 0);
    // 笠下衬（深色内沿，避免露底）
    lathe(hat, mat(0x6a4c26, { r: 0.8, ds: true }), [[0.440, -0.038], [0.330, 0.012], [0.20, 0.075], [0.06, 0.16], [0.018, 0.20]], 28);
    // 笠绳（两侧垂下）
    [-1, 1].forEach(function (sx) {
      curve(hat, [[sx * 0.300, -0.02, 0.28], [sx * 0.245, -0.14, 0.215], [sx * 0.195, -0.245, 0.14]], 0.010, mRope, 12, 6);
    });
    // 垂雨珠（drips：沿笠沿前方 5 颗 + 1 颗笠尖垂珠）
    var drips = [];
    for (var d = 0; d < 5; d++) {
      var da = (d - 2) * 0.30;
      var drop = M(hat, sph(0.032, 12, 10), mBead, Math.sin(da) * 0.44, -0.085 - (d % 2) * 0.03, Math.cos(da) * 0.44, 0.72, 1.45, 0.72);
      drips.push(drop);
    }
    var tipDrop = M(hat, sph(0.030, 12, 10), mBead, 0.20, 0.02, 0.18, 0.7, 1.4, 0.7);
    drips.push(tipDrop);

    root.position.y = baseY;
    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    return {
      kind: 'xiao', root: root, body: body, head: head, armL: amL.a, armR: amR.a, foreL: amL.f, foreR: amR.f,
      legL: lgL.l, legR: lgR.l, shinL: lgL.k, shinR: lgR.k, eyes: eyes, drips: drips, hover: false, baseY: baseY,
      mats: collectMats(root),
      cfg: { name: '雨魈', hp: 3, speed: 2.35, dmg: 12, range: 1.45, aggro: 5.6 }, sk: { name: '扑咬', pre: 0.30, cd: 3.5, dmg: 9, range: 2.6, kind: 'lunge' }
    };
  }

  /* ============================ 6. 伞魅（红嫁衣・执伞） ============================ */
  function makeSan() {
    var baseY = 0.05;
    var root = new T.Group(), body = G(root, 0, 0, 0);
    var SK = 0xeceff2, sk = skinMats(SK);
    var mHair = mat(0x18161c, { r: 0.34 }), mHairHi = mat(0x4a3a52, { r: 0.3 }), mHairBack = mat(0x18161c, { r: 0.4, ds: true });
    var mDress = mat(0xb0212c, { r: 0.58 }), mDressDk = mat(0x7a1420, { r: 0.6, ds: true }), mSilk = mat(0xd23a40, { r: 0.45, ds: true });
    var mWhite = mat(0xf6efe8, { r: 0.55, ds: true }), mGold = mat(0xe0b85a, { r: 0.3, m: 0.55 }), mGoldDk = mat(0xb98f3c, { r: 0.4, m: 0.5 });
    var mShoe = mat(0x8a1522, { r: 0.5 });
    var C = Object.assign({}, sk, {
      mHair: mHair, mHairHi: mHairHi, mLash: mat(0x4a1c22, { r: 0.5 }), mLip: mat(0xb3232b, { r: 0.38 }),
      mSclera: mat(0xfaf6f2, { r: 0.25 }), browC: 0x2a2026,
      eye: { iris: 0x3f2c2c, iris2: 0xa86868, brow: 0x2a2026, w: 0.064, h: 0.070, browY: 0.108 },
      face: { lipW: 0.050, cheek: false }
    });
    var B = bodyBase({ skin: SK, mSkin: sk.mSkin, mCloth: mat(0x7a1420, { r: 0.62 }), mSleeve: mDress, mFore: sk.mSkin, mLeg: mDress, mLegLow: sk.mSkin, mShoe: mShoe, tw: 0.92, torsoZ: 0.68, armOut: 0.15 });
    body.add(B.root);
    var torso = B.torso, head = B.head;
    buildHumanHead(head, C);
    // 花钿（眉心三点红，传统妆）
    M(head, oct(0.016), mat(0xb3232b, { r: 0.4, e: 0x8a1820, ei: 0.4 }), 0, 0.075, 0.121, 1, 1.5, 0.35);
    M(head, sph(0.009, 8, 6), mat(0xb3232b, { r: 0.4 }), -0.024, 0.068, 0.122);
    M(head, sph(0.009, 8, 6), mat(0xb3232b, { r: 0.4 }), 0.024, 0.068, 0.122);
    // 眼尾红晕（妆线，不是腮红）
    [-1, 1].forEach(function (sx) {
      curve(head, [[sx * 0.085, 0.038, 0.112], [sx * 0.104, 0.046, 0.104], [sx * 0.118, 0.058, 0.094]], 0.007, mat(0xb3232b, { r: 0.5 }), 8, 5);
    });

    // 嫁衣裙：红色长裙（侧开褶）+ 金边 + 白衬裙边
    lathe(torso, mat(0xf8f0e6, { r: 0.7 }), [[0.318, -0.885], [0.312, -0.862], [0.292, -0.838], [0.236, -0.60]], 36, 14, 0.042);
    lathe(torso, mDress, [[0.300, -0.82], [0.288, -0.80], [0.252, -0.58], [0.208, -0.36], [0.176, -0.16], [0.150, 0.0], [0.130, 0.10], [0.122, 0.155]], 36, 14, 0.042);
    lathe(torso, mGold, [[0.282, -0.806], [0.290, -0.786], [0.280, -0.760]], 36, 14, 0.042);
    lathe(torso, mGold, [[0.244, -0.582], [0.250, -0.566], [0.243, -0.548]], 36, 14, 0.041);
    // 外袍（深红开襟，金缘）
    lathe(torso, mDressDk, [[0.282, -0.60], [0.266, -0.54], [0.240, -0.36], [0.214, -0.18], [0.188, 0.0], [0.168, 0.14], [0.172, 0.26], [0.176, 0.36], [0.176, 0.41], [0.148, 0.45]], 40, 0, 0, 1, 1, 0.96, Math.PI * 0.19, Math.PI * 1.62);
    [-1, 1].forEach(function (sx) {
      var ph = 0.19 * Math.PI, sn = Math.sin(ph), cs = Math.cos(ph);
      var pts = [[0.148, 0.45], [0.176, 0.41], [0.176, 0.36], [0.172, 0.26], [0.168, 0.14], [0.188, 0.0], [0.214, -0.18], [0.240, -0.36], [0.266, -0.54], [0.282, -0.60]];
      curve(torso, pts.map(function (p) { return [sx * p[0] * sn, p[1], p[0] * cs * 0.96]; }), 0.011, mGold, 26, 6);
    });
    crossedCollar(torso, mGold, 0.160);
    // 霞帔（两条金边披帛自肩垂到膝前）
    [-1, 1].forEach(function (sx) {
      var st = G(torso, sx * 0.080, 0.44, 0.168);
      lathe(st, mDressDk, [[0.058, -0.62], [0.062, -0.60], [0.056, -0.30], [0.050, 0.0]], 14, 0, 0, 1.0, 1.0, 0.34, 0);
      lathe(st, mGold, [[0.060, -0.635], [0.066, -0.612], [0.058, -0.59]], 14, 0, 0, 1.0, 1.0, 0.34, 0);
      [-0.048, 0.048].forEach(function (ex) { M(st, box(0.008, 0.61, 0.008), mGold, ex * 1.6, -0.305, 0.020); });
      M(st, oct(0.030), mGold, 0, -0.16, 0.032, 1, 1.3, 0.5);
    });
    // 金绣腰带 + 结 + 垂穗
    lathe(torso, mGold, [[0.170, 0.106], [0.188, 0.124], [0.188, 0.166], [0.170, 0.180]], 28);
    lathe(torso, mDressDk, [[0.174, 0.112], [0.190, 0.128], [0.190, 0.164], [0.174, 0.176]], 28);
    M(torso, sph(0.034, 12, 10), mGold, 0, 0.142, 0.190, 1.1, 1.0, 0.7);
    curve(torso, [[0.0, 0.12, 0.194], [0.02, 0.05, 0.208], [0.035, -0.03, 0.212]], 0.007, mGold, 10, 5);
    lock(torso, mGold, 0.24, 0.040, 0.022, 0.035, -0.03, 0.210, 0, 0, 0.06);
    M(torso, sph(0.022, 10, 8), mat(0x9fe0c8, { r: 0.25 }), 0.030, -0.09, 0.212);
    lock(torso, mSilk, 0.20, 0.045, 0.02, 0.036, -0.11, 0.208, 0, 0, 0.08);
    // 大袖（红 + 金口 + 白内袖）
    bellSleeve(B.armL.a, mDress, mGold, 0.38, 0.112);
    bellSleeve(B.armR.a, mDress, mGold, 0.38, 0.112);
    lathe(B.armL.a, mWhite, [[0.076, -0.34], [0.060, -0.24], [0.050, -0.12], [0.056, -0.02]], 18);
    lathe(B.armR.a, mWhite, [[0.076, -0.34], [0.060, -0.24], [0.050, -0.12], [0.056, -0.02]], 18);
    // 后摆红纱
    ribbon(torso, mSilk, 0.86, 0.075, 1.6, 0.3, -0.05, 0.13, -0.115, 0.24, 0, -0.10);
    ribbon(torso, mSilk, 0.72, 0.060, 1.4, 1.7, 0.06, 0.13, -0.116, 0.22, 0, 0.12);

    // 凤冠发髻：黑发 + 高髻 + 金凤步摇 + 红绒花 + 垂珠
    hairCap(head, mHair, 0.99, -0.16);
    bangsDefault(head, mHair, mHairHi);
    hairSide(head, mHair, mHairHi, 0.42, 0.118, 0.028);
    hairBackShell(head, mHairBack, 0.56, 0.156, 0.06);
    var bun = M(head, sph(0.088, 20, 14), mHair, 0, 0.158, -0.03, 1.3, 0.86, 1.0);
    var bun2 = M(head, sph(0.065, 18, 12), mHair, -0.085, 0.135, -0.035, 1.0, 0.9, 0.9);
    var bun3 = M(head, sph(0.065, 18, 12), mHair, 0.085, 0.135, -0.035, 1.0, 0.9, 0.9);
    // 金凤：身 + 两翼 + 尾羽（简化剪影，读得出是凤）
    var feng = G(head, 0, 0.245, 0.02); rot(feng, -0.10, 0, 0);
    M(feng, sph(0.5, 12, 10), mGold, 0, 0.0, 0, 0.20, 0.085, 0.055);
    M(feng, sph(0.045, 10, 8), mGold, 0.115, 0.045, 0.010, 0.9, 0.9, 0.7);
    M(feng, cone(0.016, 0.06, 6), mGoldDk, 0.16, 0.045, 0.016).rotation.z = -Math.PI / 2;
    var fe = lock(feng, mGold, 0.18, 0.085, 0.022, 0.02, 0.03, 0, -0.2, 0.2, 1.25);
    var fe2 = lock(feng, mGold, 0.18, 0.085, 0.022, 0.02, 0.03, 0, -0.2, -0.2, -1.25);
    for (var t = 0; t < 3; t++) { lock(feng, t === 1 ? mGoldDk : mGold, 0.26 + t * 0.04, 0.05, 0.02, -0.10 - t * 0.01, 0.02, -0.005, 0.25 - t * 0.1, 0.4, 0.55 + t * 0.22); }
    // 步摇：两侧垂珠链 + 红绒花
    [-1, 1].forEach(function (sx) {
      var bx = sx * 0.135;
      M(head, sph(0.022, 10, 8), mGold, bx, 0.185, 0.045);
      for (var k = 0; k < 3; k++) {
        curve(head, [[bx, 0.175, 0.048], [bx + sx * 0.012, 0.135, 0.052], [bx + sx * 0.010, 0.095 - k * 0.035, 0.055]], 0.005, mGoldDk, 6, 4);
        M(head, sph(0.013, 8, 6), mat(0xd23a40, { r: 0.25, e: 0xa01820, ei: 0.35 }), bx + sx * 0.010, 0.085 - k * 0.035, 0.056);
      }
      flower(head, mat(0xd2303a, { r: 0.55 }), mGold, 0.045, sx * 0.112, 0.16, 0.045, sx * 0.7, -0.3);
    });
    var pin = M(head, cyl(0.006, 0.006, 0.30, 8), mGold, 0, 0.20, -0.03); rot(pin, 0, 0, Math.PI / 2);
    M(head, oct(0.024), mat(0xd23a40, { r: 0.2, e: 0xa01820, ei: 0.5 }), 0.155, 0.20, -0.03);
    M(head, oct(0.020), mat(0x9fe0c8, { r: 0.25 }), -0.155, 0.20, -0.03);
    ribbon(head, mGold, 0.40, 0.032, 1.5, 0.4, -0.05, 0.16, -0.07, 0.44, 0, 0.5);
    ribbon(head, mat(0xd23a40, { r: 0.5, ds: true }), 0.34, 0.028, 1.7, 1.9, 0.05, 0.16, -0.07, 0.44, 0, -0.5);

    // 油纸伞：挂在右手（armR.h），伞面在头顶上方偏右后，不遮脸
    var umbTex = tex(512, 256, function (g, w, h) {
      var gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, '#7a1420'); gr.addColorStop(0.45, '#b0212c'); gr.addColorStop(1, '#d9484a');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      // 描金云纹
      g.strokeStyle = 'rgba(232,190,96,0.85)'; g.lineWidth = 5;
      for (var i = 0; i < 8; i++) {
        var cx = i * 64 + 32, cy = 96 + (i % 2) * 46;
        g.beginPath(); g.arc(cx, cy, 20, Math.PI * 0.15, Math.PI * 1.5); g.arc(cx + 15, cy + 8, 10, Math.PI * 1.0, Math.PI * 2.4); g.stroke();
        g.beginPath(); g.moveTo(cx - 30, cy + 28); g.quadraticCurveTo(cx, cy + 40, cx + 32, cy + 26); g.stroke();
      }
      g.fillStyle = 'rgba(232,190,96,0.9)';
      for (i = 0; i < 16; i++) { g.beginPath(); g.arc(i * 32 + 12, 225, 3.5, 0, Math.PI * 2); g.fill(); }
      g.strokeStyle = 'rgba(90,14,20,0.55)'; g.lineWidth = 3;
      for (i = 0; i < 16; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32 + 16, h); g.stroke(); }
    });
    var mUmb = mat(0xffffff, { r: 0.52, map: umbTex, ds: true });
    var mUmbDk = mat(0x5a0f18, { r: 0.6 }), mBamboo = mat(0x6a3a22, { r: 0.5 });
    var umb = G(B.armR.h, -0.010, -0.020, 0.045);
    rot(umb, -0.10, 0, 0.05);
    // 伞柄（自手向上）
    var shaft = M(umb, cyl(0.015, 0.018, 1.26, 10), mBamboo, 0, 0.55, 0);
    M(umb, sph(0.030, 10, 8), mGold, 0, 1.20, 0);
    M(umb, cyl(0.028, 0.022, 0.06, 12), mGold, 0, 1.17, 0);
    // 伞面组（canopy：chase 时绕 y 慢转）
    var canopy = G(umb, 0, 1.20, 0);
    lathe(canopy, mUmb, [[0.600, -0.020], [0.592, 0.020], [0.500, 0.105], [0.370, 0.190], [0.220, 0.255], [0.090, 0.295], [0.030, 0.315]], 40, 8, 0.030);
    lathe(canopy, mat(0x6a1018, { r: 0.7, ds: true }), [[0.585, -0.010], [0.500, 0.085], [0.370, 0.170], [0.220, 0.235], [0.090, 0.275], [0.030, 0.295]], 32);
    var rim2 = M(canopy, tor(0.606, 0.010, 44, 8), mGold, 0, -0.016, 0); rim2.rotation.x = Math.PI / 2;
    for (var r = 0; r < 8; r++) {
      var ra = r / 8 * Math.PI * 2 + Math.PI / 8;
      var sn = Math.sin(ra), cs = Math.cos(ra);
      curve(canopy, [[0, 0.305, 0], [sn * 0.20, 0.262, cs * 0.20], [sn * 0.40, 0.172, cs * 0.40], [sn * 0.52, 0.098, cs * 0.52], [sn * 0.595, 0.020, cs * 0.595], [sn * 0.612, -0.012, cs * 0.612]], 0.008, mBamboo, 10, 5);
      // 伞沿金珠 + 红穗
      M(canopy, sph(0.022, 8, 6), mGold, sn * 0.610, -0.022, cs * 0.610);
      var ts = G(canopy, sn * 0.610, -0.03, cs * 0.610);
      lock(ts, mSilk, 0.17, 0.040, 0.022, 0, 0, 0, 0, 0, 0);
      M(ts, sph(0.016, 8, 6), mat(0x9fe0c8, { r: 0.25 }), 0, -0.045, 0);
      lock(ts, mSilk, 0.12, 0.032, 0.018, 0, -0.045, 0, 0, 0, 0.05);
    }
    // 伞顶葫芦金钮
    M(canopy, sph(0.040, 12, 10), mGold, 0, 0.335, 0);
    M(canopy, cone(0.022, 0.075, 8), mGold, 0, 0.395, 0);
    // 挂签（小木牌）
    var tag = G(umb, 0.09, 1.10, 0.02);
    lock(tag, mSilk, 0.20, 0.03, 0.016, 0, 0, 0, 0, 0, 0.15);
    M(tag, box(0.05, 0.10, 0.012), mGold, 0.02, -0.16, 0);

    var petals = [];
    root.position.y = baseY;
    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    return {
      kind: 'san', root: root, body: body, head: head, armL: B.armL.a, armR: B.armR.a, foreL: B.armL.e, foreR: B.armR.e,
      legL: null, legR: null, shinL: null, shinR: null, eyes: [], hover: true, baseY: baseY,
      canopy: canopy, umbrella: umb, petals: petals, mats: collectMats(root),
      cfg: { name: '伞魅', hp: 4, speed: 1.95, dmg: 16, range: 1.7, aggro: 6.2 }, sk: { name: '掷土块', pre: 0.40, cd: 4.0, dmg: 5, range: 8.0, minR: 3.0, kind: 'throw' }
    };
  }

  /* ============================ 7. 石敢当（石狮面・石碑胸甲） ============================ */
  function makeShi() {
    var baseY = 0.06;
    var root = new T.Group(), body = G(root, 0, 0, 0);
    var mStone = mat(0xa4adb2, { r: 0.82 }), mStoneM = mat(0x8a949b, { r: 0.85 }), mStoneD = mat(0x6f7a82, { r: 0.85 }), mStoneL = mat(0xbcc4c6, { r: 0.8 });
    var mMoss = mat(0x4f7f48, { r: 0.9 }), mMossHi = mat(0x6d9c5c, { r: 0.88 }), mDark = mat(0x262f36, { r: 0.7 });
    var mEye = mat(0xffb347, { r: 0.25, e: 0xff9c2e, ei: 1.5 }), mIvory = mat(0xe8e2cc, { r: 0.5 }), mRed = mat(0xb5372c, { r: 0.55 }), mOchre = mat(0xe6c874, { r: 0.7, ds: true });
    // 腿：粗石柱 + 巨石脚 + 趾石
    function leg(sx) {
      var l = G(body, sx * 0.215, 0.64, 0);
      limb(l, mStoneM, 0.30, 0.145, 0.120, 0.135, 14);
      var k = G(l, 0, -0.30, 0);
      M(k, sph(0.125, 14, 10), mStoneD, 0, 0, 0.01, 1.05, 0.95, 1.0);
      limb(k, mStone, 0.28, 0.130, 0.145, 0.140, 14);
      var f = G(k, 0, -0.29, 0.03);
      M(f, sph(0.5, 18, 12), mStoneM, 0, 0.0, 0.055, 0.34, 0.20, 0.46);
      for (var t = -1; t <= 1; t++) M(f, sph(0.055, 12, 10), mStoneL, t * 0.105, -0.015, 0.265, 1.0, 0.85, 1.0);
      return { l: l, s: k };
    }
    var lgL = leg(-1), lgR = leg(1);

    // 躯干：石桶 + 肩石块 + 胸甲（石敢当碑）
    lathe(body, mStoneM, [[0.300, 0.56], [0.380, 0.64], [0.425, 0.78], [0.415, 0.94], [0.370, 1.06], [0.300, 1.15], [0.210, 1.22], [0.150, 1.26]], 20);
    M(body, sph(0.5, 16, 12), mStone, -0.40, 0.96, -0.02, 0.30, 0.26, 0.32);
    M(body, sph(0.5, 16, 12), mStone, 0.40, 0.96, -0.02, 0.30, 0.26, 0.32);
    // 胸甲石板（程序刻字）
    var chestTex = tex(360, 280, function (g, w, h) {
      g.fillStyle = '#8a959b'; g.fillRect(0, 0, w, h);
      g.fillStyle = 'rgba(70,80,86,0.5)'; for (var i = 0; i < 40; i++) { g.beginPath(); g.arc((i * 97) % w, (i * 53) % h, 3 + (i % 3), 0, Math.PI * 2); g.fill(); }
      g.strokeStyle = '#5f6b72'; g.lineWidth = 10; g.strokeRect(10, 10, w - 20, h - 20);
      g.strokeStyle = 'rgba(60,70,76,0.6)'; g.lineWidth = 3; g.strokeRect(24, 24, w - 48, h - 48);
      g.fillStyle = '#b5372c'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.font = 'bold 100px KaiTi, STKaiti, serif';
      g.fillText('石', w / 2, 48); g.fillText('敢', w / 2, 126); g.fillText('当', w / 2, 204);
      g.strokeStyle = 'rgba(181,55,44,0.8)'; g.lineWidth = 5; g.strokeRect(120, 22, 120, 58); g.strokeRect(120, 112, 120, 58); g.strokeRect(120, 200, 120, 58);
    });
    M(body, box(0.44, 0.35, 0.07), mStoneD, 0, 0.955, 0.420);
    var plate = M(body, new T.PlaneGeometry(0.40, 0.31), mat(0xffffff, { r: 0.85, map: chestTex }), 0, 0.955, 0.457);
    rot(plate, 0.02, 0, 0);
    // 腰带 + 石扣 + 镇符布条
    lathe(body, mStoneD, [[0.415, 0.645], [0.436, 0.665], [0.436, 0.715], [0.412, 0.735]], 26);
    var buckle = M(body, tor(0.075, 0.028, 20, 8), mStoneL, 0, 0.69, 0.425); buckle.rotation.x = 0.1;
    M(body, sph(0.045, 14, 10), mRed, 0, 0.69, 0.442, 1, 1, 0.5);
    var fuTex = tex(120, 320, function (g, w, h) {
      g.fillStyle = '#e6c874'; g.fillRect(0, 0, w, h);
      g.strokeStyle = '#b5372c'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12);
      g.fillStyle = '#b5372c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = 'bold 56px KaiTi, serif';
      ['泰', '山', '石', '敢', '当'].forEach(function (c, i) { g.fillText(c, w / 2, 44 + i * 58); });
    });
    var fus = M(body, new T.PlaneGeometry(0.12, 0.34), mat(0xffffff, { r: 0.8, map: fuTex, ds: true }), 0.20, 0.465, 0.385);
    rot(fus, 0.10, -0.22, 0.03);
    lock(body, mRed, 0.16, 0.06, 0.02, 0.225, 0.295, 0.392, 0.08, -0.22, 0.04);

    // 臂：巨石肩 + 粗臂 + 石拳（armL/armR + foreL/foreR）
    function arm(sx) {
      var a = G(body, sx * 0.445, 1.045, 0);
      a.rotation.z = sx * -0.20;
      M(a, sph(0.175, 18, 14), mStone, 0, 0.0, 0, 1.0, 0.95, 0.98);
      limb(a, mStoneM, 0.30, 0.125, 0.112, 0.130, 14);
      var f = G(a, 0, -0.30, 0);
      M(f, sph(0.118, 14, 10), mStoneD, 0, 0, 0);
      limb(f, mStone, 0.30, 0.128, 0.158, 0.150, 14);
      M(f, tor(0.158, 0.020, 20, 6), mStoneD, 0, -0.27, 0).rotation.x = Math.PI / 2;
      var h = G(f, 0, -0.295, 0);
      M(h, sph(0.5, 18, 14), mStoneM, 0, -0.065, 0.01, 0.34, 0.30, 0.34);
      for (var k = 0; k < 4; k++) M(h, sph(0.054, 12, 10), mStoneL, (-0.105 + k * 0.070) * (sx < 0 ? -1 : 1), -0.035, 0.145, 1.0, 1.0, 0.85);
      M(h, sph(0.058, 12, 10), mStoneM, -0.155 * sx, -0.085, 0.06, 1.0, 1.1, 1.0);
      return { a: a, f: f };
    }
    var amL = arm(-1), amR = arm(1);

    // 头（石狮面）
    var head = G(body, 0, 1.50, 0.03);
    // 鬃毛卷：头后一圈石卷
    for (var c = 0; c < 9; c++) {
      var ca = (c / 8 - 0.5) * Math.PI * 1.25 + Math.PI;
      var curl = M(head, tor(0.072, 0.032, 14, 8), mStoneD, Math.sin(ca) * 0.265, 0.155 - Math.abs(c - 4) * 0.012, Math.cos(ca) * 0.235 - 0.04);
      curl.rotation.y = ca; curl.scale.z = 0.7;
    }
    M(head, sph(0.5, 24, 18), mStone, 0, 0.03, 0, 0.66, 0.60, 0.62);
    M(head, sph(0.5, 20, 14), mStone, 0, -0.135, 0.075, 0.54, 0.42, 0.52);
    // 耳
    [-1, 1].forEach(function (sx) {
      M(head, sph(0.5, 14, 10), mStone, sx * 0.325, 0.075, -0.005, 0.11, 0.15, 0.10);
      M(head, sph(0.5, 12, 8), mStoneD, sx * 0.335, 0.070, 0.03, 0.06, 0.09, 0.05);
    });
    // 粗眉骨 + 眉石
    [-1, 1].forEach(function (sx) {
      var brow = M(head, sph(0.5, 16, 10), mStoneD, sx * 0.135, 0.128, 0.236, 0.245, 0.085, 0.12); brow.rotation.z = sx * -0.22;
      M(head, sph(0.5, 16, 12), mat(0x4e5a62, { r: 0.85 }), sx * 0.135, 0.060, 0.238, 0.185, 0.145, 0.085);
    });
    var eyes = [];
    [-1, 1].forEach(function (sx) {
      eyes.push(beastEye(head, sx * 0.135, 0.058, 0.278, 0, sx * 0.16, 0, 0.082, 0.068, 0xffb347, 1.5, mEye));
      M(head, sph(0.5, 10, 8), mDark, sx * 0.135, 0.056, 0.318, 0.024, 0.052, 0.012);
      M(head, sph(0.5, 8, 6), mat(0xffffff, { r: 0.1, e: 0xffffff, ei: 0.7 }), sx * 0.135 - 0.026, 0.080, 0.318, 0.016, 0.016, 0.008);
    });
    // 鼻：宽石鼻
    M(head, sph(0.5, 14, 10), mStoneL, 0, -0.025, 0.318, 0.135, 0.10, 0.11);
    M(head, sph(0.5, 10, 8), mStoneD, -0.052, -0.045, 0.355, 0.045, 0.035, 0.04);
    M(head, sph(0.5, 10, 8), mStoneD, 0.052, -0.045, 0.355, 0.045, 0.035, 0.04);
    // 口：上唇弧 + 大下颚 + 方牙
    M(head, sph(0.5, 18, 10), mStoneM, 0, -0.115, 0.278, 0.40, 0.075, 0.16);
    M(head, sph(0.5, 18, 10), mStoneM, 0, -0.215, 0.250, 0.36, 0.10, 0.17);
    M(head, box(0.30, 0.030, 0.05), mDark, 0, -0.165, 0.332);
    [-1, 1].forEach(function (sx) {
      M(head, box(0.050, 0.070, 0.035), mIvory, sx * 0.095, -0.135, 0.345);
      var wk = M(head, cone(0.026, 0.070, 4), mIvory, sx * 0.185, -0.195, 0.330); wk.rotation.z = 0; wk.rotation.x = Math.PI;
    });
    M(head, box(0.048, 0.062, 0.035), mIvory, -0.015, -0.195, 0.345);
    M(head, box(0.048, 0.062, 0.035), mIvory, 0.045, -0.195, 0.345);
    // 双石角（短钝）
    [-1, 1].forEach(function (sx) {
      var hn = M(head, cone(0.062, 0.17, 8), mStoneD, sx * 0.165, 0.275, -0.02, 1, 1, 0.9); hn.rotation.z = sx * -0.22;
      M(head, sph(0.040, 10, 8), mStoneL, sx * 0.185, 0.365, -0.02);
    });
    M(head, sph(0.5, 16, 12), mStoneD, 0, 0.305, -0.02, 0.24, 0.11, 0.26); // 顶石结
    // 裂纹（描写石质感）
    curve(head, [[-0.245, 0.10, 0.20], [-0.205, 0.155, 0.215], [-0.17, 0.145, 0.225]], 0.008, mStoneD, 6, 4);
    curve(head, [[0.215, -0.06, 0.225], [0.255, -0.02, 0.205], [0.27, 0.03, 0.19]], 0.007, mStoneD, 6, 4);
    curve(body, [[-0.30, 0.85, 0.27], [-0.24, 0.79, 0.315], [-0.19, 0.80, 0.335]], 0.008, mStoneD, 6, 4);
    curve(body, [[0.31, 0.73, 0.27], [0.36, 0.78, 0.24], [0.40, 0.77, 0.20]], 0.008, mStoneD, 6, 4);
    // 苔藓：肩、头顶、臂、背（不规则圆簇）
    [[-0.40, 1.09, 0.02, 0.15], [-0.46, 1.06, -0.10, 0.10], [0.42, 1.08, 0.0, 0.13], [0.47, 1.03, 0.08, 0.09],
     [-0.10, 0.33, -0.06, 0.11], [0.14, 0.32, -0.02, 0.08], [-0.06, 1.16, -0.22, 0.13], [0.12, 1.12, -0.23, 0.09],
     [-0.30, 0.66, -0.30, 0.10], [0.26, 0.60, -0.32, 0.08]].forEach(function (p, i) {
      M(body, sph(0.5, 12, 8), i % 2 ? mMoss : mMossHi, p[0], p[1], p[2], p[3] * 1.5, p[3] * 0.62, p[3] * 1.2);
    });
    M(head, sph(0.5, 12, 8), mMoss, -0.14, 0.345, 0.06, 0.17, 0.075, 0.14);
    M(head, sph(0.5, 12, 8), mMossHi, 0.20, 0.30, 0.10, 0.12, 0.06, 0.10);

    root.position.y = baseY;
    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    return {
      kind: 'shi', root: root, body: body, head: head, armL: amL.a, armR: amR.a, foreL: amL.f, foreR: amR.f,
      legL: lgL.l, legR: lgR.l, shinL: lgL.s, shinR: lgR.s, eyes: eyes, hover: false, baseY: baseY,
      mats: collectMats(root),
      cfg: { name: '石敢当', hp: 6, speed: 1.5, dmg: 22, range: 1.9, aggro: 6.6 }, sk: { name: '捶地', pre: 0.60, cd: 6.0, dmg: 12, range: 3.0, radius: 3.0, kb: 1.5, kind: 'slam' }
    };
  }

  /* ============================ 8. 灯笼魅（宫灯・纸面五官・流苏） ============================ */
  function makeDeng() {
    var baseY = 0.22;
    var root = new T.Group(), body = G(root, 0, 0, 0);
    var mLamp = mat(0xfff0c8, { r: 0.62, e: 0xffb648, ei: 1.5, ds: true });
    var mWood = mat(0x4a2c20, { r: 0.55 }), mWoodDk = mat(0x2f1c16, { r: 0.6 }), mGold = mat(0xe0b85a, { r: 0.3, m: 0.55 }), mGoldDk = mat(0xb98f3c, { r: 0.4, m: 0.5 });
    var mSilk = mat(0xd23a40, { r: 0.5, ds: true }), mSilkHi = mat(0xf2d9a8, { r: 0.55, ds: true }), mSilkRed = mat(0xa82a30, { r: 0.55, ds: true });
    var mEye = mat(0xffd066, { r: 0.22, e: 0xffc040, ei: 1.6 }), mDark = mat(0x2a1a16, { r: 0.5 }), mLipRed = mat(0xb02a2a, { r: 0.45 });

    var lantern = G(body, 0, 1.10, 0);
    // 灯体（鼓形，半透明暖光纸）
    var prof = [[0.205, -0.335], [0.320, -0.305], [0.380, -0.170], [0.400, 0.0], [0.380, 0.170], [0.320, 0.305], [0.205, 0.335]];
    var lamp = lathe(lantern, mLamp, prof, 40, 14, 0.010);
    // 木骨：6 条经线 + 3 道横箍
    function rxAt(y) {
      if (y >= 0) { var u = 1 - y / 0.335; return 0.205 + (0.400 - 0.205) * Math.pow(Math.sin(u * Math.PI / 2), 0.72); }
      var u2 = 1 + y / 0.335; return 0.205 + (0.400 - 0.205) * Math.pow(Math.sin(u2 * Math.PI / 2), 0.72);
    }
    for (var r = 0; r < 6; r++) {
      var ra = r / 6 * Math.PI * 2 + Math.PI / 6, sn = Math.sin(ra), cs = Math.cos(ra), pts = [];
      for (var j = 0; j <= 10; j++) { var yy = -0.335 + j * 0.067; pts.push([sn * (rxAt(yy) + 0.006) , yy, cs * (rxAt(yy) + 0.006)]); }
      curve(lantern, pts, 0.011, mWood, 22, 6);
    }
    [-0.33, 0.33, 0.0].forEach(function (yy) { var rr = rxAt(yy) + 0.004; M(lantern, tor(rr, yy === 0 ? 0.010 : 0.013, 44, 8), mWood, 0, yy, 0).rotation.x = Math.PI / 2; });
    M(lantern, tor(0.30, 0.007, 40, 6), mGoldDk, 0, 0.235, 0).rotation.x = Math.PI / 2;
    M(lantern, tor(0.30, 0.007, 40, 6), mGoldDk, 0, -0.235, 0).rotation.x = Math.PI / 2;

    // 上盖（雕花木 + 金箍 + 挂环 + 红绸结）
    var top = G(lantern, 0, 0.33, 0);
    lathe(top, mWoodDk, [[0.215, -0.02], [0.262, 0.0], [0.262, 0.045], [0.200, 0.078], [0.110, 0.105], [0.050, 0.115]], 28);
    M(top, tor(0.264, 0.012, 36, 8), mGold, 0, 0.02, 0).rotation.x = Math.PI / 2;
    M(top, tor(0.20, 0.008, 32, 6), mGold, 0, 0.082, 0).rotation.x = Math.PI / 2;
    M(top, sph(0.034, 12, 10), mGold, 0, 0.150, 0);
    var ringTop = M(top, tor(0.052, 0.012, 20, 8), mGold, 0, 0.215, 0);
    // 红绸结（两耳 + 穗）
    lock(top, mSilk, 0.16, 0.08, 0.03, -0.055, 0.148, 0.02, 0.2, 0.4, 1.0);
    lock(top, mSilk, 0.16, 0.08, 0.03, 0.055, 0.148, 0.02, 0.2, -0.4, -1.0);
    // 下盖（对称）
    var bot = G(lantern, 0, -0.33, 0);
    lathe(bot, mWoodDk, [[0.050, -0.115], [0.110, -0.105], [0.200, -0.078], [0.262, -0.045], [0.262, 0.0], [0.215, 0.02]], 28);
    M(bot, tor(0.264, 0.012, 36, 8), mGold, 0, -0.02, 0).rotation.x = Math.PI / 2;
    M(bot, sph(0.040, 12, 10), mGold, 0, -0.135, 0);
    // 底部流苏：金顶珠 + 7 缕长短红穗 + 中间金线长穗
    M(bot, sph(0.050, 12, 10), mGold, 0, -0.175, 0);
    for (var t = 0; t < 7; t++) {
      var ta = (t - 3) * 0.36;
      var tg = G(bot, Math.sin(ta) * 0.055, -0.20, Math.cos(ta) * 0.055);
      tg.rotation.x = -Math.cos(ta) * 0.10; tg.rotation.z = Math.sin(ta) * 0.10;
      lock(tg, t % 2 ? mSilk : mSilkRed, 0.44 + (t % 3) * 0.05, 0.060, 0.024, 0, 0, 0, 0, 0, 0);
      M(tg, sph(0.020, 8, 6), mGold, 0, -0.16, 0, 1, 0.8, 1);
    }
    lock(bot, mGoldDk, 0.56, 0.038, 0.02, 0, -0.20, 0, 0, 0, 0);

    // 纸面五官（head 组，随 headRY 左右看）
    var head = G(lantern, 0, 0.03, 0);
    var eyes = [];
    [-1, 1].forEach(function (sx) {
      // 眼型：杏仁眼眶 + 琥珀发光眼 + 竖瞳 + 高光
      M(head, sph(0.5, 16, 12), mat(0x9a4526, { r: 0.6 }), sx * 0.148, 0.040, 0.372, 0.158, 0.108, 0.09);
      eyes.push(beastEye(head, sx * 0.148, 0.040, 0.396, 0, sx * 0.22, 0, 0.074, 0.072, 0xffd066, 1.5, mEye));
      M(head, sph(0.5, 12, 8), mDark, sx * 0.148, 0.038, 0.434, 0.020, 0.056, 0.014);
      M(head, sph(0.5, 8, 6), mat(0xffffff, { r: 0.1, e: 0xffffff, ei: 0.8 }), sx * 0.148 - 0.025, 0.066, 0.438, 0.018, 0.018, 0.010);
      // 弯眉（细）
      curve(head, [[sx * 0.070, 0.130, 0.392], [sx * 0.145, 0.154, 0.378], [sx * 0.222, 0.132, 0.345]], 0.007, mat(0x6a2a1c, { r: 0.55 }), 10, 6);
      // 眼线尾
      curve(head, [[sx * 0.200, 0.068, 0.360], [sx * 0.238, 0.086, 0.336], [sx * 0.262, 0.108, 0.316]], 0.006, mat(0x6a2a1c, { r: 0.55 }), 6, 5);
    });
    // 小嘴（金鱼嘴式微笑）
    M(head, sph(0.5, 12, 8), mLipRed, 0, -0.082, 0.398, 0.088, 0.028, 0.050);
    M(head, sph(0.5, 12, 8), mLipRed, 0, -0.100, 0.396, 0.070, 0.028, 0.046);
    curve(head, [[-0.070, -0.072, 0.413], [0, -0.090, 0.430], [0.070, -0.072, 0.413]], 0.007, mDark, 10, 5);
    // 额心金焰
    M(head, oct(0.032), mGold, 0, 0.180, 0.365, 1, 1.5, 0.4);
    M(head, oct(0.016), mat(0xffe6a0, { r: 0.2, e: 0xffd070, ei: 1.4 }), 0, 0.185, 0.378, 1, 1.4, 0.4);

    // 两侧飘袖（armL/armR → foreL/foreR 两级骨骼）
    function arm(sx) {
      var a = G(lantern, sx * 0.385, 0.115, 0.0);
      a.rotation.z = sx * -0.12;
      M(a, sph(0.045, 12, 10), mGold, -sx * 0.01, 0.0, 0);
      lathe(a, mSilkHi, [[0.105, -0.30], [0.098, -0.27], [0.070, -0.10], [0.050, 0.0]], 18);
      lathe(a, mSilkRed, [[0.108, -0.31], [0.112, -0.29], [0.100, -0.265]], 18);
      var f = G(a, 0, -0.29, 0);
      ribbon(f, sx < 0 ? mSilkHi : mSilk, 0.50, 0.060, 1.4, sx * 0.6, 0.01, 0.02, 0.0, 0.06, 0, sx * 0.10);
      lock(f, mSilk, 0.28, 0.050, 0.022, -sx * 0.03, 0.0, 0.02, 0.05, 0, sx * 0.10);
      return { a: a, f: f };
    }
    var amL = arm(-1), amR = arm(1);

    // 身周暖光浮尘
    for (var p = 0; p < 6; p++) {
      var pa = p * 1.9 + 0.3, pr = 0.56 + (p % 2) * 0.08;
      M(root, sph(0.018, 8, 6), mat(0xffe2a0, { r: 0.2, e: 0xffc868, ei: 1.8 }), Math.cos(pa) * pr, 0.55 + p * 0.19, Math.sin(pa) * pr * 0.7);
    }
    root.position.y = baseY;
    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    return {
      kind: 'deng', root: root, body: body, head: head, armL: amL.a, armR: amR.a, foreL: amL.f, foreR: amR.f,
      legL: null, legR: null, shinL: null, shinR: null, eyes: eyes, hover: true, baseY: baseY,
      lamp: lamp, mats: collectMats(root),
      cfg: { name: '灯笼魅', hp: 3, speed: 2.05, dmg: 13, range: 1.55, aggro: 6.4 }, sk: { name: '灯焰', pre: 0.50, cd: 5.0, dmg: 7, range: 6.0, minR: 2.0, half: 0.61, burn: 1.0, tickDmg: 7, tickEvery: 0.5, kind: 'flame' }
    };
  }

  /* ============================ 9. 纸鸢煞（燕形纸鸢・戏曲脸谱） ============================ */
  function makeKite() {
    var baseY = 0.25;
    var root = new T.Group(), body = G(root, 0, 0, 0);
    var mIvory = mat(0xf6efe2, { r: 0.62 }), mCrimson = mat(0xa82a31, { r: 0.6 }), mCrimsonDk = mat(0x7a1a24, { r: 0.62 }), mGold = mat(0xe0b85a, { r: 0.3, m: 0.55 }), mGoldDk = mat(0xb98f3c, { r: 0.4, m: 0.5 });
    var mBamboo = mat(0x8a6a3a, { r: 0.5 }), mRibbon = mat(0xf4e6cc, { r: 0.55, ds: true }), mRibbonR = mat(0xb83038, { r: 0.55, ds: true });
    var mEye = mat(0xffc94a, { r: 0.22, e: 0xffb030, ei: 1.5 }), mDark = mat(0x1f1718, { r: 0.5 }), mBeak = mat(0xe2b25a, { r: 0.42 }), mBeakDk = mat(0xb8852e, { r: 0.5 });

    // 躯干：白胸 + 绯背
    M(body, sph(0.5, 24, 18), mIvory, 0, 1.10, 0.04, 0.42, 0.62, 0.38);
    M(body, sph(0.5, 24, 18), mCrimson, 0, 1.13, -0.035, 0.44, 0.60, 0.36);
    // 胸前金凤纹饰（简化：金项圈 + 胸符）
    var collar = M(body, tor(0.165, 0.016, 26, 8), mGold, 0, 1.285, 0.03); collar.rotation.x = Math.PI / 2 + 0.16;
    M(body, oct(0.070), mGold, 0, 1.15, 0.185, 0.9, 1.25, 0.3);
    M(body, oct(0.050), mCrimson, 0, 1.15, 0.196, 0.9, 1.25, 0.3);
    // 胸口小铃铛
    M(body, sph(0.034, 12, 10), mGold, 0, 1.04, 0.215);
    M(body, sph(0.014, 8, 6), mDark, 0, 1.025, 0.243);
    lock(body, mat(0xd23a40, { r: 0.55, ds: true }), 0.10, 0.030, 0.016, 0, 1.015, 0.222, 0.10, 0, 0);

    // 尾羽（三片燕尾，带金眼斑）
    [[-1, 0.90, -0.11, 0.34], [0, 0.92, -0.13, 0.0], [1, 0.90, -0.11, -0.34]].forEach(function (t, i) {
      var g = G(body, t[0] * 0.075, t[1], t[2]); g.rotation.x = 0.92; g.rotation.z = t[3];
      lock(g, i === 1 ? mCrimson : mCrimsonDk, 0.46, 0.20, 0.030, 0, 0, 0, 0, 0, 0);
      lock(g, mIvory, 0.24, 0.10, 0.024, 0, -0.19, 0.004, 0, 0, 0);
      M(g, sph(0.5, 12, 8), mGold, 0, -0.325, 0.012, 0.070, 0.090, 0.026);
      M(g, sph(0.5, 10, 8), mDark, 0, -0.325, 0.022, 0.036, 0.048, 0.018);
    });

    // 纸鸢飘尾（3 缕，带蝴蝶结）
    var tails = [];
    for (var ti = 0; ti < 3; ti++) {
      var tg = G(body, (ti - 1) * 0.085, 0.80, -0.13);
      tg.rotation.x = -1.05; tg.rotation.z = (ti - 1) * 0.26;
      ribbon(tg, ti === 1 ? mRibbon : mRibbonR, 0.56, 0.042, 1.8, ti * 1.2, 0, 0, 0, 0, 0, 0);
      for (var k = 0; k < 2; k++) {
        var by = -0.20 - k * 0.22;
        var b1 = M(tg, sph(0.5, 10, 8), mGold, -0.036, by, 0, 0.060, 0.040, 0.020); rot(b1, 0, 0, 0.5 + k * 0.2);
        var b2 = M(tg, sph(0.5, 10, 8), mGold, 0.036, by, 0, 0.060, 0.040, 0.020); rot(b2, 0, 0, -0.5 - k * 0.2);
        M(tg, sph(0.016, 8, 6), mGoldDk, 0, by, 0.004);
      }
      lock(tg, ti === 1 ? mGold : mCrimson, 0.08, 0.030, 0.016, 0, -0.55, 0, 0, 0, 0);
      tails.push(tg);
    }

    // 双翼：纸面（渐变 + 竹骨纹理）+ 飞羽（绯白相间）+ 金肩珠
    var wingTex = tex(512, 256, function (g, w, h) {
      // 坐标：x=0 翼根 → x=w 翼尖；y=0 前缘 → y=h 后缘
      var gr = g.createLinearGradient(0, 0, w, 0);
      gr.addColorStop(0, '#fbf4e6'); gr.addColorStop(0.55, '#f6e2c8'); gr.addColorStop(0.82, '#c9504a'); gr.addColorStop(1, '#8f1f2a');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      // 羽脉
      g.strokeStyle = 'rgba(168,42,49,0.55)'; g.lineWidth = 5;
      for (var i = 0; i < 6; i++) { g.beginPath(); g.moveTo(0, 50 + i * 30); g.quadraticCurveTo(w * 0.5, 20 + i * 36, w, 60 + i * 30); g.stroke(); }
      // 竹骨（金线）
      g.strokeStyle = 'rgba(224,184,90,0.9)'; g.lineWidth = 6;
      for (i = 0; i < 4; i++) { g.beginPath(); g.moveTo(w * (0.15 + i * 0.22), 0); g.lineTo(w * (0.10 + i * 0.24), h); g.stroke(); }
      g.fillStyle = 'rgba(168,42,49,0.8)';
      for (i = 0; i < 9; i++) { g.beginPath(); g.arc(w * 0.60 + i * 16, h - 24, 5, 0, Math.PI * 2); g.fill(); }
      // 翼尖金印
      g.strokeStyle = '#e0b85a'; g.lineWidth = 8; g.beginPath(); g.arc(w - 58, 96, 34, 0, Math.PI * 2); g.stroke();
    });
    var mWing = mat(0xffffff, { r: 0.58, map: wingTex, ds: true });
    function wing(sx) {
      var w = G(body, sx * 0.135, 1.275, 0.0);
      // 纸翼主体：自翼根沿 ±X 展开、略向下弧
      var shape = new T.Shape();
      var S = sx;
      shape.moveTo(0, 0.085);
      shape.quadraticCurveTo(S * 0.34, 0.26, S * 0.66, 0.225);
      shape.quadraticCurveTo(S * 0.90, 0.155, S * 0.97, 0.02);
      shape.quadraticCurveTo(S * 0.86, -0.02, S * 0.80, -0.085);
      shape.quadraticCurveTo(S * 0.70, -0.03, S * 0.62, -0.115);
      shape.quadraticCurveTo(S * 0.50, -0.045, S * 0.42, -0.150);
      shape.quadraticCurveTo(S * 0.30, -0.06, S * 0.20, -0.140);
      shape.quadraticCurveTo(S * 0.10, -0.055, 0, -0.095);
      shape.closePath();
      var geo = new T.ExtrudeGeometry(shape, { depth: 0.018, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 2, curveSegments: 14 });
      geo.translate(0, 0, -0.009);
      // 手动 UV：x∈[0,0.97] → 0..1；y∈[-0.15,0.26] → 1..0
      var pos = geo.attributes.position, uv = geo.attributes.uv;
      for (var i = 0; i < pos.count; i++) {
        var px = pos.getX(i) * S, py = pos.getY(i);
        uv.setXY(i, Math.min(1, Math.max(0, px / 0.97)), Math.min(1, Math.max(0, (0.26 - py) / 0.41)));
      }
      uv.needsUpdate = true;
      var wm = M(w, geo, mWing, 0, 0, 0);
      wm.rotation.x = -0.10;
      // 前缘竹骨
      curve(w, [[S * 0.02, 0.09, 0.022], [S * 0.30, 0.22, 0.022], [S * 0.62, 0.225, 0.020], [S * 0.90, 0.125, 0.016], [S * 0.965, 0.02, 0.008]], 0.014, mBamboo, 18, 6);
      // 飞羽（后缘 5 片，绯白相间，片形飘逸带弯）
      var fl = [[0.14, -0.11, 0.34, 0.36], [0.28, -0.135, 0.40, 0.52], [0.42, -0.145, 0.44, 1.28], [0.56, -0.12, 0.44, 1.36], [0.70, -0.085, 0.40, 1.44]];
      for (var k = 0; k < 5; k++) {
        var f = fl[k];
        var fg = G(w, S * (f[0] + 0.02), f[1] + 0.02, 0.0);
        fg.rotation.z = S * (f[3] - Math.PI * 0.5) * -1;
        lock(fg, (k === 1 || k === 3) ? mCrimson : mIvory, f[2], 0.16, 0.022, 0, 0, 0, -0.10, 0, S * 0.30);
        if (k === 2 || k === 4) lock(fg, mCrimsonDk, f[2] * 0.80, 0.11, 0.018, S * 0.01, -0.02, 0.006, -0.10, 0, S * 0.30);
      }
      // 翼尖金羽
      lock(w, mGold, 0.26, 0.085, 0.024, S * 0.86, 0.075, 0.012, 0.1, 0, S * -1.15);
      // 金肩珠
      M(w, sph(0.052, 14, 10), mGold, 0, 0.03, 0.012, 1, 1, 0.85);
      return w;
    }
    var wingL = wing(-1), wingR = wing(1);

    // 头：白首 + 绯冠 + 凤翎 + 戏曲脸谱眼 + 金喙
    var head = G(body, 0, 1.47, 0.075);
    M(head, sph(0.5, 24, 18), mIvory, 0, 0.0, 0, 0.32, 0.30, 0.32);
    M(head, sph(0.5, 22, 16), mCrimson, 0, 0.052, -0.025, 0.325, 0.275, 0.31);
    // 冠羽（三根，后掠）
    [[-0.036, 0.160, -0.040, 0.26, 0.30], [0.0, 0.185, -0.055, 0.34, 0.0], [0.036, 0.160, -0.040, 0.26, -0.30]].forEach(function (c, i) {
      var cg = G(head, c[0], c[1], c[2]); cg.rotation.x = 0.95; cg.rotation.z = c[4];
      lock(cg, i === 1 ? mGold : mCrimson, c[3], 0.062, 0.020, 0, 0, 0, 0, 0, 0);
      if (i === 1) M(cg, sph(0.5, 10, 8), mCrimson, 0, -c[3] * 0.55, 0.010, 0.055, 0.075, 0.018);
      M(cg, sph(0.020, 10, 8), mGold, 0, -c[3] * 0.50, 0.0, 1, 1.3, 0.7);
    });
    // 下颌白羽 + 颊羽
    M(head, sph(0.5, 18, 12), mIvory, 0, -0.085, 0.035, 0.26, 0.18, 0.26);
    lock(head, mIvory, 0.16, 0.09, 0.024, -0.135, -0.035, 0.02, 0, 0.5, 0.95);
    lock(head, mIvory, 0.16, 0.09, 0.024, 0.135, -0.035, 0.02, 0, -0.5, -0.95);
    // 脸谱眼：深眼眶 + 金瞳 + 竖瞳 + 红眼线飞挑
    var eyes = [];
    [-1, 1].forEach(function (sx) {
      M(head, sph(0.5, 16, 12), mat(0xd8d0c4, { r: 0.6 }), sx * 0.082, 0.030, 0.132, 0.105, 0.085, 0.05);
      eyes.push(beastEye(head, sx * 0.082, 0.030, 0.150, 0, sx * 0.28, 0, 0.056, 0.052, 0xffc94a, 1.5, mEye));
      M(head, sph(0.5, 10, 8), mDark, sx * 0.082, 0.028, 0.172, 0.018, 0.044, 0.010);
      M(head, sph(0.5, 8, 6), mat(0xffffff, { r: 0.1, e: 0xffffff, ei: 0.8 }), sx * 0.082 - 0.020, 0.048, 0.174, 0.014, 0.014, 0.008);
      // 戏曲上挑眼线（细）
      curve(head, [[sx * 0.045, 0.056, 0.132], [sx * 0.095, 0.070, 0.126], [sx * 0.142, 0.058, 0.108]], 0.007, mCrimson, 8, 6);
      curve(head, [[sx * 0.126, 0.058, 0.108], [sx * 0.168, 0.082, 0.086], [sx * 0.198, 0.112, 0.060]], 0.007, mCrimson, 8, 6);
      // 眉（细红，上挑）
      curve(head, [[sx * 0.040, 0.100, 0.128], [sx * 0.090, 0.114, 0.122], [sx * 0.140, 0.112, 0.104]], 0.006, mCrimsonDk, 8, 6);
    });
    // 额心金焰印
    M(head, oct(0.028), mGold, 0, 0.105, 0.110, 1, 1.5, 0.4);
    // 喙：上喙（钩）+ 下喙
    var bk = G(head, 0, -0.018, 0.150); bk.rotation.x = 1.72;
    var upb = M(bk, cone(0.056, 0.22, 10), mBeak, 0, 0.085, 0, 1.0, 1.0, 0.78);
    M(bk, sph(0.5, 10, 8), mBeak, 0, 0.185, 0.0, 0.050, 0.062, 0.036);
    var lb = G(head, 0, -0.058, 0.150); lb.rotation.x = 1.90;
    M(lb, cone(0.040, 0.13, 8), mBeakDk, 0, 0.055, 0, 1.0, 1.0, 0.70);

    root.position.y = baseY;
    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    var rig = {
      kind: 'kite', root: root, body: body, head: head, armL: wingL, armR: wingR, foreL: null, foreR: null,
      legL: null, legR: null, shinL: null, shinR: null, eyes: eyes, hover: true, baseY: baseY, wings: [wingL, wingR], tails: tails,
      mats: collectMats(root),
      cfg: { name: '纸鸢煞', hp: 2, speed: 3.15, dmg: 10, range: 1.5, aggro: 7.4 }, sk: { name: '俯冲', pre: 0.50, cd: 5.0, dmg: 11, range: 9.0, minR: 3.0, dist: 6.0, kind: 'dive' }
    };
    return rig;
  }

  /* ---------- 导出 ---------- */
  var MAKERS = { elf: makeElf, mage: makeMage, zombie: makeZombie, immortal: makeImmortal, xiao: makeXiao, san: makeSan, shi: makeShi, deng: makeDeng, kite: makeKite };
  global.DaoFig = {
    v: 4.0,
    kinds: Object.keys(MAKERS),
    make: function (kind) { var f = MAKERS[kind]; if (!f) return null; return f(); }
  };
})(window);