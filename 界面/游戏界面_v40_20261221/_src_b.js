/* ==========================================================================
   第 2 部分：通用人形骨架 + 人形四角（山精灵女 / 星官术士 / 行尸 / 白衣剑仙）
   ========================================================================== */
  function skinMats(skin) {
    return { mSkin: mat(skin, { r: 0.52 }), mSkinSh: mat(shade(skin, 0.90), { r: 0.62 }), mSkinHi: mat(shade(skin, 1.05), { r: 0.46 }) };
  }

  /* 通用人形骨架：髋部为根（HIP=0.92），腿直立在 root 下，躯干/手臂/头挂在 torso 下 */
  function bodyBase(o) {
    o = o || {};
    var male = !!o.male;
    var root = new T.Group();
    var HIP = o.hip || 0.92;
    var torso = G(root, 0, HIP, 0);
    var tw = o.tw || (male ? 1.08 : 0.96);
    var mCloth = o.mCloth, mSleeve = o.mSleeve || mCloth, mFore = o.mFore || o.mSkin, mLeg = o.mLeg || mCloth, mLegLow = o.mLegLow || mLeg, mHand = o.mHand || o.mSkin;
    var prof = [[0.148, -0.03], [0.158, 0.015], [0.150, 0.07], [0.120 * tw, 0.15], [0.126 * tw, 0.22], [0.152 * tw, 0.30], [0.158 * tw, 0.355], [0.142 * tw, 0.415], [0.082 * tw, 0.458], [0.044, 0.478]];
    var torsoMesh = lathe(torso, mCloth, prof, 28); torsoMesh.scale.z = o.torsoZ || 0.70;
    M(torso, cyl(0.043, 0.052, 0.11, 16), o.mSkin, 0, 0.505, 0);
    var head = G(torso, 0, 0.605, 0.004);
    function arm(sx) {
      var a = G(torso, sx * 0.170 * (male ? 1.08 : 1.0), 0.408, 0);
      var _out = sx < 0 ? (o.armOut == null ? 0.14 : o.armOut) : (o.armOutR == null ? (o.armOut == null ? 0.14 : o.armOut) : o.armOutR);
      a.rotation.z = sx * _out;
      M(a, sph(0.068, 18, 14), mCloth, 0, 0.004, 0, 1.0, 0.92, 0.92);
      limb(a, mSleeve, 0.265, 0.054, 0.045, 0.050, 16);
      var e = G(a, 0, -0.265, 0);
      M(e, sph(0.046, 14, 10), mSleeve, 0, 0, 0);
      limb(e, mFore, 0.245, 0.043, 0.029, 0.040, 16);
      var h = G(e, 0, -0.245, 0);
      M(h, sph(0.5, 14, 10), mHand, 0, -0.038, 0.004, 0.070, 0.096, 0.040);
      for (var k = 0; k < 4; k++) {
        var fg = M(h, cap(0.0078, 0.040, 6), mHand, -0.0255 + k * 0.017, -0.098 + Math.abs(k - 1.5) * 0.004, 0.004);
        fg.rotation.x = -0.14 - Math.abs(k - 1.5) * 0.04;
      }
      var th = M(h, cap(0.0085, 0.028, 6), mHand, -0.028 * sx, -0.048, 0.016);
      rot(th, -0.35, 0, sx * 0.7);
      return { a: a, e: e, h: h };
    }
    var armL = arm(-1), armR = arm(1);
    function leg(sx) {
      var l = G(root, sx * 0.078, HIP - 0.02, 0);
      limb(l, mLeg, 0.42, 0.084, 0.060, 0.074, 16);
      var k = G(l, 0, -0.42, 0);
      M(k, sph(0.060, 16, 12), mLegLow, 0, 0, 0);
      limb(k, mLegLow, 0.40, 0.058, 0.038, 0.052, 16);
      var f = G(k, 0, -0.405, 0.012);
      M(f, sph(0.5, 16, 10), o.mShoe || mCloth, 0, 0.012, 0.045, 0.104, 0.070, 0.250);
      M(f, sph(0.5, 14, 8), o.mShoe || mCloth, 0, 0.034, -0.045, 0.090, 0.085, 0.110);
      return { l: l, k: k, f: f };
    }
    var legL = leg(-1), legR = leg(1);
    return {
      root: root, torso: torso, torsoMesh: torsoMesh, head: head, HIP: HIP,
      armL: armL, armR: armR, legL: legL, legR: legR,
      mCloth: mCloth, mSleeve: mSleeve, mFore: mFore, mLeg: mLeg, mLegLow: mLegLow, mHand: mHand
    };
  }

  /* 宽袖（钟形，自肩下垂，开口朝下） */
  function bellSleeve(a, m, mCuff, long, wide) {
    var L = long || 0.36, R = wide || 0.105;
    lathe(a, m, [[R, -L], [R * 0.93, -L + 0.04], [R * 0.70, -L * 0.42], [0.066, -0.02]], 22);
    if (mCuff) {
      var c = M(a, tor(R * 0.985, 0.009, 24, 8), mCuff, 0, -L, 0);
      c.rotation.x = Math.PI / 2;
    }
  }
  /* 交领：两条白色领缘在胸前交叉（z 为胸前表面深度，自动按比例缩放） */
  function crossedCollar(torso, mTrim, z) {
    var k = (z || 0.105) / 0.105;
    curve(torso, [[-0.088, 0.452, 0.035 * k], [-0.070, 0.40, 0.095 * k], [-0.026, 0.315, 0.118 * k], [0.048, 0.205, 0.108 * k], [0.060, 0.175, 0.104 * k]], 0.0095, mTrim, 16, 6);
    curve(torso, [[0.088, 0.452, 0.035 * k], [0.070, 0.40, 0.095 * k], [0.026, 0.315, 0.118 * k], [-0.030, 0.215, 0.110 * k], [-0.040, 0.185, 0.106 * k]], 0.0085, mTrim, 16, 6);
  }
  /* 发花/发饰：五瓣花 */
  function flower(parent, mPetal, mCore, r, x, y, z, ry, rx) {
    var g = G(parent, x, y, z); rot(g, rx || 0, ry || 0, 0);
    for (var i = 0; i < 5; i++) {
      var a = i / 5 * Math.PI * 2;
      var p = M(g, sph(0.5, 12, 8), mPetal, Math.cos(a) * r * 0.62, Math.sin(a) * r * 0.62, 0, r * 0.86, r * 0.52, 0.018);
      p.rotation.z = a;
    }
    M(g, sph(r * 0.34, 12, 10), mCore, 0, 0, 0.012);
    return g;
  }

  /* ============================ 1. 山精灵女 · 阿菁 ============================ */
  function makeElf() {
    var SK = 0xf6e3d3, sk = skinMats(SK);
    var mHair = mat(0x3e8e89, { r: 0.36 }), mHairHi = mat(0x79cfbf, { r: 0.32 }), mHairBack = mat(0x3e8e89, { r: 0.42, ds: true });
    var mCloth = mat(0xf5f6ef, { r: 0.76 }), mSkirt = mat(0xbfe6d8, { r: 0.70 }), mRobe = mat(0x7ecab9, { r: 0.66, ds: true });
    var mTrim = mat(0x2c7d75, { r: 0.5 }), mWhite = mat(0xffffff, { r: 0.5, ds: true }), mGold = mat(0xd8b45a, { r: 0.3, m: 0.55 }), mShoe = mat(0xf7f7f2, { r: 0.55 });
    var C = Object.assign({}, sk, {
      mHair: mHair, mHairHi: mHairHi, mLash: mat(0x1d3a3a, { r: 0.5 }), mLip: mat(0xd77f7f, { r: 0.42 }),
      mSclera: mat(0xfcf9f3, { r: 0.25 }), browC: 0x2e6a66,
      eye: { iris: 0x2f8b9e, iris2: 0xa9f0f0, brow: 0x2e6a66, w: 0.066, h: 0.074 },
      face: { lipW: 0.052 }
    });
    var B = bodyBase({ skin: SK, mSkin: sk.mSkin, mCloth: mCloth, mSleeve: mCloth, mFore: sk.mSkin, mLeg: mSkirt, mLegLow: sk.mSkin, mShoe: mShoe, tw: 0.94, torsoZ: 0.68, armOut: 0.17 });
    var root = B.root, torso = B.torso, head = B.head;
    buildHumanHead(head, C);

    // 裙：象牙白衬裙 → 淡青长裙 → 深青裙边
    lathe(torso, mat(0xfafaf5, { r: 0.74 }), [[0.316, -0.885], [0.310, -0.862], [0.292, -0.838], [0.240, -0.60]], 36, 12, 0.036);
    lathe(torso, mSkirt, [[0.300, -0.825], [0.286, -0.805], [0.256, -0.60], [0.216, -0.40], [0.186, -0.20], [0.158, -0.04], [0.132, 0.08], [0.122, 0.15]], 36, 12, 0.036);
    lathe(torso, mTrim, [[0.280, -0.802], [0.288, -0.782], [0.280, -0.755]], 36, 12, 0.036).scale.z = 0.92;
    // 外衫：开襟（留前襟），双白边
    lathe(torso, mRobe, [[0.278, -0.60], [0.262, -0.52], [0.240, -0.40], [0.214, -0.27], [0.196, -0.16], [0.178, -0.04], [0.162, 0.06], [0.150, 0.14], [0.154, 0.24], [0.162, 0.34], [0.170, 0.405], [0.150, 0.448]], 40, 0, 0, 1, 1, 0.96, Math.PI * 0.24, Math.PI * 1.52);
    [-1, 1].forEach(function (sx) {
      var ph = 0.24 * Math.PI, sn = Math.sin(ph), cs = Math.cos(ph);
      var pts = [[0.150, 0.448], [0.170, 0.405], [0.162, 0.34], [0.154, 0.24], [0.150, 0.14], [0.162, 0.06], [0.178, -0.04], [0.196, -0.16], [0.214, -0.27], [0.240, -0.40], [0.262, -0.52], [0.278, -0.60]];
      curve(torso, pts.map(function (p) { return [sx * p[0] * sn, p[1], p[0] * cs * 0.96]; }), 0.0062, mTrim, 26, 6);
    });
    crossedCollar(torso, mWhite, 0.105);
    // 腰带（白）+ 细青边 + 蝴蝶结 + 飘带
    lathe(torso, mTrim, [[0.132, 0.088], [0.142, 0.098], [0.140, 0.115]], 28).scale.z = 0.80;
    lathe(torso, mat(0xffffff, { r: 0.5 }), [[0.140, 0.115], [0.152, 0.132], [0.152, 0.168], [0.138, 0.182]], 28).scale.z = 0.80;
    var bow = G(torso, 0.105, 0.135, 0.112); rot(bow, 0, 0.35, 0.1);
    M(bow, sph(0.024, 12, 10), mWhite, 0, 0, 0, 1.0, 0.85, 0.7);
    lock(bow, mWhite, 0.10, 0.055, 0.016, -0.045, 0.015, 0, -0.2, 0.5, 1.25);
    lock(bow, mWhite, 0.10, 0.055, 0.016, 0.045, 0.015, 0, -0.2, -0.5, -1.25);
    ribbon(torso, mWhite, 0.46, 0.050, 1.1, 0.2, 0.125, 0.13, 0.10, -0.06, 0.3, 0.10);
    ribbon(torso, mWhite, 0.40, 0.048, 1.3, 1.6, 0.09, 0.13, 0.115, -0.04, 0.2, -0.06);
    // 腰带后飘带
    ribbon(torso, mWhite, 0.80, 0.062, 1.7, 0.4, -0.04, 0.14, -0.108, 0.20, 0, -0.08);
    ribbon(torso, mTrim, 0.60, 0.045, 1.4, 2.1, 0.05, 0.14, -0.110, 0.16, 0, 0.10);
    // 大袖
    bellSleeve(B.armL.a, mRobe, mWhite, 0.37, 0.108);
    bellSleeve(B.armR.a, mRobe, mWhite, 0.37, 0.108);
    lathe(B.armL.a, mat(0xfbfbf6, { r: 0.7 }), [[0.078, -0.33], [0.062, -0.24], [0.050, -0.12], [0.056, -0.02]], 18);
    lathe(B.armR.a, mat(0xfbfbf6, { r: 0.7 }), [[0.078, -0.33], [0.062, -0.24], [0.050, -0.12], [0.056, -0.02]], 18);

    // 发型：淡青长发 + 鬓发 + 后披发 + 高髻 + 花簪 + 发带
    hairCap(head, mHair, 0.99, -0.16);
    bangsDefault(head, mHair, mHairHi);
    hairSide(head, mHair, mHairHi, 0.36, 0.118, 0.028);
    hairBackShell(head, mHairBack, 0.60, 0.158, 0.06);
    lock(head, mHairHi, 0.52, 0.062, 0.028, -0.075, -0.01, -0.135, 0.12, 0.18, 0.05);
    lock(head, mHairHi, 0.50, 0.056, 0.026, 0.070, -0.01, -0.138, 0.12, -0.18, -0.05);
    var bun = M(head, sph(0.072, 18, 14), mHair, 0.028, 0.150, -0.055, 1.15, 0.82, 1.0);
    rot(bun, -0.25, 0, -0.12);
    // 花簪：右侧花 + 金叶 + 珠串
    flower(head, mat(0xfff7ee, { r: 0.45 }), mGold, 0.052, 0.105, 0.108, 0.070, 0.55, -0.35);
    flower(head, mat(0xd8f3ea, { r: 0.45 }), mGold, 0.036, 0.128, 0.072, 0.050, 0.75, -0.5);
    var pin = M(head, cyl(0.006, 0.006, 0.24, 8), mGold, 0.045, 0.145, -0.04); rot(pin, 0.1, 0, 1.15);
    M(head, oct(0.020), mat(0x9fe6c8, { r: 0.15, e: 0x7fe0c0, ei: 0.5 }), 0.148, 0.186, 0.005, 1, 1.3, 1);
    M(head, sph(0.012, 8, 6), mGold, 0.165, 0.095, 0.012);
    M(head, sph(0.009, 8, 6), mat(0xfff7ee, { r: 0.3 }), 0.163, 0.070, 0.014);
    ribbon(head, mWhite, 0.36, 0.034, 1.5, 0.6, -0.055, 0.155, -0.07, 0.42, 0, 0.45);
    ribbon(head, mat(0xa9e6d2, { r: 0.5, ds: true }), 0.30, 0.028, 1.7, 1.9, -0.075, 0.150, -0.075, 0.46, 0, 0.62);

    // 灵翼（两对，半透明玉色翅脉）
    var wingTex = tex(256, 384, function (g, w, h) {
      g.clearRect(0, 0, w, h);
      function wing(c, top, spread) {
        g.beginPath();
        g.moveTo(c, top + 30);
        g.bezierCurveTo(c - spread, top + 90, c - spread * 0.95, top + 250, c - spread * 0.25, top + 330);
        g.quadraticCurveTo(c, top + 360, c + spread * 0.22, top + 320);
        g.bezierCurveTo(c + spread * 0.72, top + 230, c + spread * 0.6, top + 70, c, top + 30);
        g.closePath();
        var gr = g.createLinearGradient(0, top, 0, top + 360);
        gr.addColorStop(0, 'rgba(235,255,245,0.92)'); gr.addColorStop(0.45, 'rgba(165,235,215,0.72)'); gr.addColorStop(1, 'rgba(110,205,190,0.30)');
        g.fillStyle = gr; g.fill();
        g.lineWidth = 4; g.strokeStyle = 'rgba(255,246,214,0.95)'; g.stroke();
        g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.55)';
        for (var k = 0; k < 4; k++) { g.beginPath(); g.moveTo(c, top + 46); g.quadraticCurveTo(c - spread * 0.5 + k * spread * 0.3, top + 190, c - spread * 0.35 + k * spread * 0.24, top + 300 + k * 8); g.stroke(); }
      }
      wing(128, 14, 112);
    });
    var mWing = mat(0xffffff, { r: 0.25, t: true, o: 0.88, map: wingTex, ds: true, dw: false, e: 0x8fe8d5, ei: 0.42 });
    var wingRig = {};
    [['wL', -1], ['wR', 1]].forEach(function (it) {
      var sx = it[1];
      var wg = G(torso, sx * 0.050, 0.305, -0.105);
      wg.rotation.set(-0.30, 0, -1.15 * sx);
      var wm = M(wg, new T.PlaneGeometry(0.34, 0.52), mWing, 0, 0.24, 0);
      wm.scale.x = sx < 0 ? 1 : -1;
      var low = G(wg, 0, 0.02, 0.004); low.rotation.z = sx * 0.56;
      var lm = M(low, new T.PlaneGeometry(0.23, 0.32), mWing, 0, 0.13, 0);
      lm.scale.x = sx < 0 ? 1 : -1;
      wingRig[it[0]] = wg;
    });
    // 身周灵光点
    var motes = [];
    for (var i = 0; i < 7; i++) {
      var a = i * 1.7, rr = 0.30 + (i % 3) * 0.09;
      var mo = M(root, sph(0.016, 8, 6), mat(0xe8fff4, { r: 0.2, e: 0xa9f5dc, ei: 1.6 }), Math.cos(a) * rr, 0.35 + i * 0.19, Math.sin(a) * rr * 0.7);
      motes.push(mo);
    }
    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    return { kind: 'elf', root: root, torso: torso, armL: B.armL.a, armR: B.armR.a, legL: B.legL.l, legR: B.legR.l, head: head, wL: wingRig.wL, wR: wingRig.wR, motes: motes, mats: collectMats(root) };
  }

  /* ============================ 2. 星官术士 ============================ */
  function makeMage() {
    var SK = 0xf0dccb, sk = skinMats(SK);
    var mHair = mat(0x1b2032, { r: 0.36 }), mHairHi = mat(0x39457a, { r: 0.32 }), mHairBack = mat(0x1b2032, { r: 0.42, ds: true });
    var mCloth = mat(0xcfc6ea, { r: 0.72 }), mRobe = mat(0x3a2f7a, { r: 0.64, ds: true }), mCape = mat(0x1f2452, { r: 0.66, ds: true });
    var mTrim = mat(0xc9a24a, { r: 0.34, m: 0.55 }), mSash = mat(0x6a4fb0, { r: 0.55 }), mBoot = mat(0x1c1a2a, { r: 0.5 }), mWood = mat(0x33263c, { r: 0.48 });
    var mOrb = mat(0xd4e2ff, { r: 0.15, e: 0x7f6cff, ei: 1.3 });
    var C = Object.assign({}, sk, {
      mHair: mHair, mHairHi: mHairHi, mLash: mat(0x141824, { r: 0.5 }), mLip: mat(0xb97a7a, { r: 0.45 }),
      mSclera: mat(0xfbf8f3, { r: 0.25 }), browC: 0x1b2032,
      eye: { iris: 0xc98a2e, iris2: 0xffd98a, brow: 0x1b2032, w: 0.064, h: 0.066 },
      face: { lipW: 0.046, cheek: false }
    });
    var B = bodyBase({ male: true, skin: SK, mSkin: sk.mSkin, mCloth: mCloth, mSleeve: mCloth, mFore: sk.mSkin, mLeg: mCloth, mLegLow: mCloth, mShoe: mBoot, tw: 1.06, torsoZ: 0.72, armOut: 0.16, armOutR: 0.34 });
    var root = B.root, torso = B.torso, head = B.head;
    buildHumanHead(head, C);

    // 内裙 + 外袍（开襟，紫蓝 + 金边）
    lathe(torso, mCloth, [[0.225, -0.82], [0.215, -0.80], [0.19, -0.5], [0.165, -0.24], [0.146, -0.02], [0.130, 0.10], [0.128, 0.15]], 32, 10, 0.025);
    lathe(torso, mat(0xece6fb, { r: 0.7 }), [[0.215, -0.865], [0.205, -0.845], [0.185, -0.62], [0.17, -0.5]], 30, 8, 0.02);
    lathe(torso, mRobe, [[0.252, -0.77], [0.242, -0.73], [0.216, -0.5], [0.190, -0.25], [0.170, -0.02], [0.156, 0.12], [0.162, 0.25], [0.172, 0.35], [0.174, 0.41], [0.150, 0.452]], 40, 0, 0, 1, 1, 0.97, Math.PI * 0.16, Math.PI * 1.68);
    lathe(torso, mTrim, [[0.255, -0.775], [0.260, -0.752], [0.251, -0.715]], 40, 0, 0, 1, 1, 0.97, Math.PI * 0.16, Math.PI * 1.68);
    [-1, 1].forEach(function (sx) {
      var ph = 0.16 * Math.PI, sn = Math.sin(ph), cs = Math.cos(ph);
      var pts = [[0.150, 0.452], [0.174, 0.41], [0.172, 0.35], [0.162, 0.25], [0.156, 0.12], [0.170, -0.02], [0.190, -0.25], [0.216, -0.5], [0.242, -0.73], [0.252, -0.77]];
      curve(torso, pts.map(function (p) { return [sx * p[0] * sn, p[1], p[0] * cs * 0.97]; }), 0.0072, mTrim, 26, 6);
    });
    crossedCollar(torso, mat(0xece6fb, { r: 0.55 }), 0.160);
    // 星图披肩（短斗篷）+ 金边 + 星点
    lathe(torso, mCape, [[0.198, 0.360], [0.190, 0.378], [0.158, 0.428], [0.110, 0.464], [0.088, 0.482]], 36, 10, 0.028, 1, 1, 0.72);
    lathe(torso, mTrim, [[0.200, 0.358], [0.208, 0.371], [0.200, 0.385]], 36, 10, 0.028, 1, 1, 0.72);
    for (var i = 0; i < 12; i++) {
      var ph = i * 0.9 + 0.4, yy = 0.380 + (i % 3) * 0.028;
      var rr = 0.196 - (yy - 0.360) * 0.98;
      var st = M(torso, oct(i % 3 === 0 ? 0.020 : 0.013), mat(0xffe6a0, { r: 0.25, m: 0.4, e: 0xffd070, ei: 0.7 }), Math.sin(ph) * rr * 1.0, yy, Math.cos(ph) * rr * 0.72 + 0.006);
      st.scale.z = 0.5;
    }
    // 腰带 + 金扣 + 玉坠流苏
    lathe(torso, mSash, [[0.152, 0.095], [0.168, 0.112], [0.170, 0.172], [0.154, 0.188]], 28);
    M(torso, oct(0.050), mTrim, 0, 0.142, 0.168, 1.0, 1.15, 0.42);
    M(torso, oct(0.022), mat(0xb9a4ff, { r: 0.2, e: 0x9f8cff, ei: 1.0 }), 0, 0.142, 0.186, 1, 1.2, 0.5);
    curve(torso, [[0.085, 0.110, 0.160], [0.095, 0.06, 0.176], [0.092, 0.01, 0.182]], 0.007, mTrim, 10, 5);
    var jade = M(torso, tor(0.028, 0.010, 16, 8), mat(0x9fe0c8, { r: 0.25, e: 0x7fd8b8, ei: 0.3 }), 0.092, -0.005, 0.186); rot(jade, 0, 0.2, 0);
    lock(torso, mat(0xb03040, { r: 0.6 }), 0.20, 0.036, 0.02, 0.092, -0.035, 0.184, 0, 0, 0.05);
    // 大袖（紫蓝 + 金袖口）
    bellSleeve(B.armL.a, mRobe, mTrim, 0.37, 0.112);
    bellSleeve(B.armR.a, mRobe, mTrim, 0.37, 0.112);
    // 后摆飘带（星图长帛）
    ribbon(torso, mat(0x5a4db0, { r: 0.55, ds: true }), 0.95, 0.085, 1.5, 0.3, -0.05, 0.12, -0.125, 0.26, 0, -0.10);
    ribbon(torso, mat(0x8f7fdc, { r: 0.55, ds: true }), 0.72, 0.060, 1.8, 1.4, 0.06, 0.12, -0.126, 0.22, 0, 0.14);

    // 发型：黑发高髻 + 金冠 + 顶簪 + 长马尾
    hairCap(head, mHair, 0.99, -0.17);
    bangsDefault(head, mHair, mHairHi);
    hairSide(head, mHair, mHairHi, 0.27, 0.118, 0.025);
    var tail = G(head, 0, 0.150, -0.092); tail.rotation.x = -0.34;
    lathe(tail, mHairBack, [[0.014, -0.58], [0.062, -0.50], [0.085, -0.36], [0.080, -0.22], [0.056, -0.09], [0.032, 0.0]], 18);
    lock(tail, mHairHi, 0.50, 0.040, 0.024, 0.03, -0.06, -0.055, 0.02, 0, 0.06);
    lock(tail, mHairHi, 0.44, 0.034, 0.020, -0.03, -0.08, -0.058, 0.02, 0, -0.06);
    var crown = G(head, 0, 0.135, -0.035);
    lathe(crown, mTrim, [[0.040, 0.0], [0.047, 0.018], [0.044, 0.050], [0.052, 0.062]], 16);
    M(crown, oct(0.026), mat(0xb9a4ff, { r: 0.2, e: 0x9f8cff, ei: 1.1 }), 0, 0.048, 0.040, 1, 1.3, 0.6);
    var pin = M(head, cyl(0.007, 0.007, 0.30, 8), mTrim, 0, 0.185, -0.035); rot(pin, 0.0, 0, Math.PI / 2);
    M(head, oct(0.022), mTrim, -0.15, 0.185, -0.035); M(head, oct(0.018), mat(0x9fe0ff, { r: 0.2, e: 0x8fd0ff, ei: 0.8 }), 0.15, 0.185, -0.035);
    ribbon(head, mat(0x6a5ac0, { r: 0.5, ds: true }), 0.52, 0.036, 1.5, 0.4, -0.045, 0.14, -0.075, 0.40, 0, 0.30);

    // 法杖：挂在右手（armR.h），杖顶金月托宝珠（orb 供 Life 驱动 emissiveIntensity）
    var staff = G(B.armR.h, -0.012, -0.03, 0.040); rot(staff, 0, 0, -0.34);
    M(staff, cyl(0.017, 0.022, 1.47, 12), mWood, 0, -0.035, 0);
    M(staff, cyl(0.026, 0.030, 0.05, 12), mTrim, 0, -0.765, 0);
    [0.18, 0.36, 0.56].forEach(function (yy) { M(staff, tor(0.023, 0.007, 16, 6), mTrim, 0, yy, 0).rotation.x = Math.PI / 2; });
    [-0.07, -0.01, 0.05].forEach(function (yy) { M(staff, tor(0.024, 0.010, 16, 6), mat(0x7a2f4a, { r: 0.6 }), 0, yy, 0).rotation.x = Math.PI / 2; });
    M(staff, cyl(0.030, 0.020, 0.06, 12), mTrim, 0, 0.655, 0);
    var cres = M(staff, new T.TorusGeometry(0.078, 0.012, 8, 28, Math.PI * 1.46), mTrim, 0, 0.715, 0);
    cres.rotation.z = -Math.PI * 0.77;
    var orb = M(staff, sph(0.062, 22, 16), mOrb, 0, 0.735, 0.0);
    lock(staff, mat(0xb03040, { r: 0.6 }), 0.14, 0.026, 0.016, 0.070, 0.655, 0.030, 0.12, 0, 0.30);
    // 手册（左腰挂书卷）
    var book = G(torso, -0.145, 0.10, 0.03); rot(book, 0.1, 0.2, 0.18);
    M(book, box(0.050, 0.20, 0.12), mat(0x2a2450, { r: 0.6 }), 0, -0.09, 0);
    M(book, box(0.054, 0.03, 0.124), mTrim, 0, -0.005, 0);

    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    return { kind: 'mage', root: root, armL: B.armL.a, armR: B.armR.a, head: head, staff: staff, orb: orb, mats: collectMats(root) };
  }

  /* ============================ 3. 行尸（清代官尸） ============================ */
  function makeZombie() {
    var SK = 0xc2cfc0, sk = skinMats(SK);
    var mHair = mat(0x161a20, { r: 0.42 }), mLash = mat(0x0e1214, { r: 0.5 });
    var mRobe = mat(0x1e3142, { r: 0.68, ds: true }), mCape = mat(0x182838, { r: 0.66, ds: true }), mHat = mat(0x1b2130, { r: 0.5 });
    var mGold = mat(0xc9a24a, { r: 0.35, m: 0.5 }), mRed = mat(0xa02a2e, { r: 0.55, ds: true }), mBoot = mat(0x14161c, { r: 0.5 });
    var C = Object.assign({}, sk, {
      mHair: mHair, mHairHi: mHair, mLash: mLash, mLip: mat(0x565a60, { r: 0.6 }),
      mSclera: mat(0xd8dcc8, { r: 0.4 }), browC: 0x161a20,
      eye: { iris: 0x16201a, iris2: 0x9be07a, brow: 0x161a20, w: 0.060, h: 0.060, lower: false },
      face: { lipW: 0.050, cheek: false, mouthLine: true }
    });
    var B = bodyBase({ male: true, skin: SK, mSkin: sk.mSkin, mCloth: mRobe, mSleeve: mRobe, mFore: sk.mSkin, mLeg: mRobe, mLegLow: mRobe, mShoe: mBoot, tw: 1.06, torsoZ: 0.72, armOut: 0.12 });
    var root = B.root, torso = B.torso, head = B.head;
    buildHumanHead(head, C);
    // 深眼窝 + 眉骨 + 颊窝（行尸的枯槁感，不靠腮红/泪滴）
    [-1, 1].forEach(function (sx) {
      M(head, sph(0.5, 14, 10), mat(0x8f9a8b, { r: 0.75 }), sx * 0.055, 0.048, 0.110, 0.092, 0.024, 0.028);
    });
    var eyes = [];
    [-1, 1].forEach(function (sx) {
      eyes.push(beastEye(head, sx * 0.052, 0.004, 0.133, 0, 0, 0, 0.020, 0.024, 0x9be07a, 1.0));
    });
    // 清代官帽：圆顶 + 上翻帽檐 + 顶珠红缨
    var hat = G(head, 0, 0.072, -0.008); hat.rotation.x = -0.05;
    lathe(hat, mHat, [[0.142, 0.0], [0.148, 0.022], [0.134, 0.062], [0.098, 0.098], [0.044, 0.116], [0.016, 0.122]], 28);
    var brim = M(hat, tor(0.146, 0.020, 30, 10), mat(0x28374c, { r: 0.5 }), 0, 0.010, 0, 1, 1, 1); brim.rotation.x = Math.PI / 2; brim.scale.set(1, 1, 0.9);
    M(hat, tor(0.042, 0.008, 18, 6), mGold, 0, 0.124, 0).rotation.x = Math.PI / 2;
    M(hat, sph(0.022, 12, 10), mat(0xd8484a, { r: 0.25, e: 0xaa2020, ei: 0.35 }), 0, 0.142, 0);
    M(hat, sph(0.048, 14, 10), mat(0xd8484a, { r: 0.5 }), 0, 0.148, 0, 1, 0.85, 1);
    for (var tr = 0; tr < 8; tr++) { var ta = tr / 8 * Math.PI * 2; lock(hat, mRed, 0.12, 0.034, 0.018, Math.sin(ta) * 0.040, 0.162, Math.cos(ta) * 0.040, 0.40 * Math.cos(ta), 0, -0.40 * Math.sin(ta)); }
    // 辫子：自帽后垂到腰
    var braid = G(head, 0, 0.03, -0.145); braid.rotation.x = 0.14;
    for (var i = 0; i < 7; i++) {
      var yy = -0.02 - i * 0.115;
      M(braid, sph(0.046 - i * 0.003, 12, 10), mHair, 0, yy, 0, 1.0, 1.15, 0.85);
      if (i < 6) M(braid, tor(0.040 - i * 0.003, 0.006, 14, 6), mRed, 0, yy - 0.058, 0).rotation.x = Math.PI / 2;
    }
    lock(braid, mHair, 0.14, 0.06, 0.03, 0, -0.80, 0, 0, 0, 0);
    M(braid, sph(0.026, 10, 8), mRed, 0, -0.865, 0, 1, 1.3, 0.9);
    // 额前符纸
    var talisTex = tex(128, 340, function (g, w, h) {
      g.fillStyle = '#f2d46b'; g.fillRect(0, 0, w, h);
      g.strokeStyle = '#b8261f'; g.lineWidth = 8; g.strokeRect(8, 8, w - 16, h - 16);
      g.fillStyle = '#b8261f'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.font = 'bold 74px KaiTi, serif'; g.fillText('敕', w / 2, 84); g.fillText('令', w / 2, 172);
      g.lineWidth = 7; g.beginPath(); g.moveTo(26, 232); g.quadraticCurveTo(w / 2, 212, w - 26, 232); g.quadraticCurveTo(w / 2, 262, 26, 250); g.stroke();
      g.beginPath(); g.moveTo(34, 286); g.quadraticCurveTo(w / 2, 308, w - 30, 280); g.stroke();
      g.beginPath(); g.arc(w / 2, 292, 12, 0, Math.PI * 2); g.stroke();
    });
    var talis = M(head, new T.PlaneGeometry(0.078, 0.205), mat(0xffffff, { r: 0.7, map: talisTex, ds: true }), 0, 0.090, 0.134);
    rot(talis, -0.10, 0, 0.02);
    // 官袍 + 补子 + 披领 + 红腰带 + 金边
    lathe(torso, mRobe, [[0.268, -0.86], [0.258, -0.82], [0.236, -0.52], [0.202, -0.22], [0.166, 0.0], [0.144, 0.14], [0.152, 0.26], [0.162, 0.36], [0.162, 0.43], [0.132, 0.462]], 36, 12, 0.022);
    lathe(torso, mGold, [[0.270, -0.845], [0.276, -0.822], [0.268, -0.79]], 36, 12, 0.022);
    crossedCollar(torso, mat(0x2a4258, { r: 0.55 }), 0.160);
    lathe(torso, mCape, [[0.208, 0.352], [0.199, 0.370], [0.160, 0.425], [0.107, 0.462], [0.086, 0.480]], 36, 10, 0.024, 1, 1, 0.72);
    lathe(torso, mGold, [[0.210, 0.350], [0.218, 0.364], [0.210, 0.378]], 36, 10, 0.024, 1, 1, 0.72);
    // 补子（仙鹤纹，程序绘制）
    var badgeTex = tex(256, 256, function (g, w, h) {
      g.fillStyle = '#16283c'; g.fillRect(0, 0, w, h);
      g.strokeStyle = '#d9b45c'; g.lineWidth = 10; g.strokeRect(12, 12, w - 24, h - 24);
      g.lineWidth = 3; g.strokeRect(26, 26, w - 52, h - 52);
      // 仙鹤剪影
      g.fillStyle = '#f3efe2'; g.beginPath();
      g.ellipse(128, 150, 46, 30, -0.2, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.moveTo(150, 130); g.quadraticCurveTo(176, 78, 196, 62); g.quadraticCurveTo(184, 96, 170, 138); g.closePath(); g.fill();
      g.beginPath(); g.arc(200, 58, 11, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#c9302a'; g.beginPath(); g.arc(203, 52, 6, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#f3efe2'; g.beginPath(); g.moveTo(100, 140); g.quadraticCurveTo(56, 150, 40, 196); g.quadraticCurveTo(84, 176, 112, 166); g.closePath(); g.fill();
      g.strokeStyle = '#d9b45c'; g.lineWidth = 4;
      for (var k = 0; k < 3; k++) { g.beginPath(); g.moveTo(70, 200 + k * 8); g.quadraticCurveTo(128, 188 + k * 8, 190, 204 + k * 8); g.stroke(); }
      g.fillStyle = 'rgba(217,180,92,0.85)';
      [[46, 46], [210, 46], [46, 210], [210, 210]].forEach(function (p) { g.beginPath(); g.arc(p[0], p[1], 7, 0, Math.PI * 2); g.fill(); });
    });
    var badge = M(torso, new T.PlaneGeometry(0.175, 0.175), mat(0xffffff, { r: 0.6, map: badgeTex, ds: true }), 0, 0.285, 0.166);
    rot(badge, -0.05, 0, 0);
    // 红腰带 + 金扣 + 腰牌
    lathe(torso, mRed, [[0.150, 0.085], [0.165, 0.102], [0.167, 0.172], [0.152, 0.190]], 28);
    M(torso, oct(0.046), mGold, 0, 0.138, 0.170, 1.0, 1.1, 0.45);
    var waistTag = G(torso, -0.105, 0.13, 0.168); waistTag.rotation.z = 0.06;
    M(waistTag, box(0.085, 0.12, 0.016), mat(0xe6edf2, { r: 0.35 }), 0, -0.075, 0);
    M(waistTag, box(0.094, 0.03, 0.02), mGold, 0, -0.008, 0);
    lock(waistTag, mRed, 0.18, 0.04, 0.02, 0, -0.13, 0, 0, 0, 0.05);
    // 大袖 + 金袖口 + 爪甲
    bellSleeve(B.armL.a, mRobe, mGold, 0.37, 0.112);
    bellSleeve(B.armR.a, mRobe, mGold, 0.37, 0.112);
    [B.armL.h, B.armR.h].forEach(function (h) {
      for (var k = 0; k < 4; k++) {
        var nail = M(h, cone(0.008, 0.042, 6), mat(0x3d4038, { r: 0.4 }), -0.0255 + k * 0.017, -0.162 + Math.abs(k - 1.5) * 0.004, 0.010);
        rot(nail, Math.PI - 0.25, 0, 0);
      }
    });

    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    return { kind: 'zombie', root: root, body: torso, torso: torso, armL: B.armL.a, armR: B.armR.a, legL: B.legL.l, legR: B.legR.l, shinL: B.legL.k, shinR: B.legR.k, head: head, eyes: eyes, mats: collectMats(root) };
  }

  /* ============================ 4. 白衣剑仙 ============================ */
  function makeImmortal() {
    var SK = 0xf2d8c6, sk = skinMats(SK);
    var mHair = mat(0xdfe7f1, { r: 0.34 }), mHairHi = mat(0xffffff, { r: 0.30 }), mHairBack = mat(0xe9eef5, { r: 0.40, ds: true });
    var mCloth = mat(0xf7f8fa, { r: 0.72 }), mRobe = mat(0xffffff, { r: 0.62, ds: true }), mSilk = mat(0xffffff, { r: 0.5, ds: true });
    var mTrim = mat(0x7fb7cf, { r: 0.42 }), mSash = mat(0x4f8fb0, { r: 0.5 }), mGold = mat(0xdcc27a, { r: 0.3, m: 0.55 }), mBoot = mat(0x2a3d52, { r: 0.5 });
    var mHalo = mat(0xf6ecc4, { r: 0.25, m: 0.55, e: 0x9fdcff, ei: 0.85 });
    var mHalo2 = mat(0xfff6d8, { r: 0.2, m: 0.3, e: 0xbfe8ff, ei: 1.2 });
    var mBlade = mat(0xf2f8ff, { r: 0.15, m: 0.75, e: 0x9fd8ff, ei: 0.30 });
    var C = Object.assign({}, sk, {
      mHair: mHair, mHairHi: mHairHi, mLash: mat(0x2a3340, { r: 0.5 }), mLip: mat(0xcf8f8a, { r: 0.45 }),
      mSclera: mat(0xfcfaf7, { r: 0.25 }), browC: 0x6f8298,
      eye: { iris: 0x4a86b8, iris2: 0xcfeaff, brow: 0x6f8298, w: 0.064, h: 0.066 },
      face: { lipW: 0.046, cheek: false }
    });
    var B = bodyBase({ male: true, skin: SK, mSkin: sk.mSkin, mCloth: mCloth, mSleeve: mCloth, mFore: sk.mSkin, mLeg: mCloth, mLegLow: mCloth, mShoe: mBoot, tw: 1.03, torsoZ: 0.70, armOut: 0.17 });
    var root = B.root, torso = B.torso, head = B.head;
    buildHumanHead(head, C);

    // 长衫：内层白裙 + 外层开襟白袍（青蓝缘边）+ 银青腰封
    lathe(torso, mCloth, [[0.232, -0.84], [0.222, -0.82], [0.196, -0.52], [0.166, -0.24], [0.146, -0.02], [0.130, 0.10], [0.128, 0.15]], 34, 12, 0.022);
    lathe(torso, mat(0xdfeaf3, { r: 0.7 }), [[0.238, -0.875], [0.226, -0.855], [0.20, -0.78]], 34, 12, 0.03);
    lathe(torso, mRobe, [[0.262, -0.72], [0.250, -0.68], [0.222, -0.46], [0.194, -0.22], [0.172, 0.0], [0.158, 0.12], [0.164, 0.25], [0.174, 0.35], [0.176, 0.41], [0.150, 0.452]], 40, 0, 0, 1, 1, 0.97, Math.PI * 0.17, Math.PI * 1.66);
    lathe(torso, mTrim, [[0.264, -0.722], [0.270, -0.700], [0.260, -0.66]], 40, 0, 0, 1, 1, 0.97, Math.PI * 0.17, Math.PI * 1.66);
    [-1, 1].forEach(function (sx) {
      var ph = 0.17 * Math.PI, sn = Math.sin(ph), cs = Math.cos(ph);
      var pts = [[0.150, 0.452], [0.176, 0.41], [0.174, 0.35], [0.164, 0.25], [0.158, 0.12], [0.172, 0.0], [0.194, -0.22], [0.222, -0.46], [0.250, -0.68], [0.262, -0.72]];
      curve(torso, pts.map(function (p) { return [sx * p[0] * sn, p[1], p[0] * cs * 0.97]; }), 0.008, mTrim, 26, 6);
    });
    crossedCollar(torso, mat(0xd7ebf5, { r: 0.5 }), 0.160);
    // 肩披薄纱（双层）
    lathe(torso, mat(0xf4f9fd, { r: 0.5, ds: true, t: true, o: 0.82 }), [[0.202, 0.355], [0.194, 0.372], [0.158, 0.425], [0.107, 0.462], [0.086, 0.480]], 36, 12, 0.03, 1, 1, 0.70);
    lathe(torso, mTrim, [[0.204, 0.353], [0.212, 0.366], [0.204, 0.380]], 36, 12, 0.03, 1, 1, 0.70);
    // 腰封 + 金扣 + 玉佩
    lathe(torso, mSash, [[0.152, 0.095], [0.168, 0.112], [0.170, 0.170], [0.154, 0.186]], 28);
    M(torso, oct(0.048), mGold, 0, 0.140, 0.168, 1.0, 1.15, 0.42);
    M(torso, oct(0.020), mat(0xbfe8ff, { r: 0.2, e: 0x8fd0ff, ei: 1.0 }), 0, 0.140, 0.186, 1, 1.2, 0.5);
    curve(torso, [[-0.085, 0.110, 0.160], [-0.095, 0.06, 0.176], [-0.092, 0.01, 0.182]], 0.006, mGold, 10, 5);
    var jade = M(torso, tor(0.026, 0.009, 16, 8), mat(0xbfe8e0, { r: 0.22, e: 0x8fe0d0, ei: 0.3 }), -0.092, -0.005, 0.186);
    lock(torso, mat(0xe8eef5, { r: 0.6 }), 0.22, 0.032, 0.02, -0.092, -0.035, 0.184, 0, 0, 0.05);
    // 大袖 + 青袖口 + 袖口长飘带
    bellSleeve(B.armL.a, mRobe, mTrim, 0.36, 0.102);
    bellSleeve(B.armR.a, mRobe, mTrim, 0.36, 0.102);
    ribbon(B.armL.e, mSilk, 0.62, 0.060, 1.5, 0.3, -0.030, -0.19, 0.005, 0.08, 0, 0.16);
    ribbon(B.armR.e, mSilk, 0.56, 0.056, 1.7, 1.5, 0.030, -0.19, 0.005, 0.08, 0, -0.14);
    // 背后长帛（三条）
    ribbon(torso, mSilk, 1.00, 0.075, 1.6, 0.2, -0.06, 0.12, -0.125, 0.28, 0, -0.12);
    ribbon(torso, mat(0xbfe0ef, { r: 0.5, ds: true }), 0.86, 0.052, 1.9, 1.3, 0.02, 0.12, -0.128, 0.30, 0, 0.04);
    ribbon(torso, mSilk, 0.74, 0.048, 1.4, 2.2, 0.075, 0.12, -0.126, 0.26, 0, 0.18);

    // 发型：银白长发 + 玉冠 + 发簪 + 后披发 + 冠带
    hairCap(head, mHair, 0.99, -0.17);
    bangsDefault(head, mHair, mHairHi);
    hairSide(head, mHair, mHairHi, 0.46, 0.118, 0.026);
    hairBackShell(head, mHairBack, 0.68, 0.160, 0.075);
    lock(head, mHairHi, 0.60, 0.066, 0.03, -0.075, -0.02, -0.140, 0.12, 0.18, 0.05);
    lock(head, mHairHi, 0.58, 0.060, 0.028, 0.072, -0.02, -0.142, 0.12, -0.18, -0.05);
    var bun2 = M(head, sph(0.062, 18, 14), mHair, 0, 0.136, -0.055, 1.2, 0.82, 1.0);
    var crownG = G(head, 0, 0.148, -0.035);
    lathe(crownG, mat(0x9fd8d0, { r: 0.25, e: 0x6fc8c0, ei: 0.35 }), [[0.034, 0.0], [0.040, 0.016], [0.038, 0.042], [0.046, 0.052]], 16);
    lathe(crownG, mGold, [[0.043, 0.050], [0.048, 0.060], [0.040, 0.070]], 16);
    var pin2 = M(head, cyl(0.006, 0.006, 0.28, 8), mGold, 0, 0.192, -0.035); rot(pin2, 0, 0, Math.PI / 2);
    M(head, oct(0.020), mat(0xbfe8ff, { r: 0.2, e: 0x8fd0ff, ei: 0.8 }), 0.145, 0.192, -0.035);
    M(head, oct(0.016), mGold, -0.140, 0.192, -0.035);
    ribbon(head, mat(0xf4f9fd, { r: 0.5, ds: true }), 0.60, 0.038, 1.6, 0.3, -0.040, 0.140, -0.080, 0.44, 0, 0.34);
    ribbon(head, mat(0xd7ebf5, { r: 0.5, ds: true }), 0.52, 0.032, 1.4, 1.9, 0.040, 0.140, -0.080, 0.42, 0, -0.30);

    // 仙环（halo 组，Life 驱动 rotation.z）：双环 + 8 枚芒星
    var halo = G(root, 0, 1.46, -0.185); halo.rotation.x = -0.06;
    M(halo, new T.CircleGeometry(0.315, 44), mat(0x0c1626, { r: 0.6, t: true, o: 0.58, ds: true, dw: false }), 0, 0, -0.008);
    M(halo, new T.CircleGeometry(0.26, 36), mat(0x16283e, { r: 0.5, t: true, o: 0.5, ds: true, dw: false }), 0, 0, -0.004);
    var hr1 = M(halo, tor(0.335, 0.012, 52, 8), mHalo, 0, 0, 0);
    var hr2 = M(halo, tor(0.272, 0.005, 40, 6), mHalo2, 0, 0, 0);
    for (var h_i = 0; h_i < 8; h_i++) {
      var ha = h_i / 8 * Math.PI * 2;
      var hd = M(halo, oct(h_i % 2 ? 0.016 : 0.024), mHalo2, Math.cos(ha) * 0.335, Math.sin(ha) * 0.335, 0, 1, 1.5, 0.5);
      hd.rotation.z = ha + Math.PI / 2;
    }
    for (h_i = 0; h_i < 4; h_i++) {
      var hb = (h_i + 0.5) / 4 * Math.PI * 2;
      var hq = M(halo, oct(0.026), mHalo, Math.cos(hb) * 0.375, Math.sin(hb) * 0.375, 0, 1, 1.0, 0.5);
      hq.rotation.z = hb;
    }
    // 佩剑（背后斜挂）
    var sword = G(root, 0.0, 1.02, -0.175); rot(sword, 0.10, 0, -0.58);
    M(sword, box(0.034, 0.92, 0.012), mBlade, 0, -0.10, 0);
    M(sword, cone(0.017, 0.09, 4), mBlade, 0, -0.60, 0).rotation.x = Math.PI; 
    M(sword, box(0.115, 0.026, 0.032), mGold, 0, 0.365, 0);
    M(sword, oct(0.024), mat(0xbfe8ff, { r: 0.2, e: 0x8fd0ff, ei: 0.9 }), 0, 0.345, 0.02);
    M(sword, cyl(0.016, 0.018, 0.23, 10), mat(0x2c4f6e, { r: 0.55 }), 0, 0.49, 0);
    M(sword, oct(0.028), mGold, 0, 0.615, 0);
    lock(sword, mat(0xe8eef5, { r: 0.6 }), 0.30, 0.040, 0.022, 0, 0.62, 0.012, 0.25, 0, 0.1);
    // 漂浮光点
    for (var m_i = 0; m_i < 6; m_i++) {
      var ma = m_i * 1.9 + 0.5, mr = 0.38 + (m_i % 3) * 0.10;
      M(root, sph(0.015, 8, 6), mat(0xf2fbff, { r: 0.2, e: 0xbfe8ff, ei: 1.6 }), Math.cos(ma) * mr, 0.45 + m_i * 0.20, Math.sin(ma) * mr * 0.7);
    }
    root.traverse(function (o2) { if (o2.isMesh) o2.frustumCulled = false; });
    return { kind: 'immortal', root: root, head: head, halo: halo, armL: B.armL.a, armR: B.armR.a, sword: sword, mats: collectMats(root) };
  }