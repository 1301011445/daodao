/* ============================================================================
   道 · 万象世界 角色重构 v3.9 —— DaoFig 统一手办质感角色套件（1 / 2：人形四角）
   仅依赖全局 THREE（r152）。出口：window.DaoFig.make(kind) → rig
   人形：elf（山精灵女）· mage（星官术士）· zombie（行尸）· immortal（白衣剑仙）
   接口与 v3.8 Life 完全一致：root / head / armL / armR / legL / legR / wL / wR / staff / orb / halo
   ========================================================================== */
(function (global) {
  var T = global.THREE;
  if (!T) return;

  // ---------------- 基础工具 ----------------
  function mat(c, o) {
    o = o || {};
    return new T.MeshStandardMaterial({
      color: c,
      roughness: o.r == null ? 0.72 : o.r,
      metalness: o.m == null ? 0.05 : o.m,
      emissive: o.e == null ? 0x000000 : o.e,
      emissiveIntensity: o.ei == null ? 1 : o.ei,
      transparent: !!o.t,
      opacity: o.o == null ? 1 : o.o,
      side: o.ds ? T.DoubleSide : T.FrontSide,
      map: o.map || null,
      alphaTest: o.at || 0,
      depthWrite: o.dw == null ? true : o.dw,
      flatShading: !!o.fs
    });
  }
  function G(parent, x, y, z) { var g = new T.Group(); g.position.set(x || 0, y || 0, z || 0); if (parent) parent.add(g); return g; }
  function M(parent, geo, m, x, y, z, sx, sy, sz) {
    var mesh = new T.Mesh(geo, m); mesh.position.set(x || 0, y || 0, z || 0);
    if (sx != null) mesh.scale.set(sx, sy == null ? sx : sy, sz == null ? sx : sz);
    parent.add(mesh); return mesh;
  }
  function rot(m, rx, ry, rz) { m.rotation.set(rx || 0, ry || 0, rz || 0); return m; }
  function sph(r, w, h) { return new T.SphereGeometry(r, w || 14, h || 10); }
  function cyl(rt, rb, h, seg, open) { return new T.CylinderGeometry(rt, rb, h, seg || 14, 1, !!open); }
  function cone(r, h, seg) { return new T.ConeGeometry(r, h, seg || 12); }
  function box(w, h, d) { return new T.BoxGeometry(w, h, d); }
  function cap(r, len, seg) { return new T.CapsuleGeometry(r, len, 4, seg || 10); }
  function tor(r, tube, seg, tubeSeg) { return new T.TorusGeometry(r, tube, tubeSeg || 8, seg || 24); }
  function dode(r, det) { return new T.DodecahedronGeometry(r, det == null ? 0 : det); }
  function ico(r, det) { return new T.IcosahedronGeometry(r, det == null ? 0 : det); }
  function octa(r) { return new T.OctahedronGeometry(r, 0); }

  function latheGeo(prof, seg, pleats, amp, phiStart, phiLen) {
    var pts = [];
    for (var i = 0; i < prof.length; i++) pts.push(new T.Vector2(Math.max(0.0001, prof[i][0]), prof[i][1]));
    var g = new T.LatheGeometry(pts, seg || 20, phiStart || 0, phiLen == null ? Math.PI * 2 : phiLen);
    if (pleats) {
      var pa = g.attributes.position, n = pleats, a = amp || 0.04;
      for (var k = 0; k < pa.count; k++) {
        var x = pa.getX(k), z = pa.getZ(k), r = Math.sqrt(x * x + z * z);
        if (r > 0.025) { var ang = Math.atan2(x, z), s = 1 + a * Math.sin(n * ang); pa.setX(k, x * s); pa.setZ(k, z * s); }
      }
      g.computeVertexNormals();
    }
    return g;
  }
  function lathe(parent, m, prof, seg, pleats, amp, sx, sy, sz, phiStart, phiLen) {
    return M(parent, latheGeo(prof, seg, pleats, amp, phiStart, phiLen), m, 0, 0, 0, sx, sy, sz);
  }

  // 发片 / 布片：自挂点沿 -Y 垂下，形如柳叶（上窄下尖）
  function lockGeo(L, W, D) {
    var s = new T.Shape();
    s.moveTo(-W * 0.26, 0);
    s.bezierCurveTo(-W * 0.62, -L * 0.16, -W * 0.56, -L * 0.58, 0, -L);
    s.bezierCurveTo(W * 0.56, -L * 0.58, W * 0.62, -L * 0.16, W * 0.26, 0);
    s.lineTo(-W * 0.26, 0);
    var g = new T.ExtrudeGeometry(s, { depth: D, bevelEnabled: true, bevelThickness: D * 0.28, bevelSize: W * 0.06, bevelSegments: 1, curveSegments: 4 });
    g.translate(0, 0, -D / 2);
    return g;
  }
  function lock(parent, m, L, W, D, x, y, z, rx, ry, rz) {
    return rot(M(parent, lockGeo(L, W, D), m, x || 0, y || 0, z || 0), rx, ry, rz);
  }
  // 飘带 / 衣带：上端为挂点，向下垂并带自然波折
  function ribbonGeo(L, W, wave, phase) {
    var g = new T.PlaneGeometry(W, L, 1, 10); g.translate(0, -L / 2, 0);
    var p = g.attributes.position;
    for (var i = 0; i < p.count; i++) {
      var yy = p.getY(i), t = -yy / L;
      p.setZ(i, Math.sin(t * Math.PI * 2.2 + (phase || 0)) * (wave || 0.03) * t + t * t * 0.10);
      p.setX(i, p.getX(i) * (1 - 0.18 * t));
    }
    g.computeVertexNormals(); return g;
  }
  function ribbon(parent, m, L, W, wave, x, y, z, rx, ry, rz, phase) {
    return rot(M(parent, ribbonGeo(L, W, wave, phase), m, x || 0, y || 0, z || 0), rx, ry, rz);
  }
  function tex(w, h, fn) {
    var c = document.createElement('canvas'); c.width = w; c.height = h;
    var x = c.getContext('2d'); fn(x, w, h);
    var t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; t.needsUpdate = true; return t;
  }
  function collectMats(root) {
    var set = [], seen = [];
    root.traverse(function (o) { if (o.isMesh && o.material && seen.indexOf(o.material) < 0) { seen.push(o.material); set.push(o.material); } });
    return set;
  }

  // ---------------- 五官（只靠五官与动作传情：不用腮红 / 怒纹 / 泪滴） ----------------
  // 返回 { eyeL, eyeR }（发光瞳孔网格，供材质动画）
  function face(head, skinM, o) {
    o = o || {};
    var fem = !!o.fem;
    var white = mat(o.white || 0xfbf8f2, { r: 0.35 });
    var irisCol = o.iris == null ? 0x2b5f6a : o.iris;
    var iris = o.glow ? mat(irisCol, { r: 0.3, e: irisCol, ei: o.glowEI == null ? 1.5 : o.glowEI }) : mat(irisCol, { r: 0.28, e: irisCol, ei: 0.18 });
    var black = mat(0x08090b, { r: 0.4 });
    var hi = mat(0xffffff, { r: 0.2, e: 0xffffff, ei: 0.5 });
    var lash = mat(o.lashCol == null ? 0x14161a : o.lashCol, { r: 0.5 });
    var mouthM = mat(o.mouth == null ? 0xb46a63 : o.mouth, { r: 0.5 });
    var eyeL = null, eyeR = null;
    [-1, 1].forEach(function (sx) {
      var ex = sx * (o.eyeGap || 0.0435), ey = o.eyeY == null ? 0.004 : o.eyeY, ez = o.eyeZ || 0.100;
      var ew = o.ew || (fem ? 0.060 : 0.050), eh = o.eh || (fem ? 0.062 : 0.036);
      if (o.socket) {
        // 深陷眼窝：暗底 + 发光瞳孔
        M(head, sph(0.5, 12, 10), mat(0x15181a, { r: 0.9 }), ex, ey, ez - 0.004, ew * 1.12, eh * 1.25, 0.03);
        var pu = M(head, sph(0.5, 12, 10), iris, ex, ey, ez + 0.012, ew * 0.42, eh * 0.42, 0.018);
        if (sx < 0) eyeL = pu; else eyeR = pu;
      } else if (o.hollow) {
        // 幽魅：无眼白，深色眼眶 + 红/金瞳
        M(head, sph(0.5, 12, 10), mat(0xe8e2dc, { r: 0.5 }), ex, ey, ez, ew, eh, 0.024);
        var p2 = M(head, sph(0.5, 12, 10), iris, ex, ey, ez + 0.009, ew * 0.62, eh * 0.78, 0.018);
        M(head, sph(0.5, 8, 8), black, ex, ey, ez + 0.016, ew * 0.26, eh * 0.36, 0.010);
        if (sx < 0) eyeL = p2; else eyeR = p2;
      } else {
        M(head, sph(0.5, 14, 10), white, ex, ey, ez, ew, eh, 0.026);
        var ir = M(head, sph(0.5, 12, 10), iris, ex, ey, ez + 0.010, ew * 0.68, eh * 0.82, 0.018);
        M(head, sph(0.5, 10, 8), black, ex, ey, ez + 0.016, ew * 0.34, eh * 0.44, 0.012);
        M(head, sph(0.5, 8, 6), hi, ex - sx * ew * 0.20, ey + eh * 0.22, ez + 0.024, Math.max(0.008, ew * 0.20), Math.max(0.008, eh * 0.20), 0.006);
        if (sx < 0) eyeL = ir; else eyeR = ir;
      }
      // 上眼线 / 睑线
      var lm = M(head, box(ew * (o.socket ? 0.95 : 1.16), o.socket ? 0.007 : 0.0075, 0.014), lash, ex, ey + eh * (o.socket ? 0.44 : 0.52), ez + 0.010);
      lm.rotation.z = -sx * (fem ? 0.10 : 0.15);
      if (fem && !o.socket) {
        var fl = M(head, cone(0.006, 0.026, 5), lash, ex + sx * ew * 0.64, ey + eh * 0.50, ez + 0.008);
        fl.rotation.z = -sx * 1.15;
      }
      // 眉
      var bt = o.browTilt == null ? (fem ? 0.09 : 0.15) : o.browTilt;
      var bm = M(head, box(o.browW || (fem ? 0.048 : 0.058), o.browH || 0.007, 0.010), mat(o.browCol == null ? 0x171a1e : o.browCol, { r: 0.55 }), ex + sx * 0.003, ey + (o.browY == null ? (fem ? 0.052 : 0.046) : o.browY), ez + 0.004);
      bm.rotation.z = sx * bt;
    });
    // 鼻
    M(head, sph(0.5, 8, 6), skinM, 0, o.noseY == null ? -0.020 : o.noseY, o.noseZ || 0.112, 0.017, 0.024, 0.024);
    // 嘴
    var my = o.mouthY == null ? -0.050 : o.mouthY;
    if (o.gap) {
      M(head, sph(0.5, 10, 8), mat(0x170d0d, { r: 0.95 }), 0, my, 0.098, 0.062, 0.036, 0.03);
      var teethM = mat(0xd9d0ae, { r: 0.6 });
      M(head, box(0.046, 0.010, 0.012), teethM, 0.0, my + 0.014, 0.112);
      M(head, box(0.034, 0.008, 0.010), teethM, 0.006, my - 0.016, 0.110);
    } else {
      var mm = M(head, box(o.mouthW || (fem ? 0.028 : 0.034), 0.008, 0.010), mouthM, 0, my, 0.104);
      if (fem) mm.scale.y = 0.9;
      M(head, sph(0.5, 8, 6), mouthM, 0, my - 0.008, 0.100, (o.mouthW || (fem ? 0.028 : 0.034)) * 0.9, 0.009, 0.012);
    }
    // 耳
    if (!o.noEars) {
      [-1, 1].forEach(function (sx) {
        var ear = M(head, sph(0.5, 8, 8), skinM, sx * 0.108, 0.0, -0.004, 0.034, 0.050, 0.036);
      });
    }
    return { eyeL: eyeL, eyeR: eyeR };
  }

  // 基础头：颅骨 + 五官；返回 group（原点=头部中心）
  function baseHead(skinM, o) {
    var h = G(null);
    M(h, sph(0.115, 20, 16), skinM, 0, 0, 0, 0.94, 1.04, 0.96);
    var f = face(h, skinM, o || {});
    h.userData.eyes = f;
    return h;
  }

  // 通用发帽：顶盖（向后倾）+ 后脑发量
  function hairShell(head, mHair, mHairHi, o) {
    o = o || {};
    var cap = M(head, new T.SphereGeometry(o.r || 0.122, 20, 12, 0, Math.PI * 2, 0, Math.PI * (o.len || 0.60)), mHair, 0, o.y == null ? 0.012 : o.y, o.z == null ? -0.004 : o.z, 1.03, 1.05, 1.05);
    cap.rotation.x = o.tilt == null ? -0.28 : o.tilt;
    M(head, new T.SphereGeometry((o.r || 0.122) * 0.97, 18, 12, 0, Math.PI * 2, Math.PI * 0.30, Math.PI * 0.52), mHair, 0, -0.006, -0.030, 1.0, 1.10, 0.90);
    if (mHairHi) {
      // 两缕高光发丝（贴顶，仅作层次）
      [-1, 1].forEach(function (sx) {
        var hl = lock(head, mHairHi, 0.24, 0.036, 0.016, sx * 0.070, 0.085, 0.070, -0.42, 0, sx * 0.34);
      });
    }
  }

  // ==========================================================================
  // 1. elf · 山精灵女（青篁灵女）—— 1.66m 清瘦少女 / 尖耳 / 蝉翼 / 浅青长裙
  // ==========================================================================
  function makeElf() {
    var root = new T.Group();
    var skin = mat(0xf3d3bf, { r: 0.58 });
    var mHair = mat(0x16393a, { r: 0.42, ds: true }), mHairHi = mat(0x2c6b65, { r: 0.38, ds: true });
    var mTeal = mat(0x7abcb0, { r: 0.72, ds: true }), mTealD = mat(0x3e8a80, { r: 0.7, ds: true, e: 0x123c37, ei: 0.2 });
    var mCream = mat(0xf3f1e4, { r: 0.78, ds: true }), mGold = mat(0xf6dfa8, { r: 0.38, m: 0.45 });
    var mShoe = mat(0xf4f1ea, { r: 0.6 }), mSock = mat(0xfbfaf5, { r: 0.75 });
    var mFlower = mat(0xffffff, { r: 0.5, e: 0xbfeee2, ei: 0.35 }), mHairRib = mat(0xfff4d6, { r: 0.5, ds: true });

    // ---- 腿（裙下露出纤细小腿 + 白短袜 + 白鞋）----
    function leg(sx) {
      var l = G(root, 0.070 * sx, 0.80, 0);
      M(l, cap(0.045, 0.26, 10), skin, 0, -0.17, 0);
      M(l, cap(0.033, 0.30, 10), skin, 0, -0.49, 0);
      M(l, cyl(0.036, 0.042, 0.095, 12), mSock, 0, -0.695, 0);
      M(l, sph(0.5, 12, 10), mShoe, 0, -0.765, 0.030, 0.092, 0.066, 0.20);
      M(l, box(0.088, 0.022, 0.20), mat(0xd9d5cc, { r: 0.8 }), 0, -0.795, 0.030);
      var strap = M(l, tor(0.040, 0.008, 14, 6), mTealD, 0, -0.742, 0.028); strap.rotation.x = 1.1; strap.scale.z = 1.1;
      return l;
    }
    var legL = leg(-1), legR = leg(1);

    // ---- 躯干（腰为轴）----
    var torso = G(root, 0, 0.90, 0);
    // 内衬白裙 + 外青裙（细褶，及小腿中段）
    lathe(torso, mCream, [[0.295, -0.44], [0.285, -0.36], [0.245, -0.21], [0.20, -0.07], [0.155, 0.02]], 22, 16, 0.028);
    lathe(torso, mTeal, [[0.315, -0.42], [0.300, -0.34], [0.255, -0.20], [0.20, -0.05], [0.152, 0.045]], 24, 12, 0.045);
    var hem = M(torso, tor(0.313, 0.012, 44, 8), mTealD, 0, -0.418, 0); hem.rotation.x = Math.PI / 2;
    var hem2 = M(torso, tor(0.305, 0.006, 44, 6), mGold, 0, -0.395, 0); hem2.rotation.x = Math.PI / 2;
    // 前幅蔽膝（深青）+ 金线：打破锥形裙轮廓
    ribbon(torso, mTealD, 0.475, 0.125, 0.010, 0, 0.035, 0.162, -0.335, 0, 0, 0.4);
    ribbon(torso, mGold, 0.46, 0.016, 0.004, 0.050, 0.032, 0.170, -0.335, 0, 0, 0.4);
    ribbon(torso, mGold, 0.46, 0.016, 0.004, -0.050, 0.032, 0.170, -0.335, 0, 0, 0.4);
    // 身后一层淡青薄纱（后摆微拖，增加层次）
    lathe(torso, mat(0x8fd8ca, { r: 0.7, ds: true, t: true, o: 0.28 }), [[0.35, -0.46], [0.325, -0.34], [0.26, -0.18], [0.17, -0.02]], 18, 10, 0.05, 1, 1, 1, Math.PI * 0.60, Math.PI * 0.80);
    // 腰封 + 结 + 飘带
    M(torso, cyl(0.158, 0.164, 0.078, 22, true), mGold, 0, 0.072, 0).scale.z = 0.68;
    M(torso, sph(0.032, 12, 10), mGold, -0.032, 0.066, 0.112, 1.25, 0.9, 0.6);
    ribbon(torso, mHairRib, 0.52, 0.052, 0.04, -0.042, 0.04, 0.140, -0.13, 0.10, 0.06, 0.3);
    ribbon(torso, mCream, 0.42, 0.040, 0.035, 0.010, 0.038, 0.142, -0.12, -0.05, -0.07, 1.2);
    // 上襦
    lathe(torso, mTeal, [[0.150, 0.03], [0.160, 0.12], [0.180, 0.30], [0.176, 0.40], [0.112, 0.458], [0.056, 0.472]], 22, 0, 0, 1, 1, 0.66);
    // 交领：白内领 + 深青领缘
    [-1, 1].forEach(function (sx) {
      rot(M(torso, box(0.028, 0.205, 0.020), mCream, sx * 0.042, 0.372, 0.104), -0.10, 0, -sx * 0.44);
      rot(M(torso, box(0.021, 0.225, 0.016), mTealD, sx * 0.060, 0.368, 0.100), -0.10, 0, -sx * 0.44);
    });
    // 肩
    M(torso, sph(0.052, 12, 10), mTeal, -0.170, 0.398, 0, 1, 0.95, 0.9);
    M(torso, sph(0.052, 12, 10), mTeal, 0.170, 0.398, 0, 1, 0.95, 0.9);

    // ---- 手臂（肩为轴，广袖）----
    function arm(sx) {
      var a = G(torso, 0.190 * sx, 0.386, 0);
      a.rotation.z = 0.09 * sx;
      M(a, sph(0.050, 12, 10), mTeal, 0, 0, 0);
      M(a, cap(0.036, 0.19, 10), skin, 0.004 * sx, -0.15, 0);
      M(a, cyl(0.048, 0.100, 0.40, 16, true), mTeal, 0.003 * sx, -0.250, 0);
      M(a, cyl(0.060, 0.115, 0.26, 16, true), mTealD, 0.003 * sx, -0.32, 0);
      var cuff = M(a, tor(0.111, 0.012, 26, 8), mGold, 0.003 * sx, -0.450, 0); cuff.rotation.x = Math.PI / 2;
      M(a, cyl(0.094, 0.108, 0.05, 16, true), mCream, 0.003 * sx, -0.44, 0);
      M(a, cap(0.028, 0.12, 10), skin, 0.006 * sx, -0.44, 0.005);
      var hand = M(a, sph(0.5, 12, 10), skin, 0.008 * sx, -0.532, 0.010, 0.070, 0.098, 0.052);
      M(a, cap(0.011, 0.033, 8), skin, 0.008 * sx - 0.024 * sx, -0.515, 0.028).rotation.z = 0.7 * sx;
      lock(a, mat(0x9edcd0, { r: 0.7, ds: true, t: true, o: 0.55 }), 0.14, 0.06, 0.010, 0.072 * sx, -0.455, 0.02, 0, 0, 0.25 * sx);
      return a;
    }
    var armL = arm(-1), armR = arm(1);

    // ---- 颈 + 头 ----
    M(torso, cyl(0.036, 0.043, 0.12, 12), skin, 0, 0.505, 0);
    var head = G(torso, 0, 0.590, 0.008);
    head.scale.setScalar(1.10);
    M(head, sph(0.115, 20, 16), skin, 0, 0, 0, 0.94, 1.04, 0.96);
    face(head, skin, { fem: true, iris: 0x1d6f66, ew: 0.055, eh: 0.063, mouth: 0xb9625c, browCol: 0x183b3a, browTilt: 0.05 });
    // 尖耳（叶形）
    [-1, 1].forEach(function (sx) {
      var e = M(head, cone(0.028, 0.110, 6), skin, sx * 0.116, 0.012, -0.006, 1, 1, 0.5);
      e.rotation.z = -sx * 1.02; e.rotation.x = -0.15;
      M(head, sph(0.5, 8, 6), mat(0xe7b6a2, { r: 0.6 }), sx * 0.106, 0.0, 0.004, 0.026, 0.038, 0.012);
    });
    // 发
    hairShell(head, mHair, mHairHi, { len: 0.58, tilt: -0.32 });
    // 刘海：七缕细碎（中分偏向一侧）
    var bangCfg = [[-0.088, 0.068, 0.060, 0.030, 0.34], [-0.062, 0.084, 0.074, 0.034, 0.20], [-0.030, 0.092, 0.080, 0.036, 0.08], [0.004, 0.094, 0.072, 0.032, -0.04], [0.036, 0.090, 0.082, 0.036, -0.14], [0.064, 0.082, 0.070, 0.034, -0.26], [0.090, 0.066, 0.058, 0.030, -0.38]];
    bangCfg.forEach(function (b, i) { lock(head, i % 2 ? mHairHi : mHair, b[2], b[3], 0.015, b[0], b[1], 0.086, -0.36, 0, b[4]); });
    // 鬓发
    [-1, 1].forEach(function (sx) {
      lock(head, mHair, 0.27, 0.034, 0.018, sx * 0.101, 0.018, 0.045, -0.05, 0, sx * 0.10);
      lock(head, mHairHi, 0.17, 0.020, 0.012, sx * 0.108, 0.028, 0.054, -0.04, 0, sx * 0.14);
    });
    // 后发：垂背长发（五片）
    var backCfg = [[-0.070, -0.045, -0.092, 0.46, 0.066, 0.06], [-0.034, -0.055, -0.110, 0.54, 0.072, 0.02], [0.004, -0.058, -0.116, 0.60, 0.076, 0.0], [0.042, -0.055, -0.110, 0.52, 0.072, -0.02], [0.074, -0.045, -0.090, 0.44, 0.062, -0.08]];
    backCfg.forEach(function (b, i) { lock(head, i % 2 ? mHair : mHairHi, b[3], b[4], 0.034, b[0], b[1], b[2], 0.12, 0, b[5]); });
    // 顶后半扎小髻 + 白绸带
    M(head, sph(0.048, 14, 10), mHair, 0, 0.104, -0.060, 1.15, 0.9, 1.0);
    var tie = M(head, tor(0.048, 0.010, 16, 6), mHairRib, 0, 0.086, -0.062); tie.rotation.x = 1.0;
    ribbon(head, mHairRib, 0.24, 0.030, 0.02, -0.034, 0.086, -0.085, 0.55, 0.25, 0.18, 0.2);
    ribbon(head, mHairRib, 0.21, 0.028, 0.02, 0.034, 0.086, -0.085, 0.55, -0.25, -0.18, 1.1);
    // 花饰 + 金叶发簪
    var orn = G(head, 0.090, 0.090, 0.054);
    for (var k = 0; k < 5; k++) { var an = k / 5 * Math.PI * 2; M(orn, sph(0.016, 8, 6), mFlower, Math.cos(an) * 0.021, Math.sin(an) * 0.021, 0, 1, 1, 0.5); }
    M(orn, sph(0.010, 8, 6), mGold, 0, 0, 0.004);
    var pin = M(head, cyl(0.004, 0.002, 0.14, 6), mGold, 0.070, 0.100, -0.010); pin.rotation.z = 1.15; pin.rotation.y = 0.2;
    M(head, octa(0.011), mGold, 0.132, 0.112, 0.0);

    // ---- 蝉翼（两对，青玉薄翼；动画驱动 wL/wR 绕 Z 扇动）----
    var wingMap = tex(192, 256, function (x, w, h) {
      x.clearRect(0, 0, w, h);
      var g = x.createLinearGradient(0, h, 0, 0);
      g.addColorStop(0, 'rgba(22,140,122,0.55)'); g.addColorStop(0.5, 'rgba(56,190,166,0.72)'); g.addColorStop(1, 'rgba(140,238,214,0.92)');
      x.fillStyle = g; x.beginPath(); x.moveTo(w * 0.5, h * 0.98);
      x.bezierCurveTo(w * 0.04, h * 0.80, w * 0.02, h * 0.42, w * 0.30, h * 0.10);
      x.bezierCurveTo(w * 0.42, h * 0.02, w * 0.62, h * 0.02, w * 0.78, h * 0.16);
      x.bezierCurveTo(w * 0.98, h * 0.42, w * 0.95, h * 0.78, w * 0.5, h * 0.98);
      x.closePath(); x.fill();
      x.strokeStyle = 'rgba(240,255,250,0.92)'; x.lineWidth = 3; x.stroke();
      x.lineWidth = 1.6; x.strokeStyle = 'rgba(232,255,248,0.82)';
      var rx = w * 0.5, ry = h * 0.97;
      [[w * 0.30, h * 0.10], [w * 0.78, h * 0.16], [w * 0.12, h * 0.45], [w * 0.90, h * 0.50], [w * 0.22, h * 0.72], [w * 0.80, h * 0.74]].forEach(function (p) {
        x.beginPath(); x.moveTo(rx, ry); x.quadraticCurveTo((rx + p[0]) / 2 + (p[0] < rx ? -20 : 20), (ry + p[1]) / 2, p[0], p[1]); x.stroke();
      });
      x.strokeStyle = 'rgba(214,250,242,0.5)'; x.lineWidth = 1.1;
      for (var q = 1; q < 7; q++) { var yy = h * (0.15 + q * 0.11); x.beginPath(); x.moveTo(w * 0.16, yy + 12); x.quadraticCurveTo(w * 0.5, yy - 18, w * 0.86, yy + 8); x.stroke(); }
    });
    var wingMat = new T.MeshStandardMaterial({ map: wingMap, color: 0x40dcc4, transparent: true, opacity: 0.9, roughness: 0.3, metalness: 0.05, emissive: 0x16a08c, emissiveIntensity: 1.3, side: T.DoubleSide, depthWrite: false, alphaTest: 0.02 });
    function wing(sx) {
      var wg = G(torso, 0.075 * sx, 0.31, -0.10);
      var geoA = new T.PlaneGeometry(0.38, 0.54); geoA.translate(0, 0.27, 0);
      var geoB = new T.PlaneGeometry(0.27, 0.38); geoB.translate(0, 0.19, 0);
      var a = M(wg, geoA, wingMat, 0.03 * sx, 0.02, 0); a.scale.x = sx; a.renderOrder = 3;
      var b = M(wg, geoB, wingMat, 0.02 * sx, 0.01, -0.01); b.scale.x = sx * 0.92; b.rotation.z = -sx * 0.62; b.renderOrder = 3;
      wg.rotation.z = 1.22 * sx;
      return wg;
    }
    var wL = wing(-1), wR = wing(1);
    // 灵光尘
    var moteM = mat(0xbdf8ea, { r: 0.3, e: 0x8ef2dc, ei: 2.0 });
    M(root, sph(0.016, 8, 6), moteM, 0.26, 1.26, -0.28); M(root, sph(0.012, 8, 6), moteM, -0.30, 1.02, -0.20); M(root, sph(0.010, 8, 6), moteM, 0.10, 1.50, -0.30);

    return { kind: 'elf', root: root, torso: torso, armL: armL, armR: armR, legL: legL, legR: legR, head: head, wL: wL, wR: wR, mats: collectMats(root) };
  }

  // ==========================================================================
  // 2. mage · 星官术士（紫袍执杖）—— 1.83m 男 / 星图披肩 / 金冠高马尾 / 法杖灵珠
  // ==========================================================================
  function makeMage() {
    var root = new T.Group();
    var skin = mat(0xf0cfb6, { r: 0.58 });
    var mHair = mat(0x14172a, { r: 0.4, ds: true }), mHairHi = mat(0x2b3560, { r: 0.36, ds: true });
    var mRobe = mat(0x2c2b66, { r: 0.72, ds: true }), mRobeD = mat(0x181741, { r: 0.7, ds: true }), mRobeL = mat(0x4a4c9a, { r: 0.68, ds: true });
    var mCream = mat(0xeee8da, { r: 0.78, ds: true }), mGold = mat(0xe4bd6a, { r: 0.32, m: 0.65 });
    var mBoot = mat(0x15131c, { r: 0.55 }), mLeather = mat(0x3a2a22, { r: 0.6 });
    var mOrb = mat(0x9fe8ff, { r: 0.15, m: 0.1, e: 0x66d4ff, ei: 1.6 });
    var mWood = mat(0x241a1a, { r: 0.42, m: 0.25 }), mJade = mat(0x7fd6b8, { r: 0.25, m: 0.1, e: 0x2f9b7a, ei: 0.4 });

    // 星图披肩贴图
    var starMap = tex(256, 128, function (x, w, h) {
      var g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#1a1f4a'); g.addColorStop(1, '#2a3270');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
      var pts = [[30, 30], [70, 42], [105, 30], [140, 48], [176, 36], [214, 62], [150, 86], [88, 92], [44, 76], [200, 26]];
      x.strokeStyle = 'rgba(250,222,150,0.65)'; x.lineWidth = 1.4;
      x.beginPath(); x.moveTo(pts[0][0], pts[0][1]); pts.forEach(function (p) { x.lineTo(p[0], p[1]); }); x.stroke();
      pts.forEach(function (p, i) { x.fillStyle = i % 3 ? 'rgba(255,236,180,1)' : 'rgba(180,226,255,1)'; x.beginPath(); x.arc(p[0], p[1], i % 3 ? 2.8 : 3.8, 0, 6.3); x.fill(); });
      for (var i = 0; i < 60; i++) { x.fillStyle = 'rgba(255,240,200,' + (0.3 + Math.random() * 0.55) + ')'; x.fillRect(Math.random() * w, Math.random() * h, 1.8, 1.8); }
      x.fillStyle = 'rgba(228,189,106,0.95)'; x.fillRect(0, h - 8, w, 3.5); x.fillRect(0, h - 2, w, 1.5);
    });

    // ---- 靴（袍下露出）----
    [-1, 1].forEach(function (sx) {
      M(root, sph(0.5, 12, 10), mBoot, sx * 0.095, 0.075, 0.055, 0.125, 0.115, 0.26);
      M(root, box(0.12, 0.03, 0.27), mat(0x0d0c12, { r: 0.8 }), sx * 0.095, 0.022, 0.055);
      var ank = M(root, tor(0.050, 0.011, 14, 6), mGold, sx * 0.095, 0.135, 0.0); ank.rotation.x = Math.PI / 2;
    });

    // ---- 下裳：内白裙 + 外紫袍（前开窄衩）----
    lathe(root, mCream, [[0.33, 0.12], [0.31, 0.22], [0.25, 0.50], [0.198, 0.80], [0.170, 1.0]], 26, 14, 0.03);
    lathe(root, mRobe, [[0.385, 0.115], [0.365, 0.23], [0.285, 0.52], [0.212, 0.82], [0.180, 1.02]], 26, 12, 0.036, 1, 1, 1, Math.PI * 0.065, Math.PI * 1.87);
    lathe(root, mRobeD, [[0.390, 0.115], [0.380, 0.17], [0.365, 0.23]], 26, 12, 0.036, 1, 1, 1, Math.PI * 0.065, Math.PI * 1.87);
    var hem = M(root, tor(0.383, 0.012, 48, 8), mGold, 0, 0.122, 0); hem.rotation.x = Math.PI / 2;
    // 前襟滚边（沿袍面斜垂）
    [-1, 1].forEach(function (sx) {
      ribbon(root, mRobeL, 0.90, 0.042, 0.02, sx * 0.090, 1.005, 0.180, -0.214, 0, sx * 0.035, 1.2 + sx);
      ribbon(root, mGold, 0.90, 0.024, 0.012, sx * 0.078, 1.005, 0.188, -0.214, 0, sx * 0.030, sx);
    });
    // 腰带 + 金扣 + 玉佩
    M(root, cyl(0.186, 0.192, 0.075, 24, true), mLeather, 0, 1.025, 0).scale.z = 0.68;
    M(root, box(0.072, 0.062, 0.028), mGold, 0.0, 1.025, 0.128);
    M(root, sph(0.020, 10, 8), mJade, 0.0, 1.025, 0.145);
    M(root, tor(0.028, 0.009, 18, 6), mJade, 0.148, 0.935, 0.105).rotation.x = 0.1;
    M(root, cyl(0.004, 0.004, 0.085, 6), mGold, 0.148, 0.985, 0.105);
    ribbon(root, mGold, 0.24, 0.028, 0.02, 0.148, 0.905, 0.105, 0.03, 0, 0.05, 2.0);

    // 上袍
    lathe(root, mRobe, [[0.182, 1.00], [0.186, 1.12], [0.200, 1.30], [0.208, 1.40], [0.136, 1.465], [0.068, 1.485]], 24, 0, 0, 1, 1, 0.66);
    // 星图披肩（盖肩，前开）
    lathe(root, mat(0xffffff, { r: 0.62, ds: true, map: starMap }), [[0.255, 1.265], [0.24, 1.34], [0.19, 1.42], [0.118, 1.465], [0.070, 1.485]], 26, 0, 0, 1, 1, 0.76, Math.PI * 0.09, Math.PI * 1.82);
    var capeTrim = M(root, tor(0.255, 0.010, 44, 6), mGold, 0, 1.267, 0); capeTrim.rotation.x = Math.PI / 2; capeTrim.scale.z = 0.76;
    // 交领：白内领 + 金领缘（收短到披肩之下）
    [-1, 1].forEach(function (sx) {
      rot(M(root, box(0.030, 0.20, 0.022), mCream, sx * 0.038, 1.382, 0.110), -0.08, 0, -sx * 0.42);
      rot(M(root, box(0.022, 0.225, 0.018), mGold, sx * 0.056, 1.375, 0.108), -0.08, 0, -sx * 0.42);
    });
    // 肩
    M(root, sph(0.060, 12, 10), mRobe, -0.192, 1.40, 0, 1, 0.92, 0.9);
    M(root, sph(0.060, 12, 10), mRobe, 0.192, 1.40, 0, 1, 0.92, 0.9);

    // ---- 手臂（肩为轴；右臂持杖）----
    function arm(sx) {
      var a = G(root, 0.205 * sx, 1.40, 0);
      a.rotation.z = 0.07 * sx;
      M(a, sph(0.062, 12, 10), mRobe, 0, 0, 0);
      M(a, cap(0.042, 0.20, 10), mRobeL, 0.005 * sx, -0.15, 0);
      M(a, cyl(0.062, 0.135, 0.46, 16, true), mRobe, 0.004 * sx, -0.255, 0);
      // 袖口深紫层 + 金缘 + 白内衬
      M(a, cyl(0.090, 0.142, 0.16, 16, true), mRobeD, 0.004 * sx, -0.405, 0);
      var cuff = M(a, tor(0.135, 0.015, 26, 8), mGold, 0.004 * sx, -0.479, 0); cuff.rotation.x = Math.PI / 2;
      M(a, cyl(0.118, 0.130, 0.06, 16, true), mCream, 0.004 * sx, -0.465, 0);
      lock(a, mRobeD, 0.28, 0.09, 0.018, 0.095 * sx, -0.475, 0.03, 0, 0, 0.20 * sx);
      lock(a, mRobeL, 0.20, 0.065, 0.016, 0.040 * sx, -0.48, 0.065, 0, 0, 0.48 * sx);
      M(a, cap(0.031, 0.12, 10), skin, 0.005 * sx, -0.455, 0.02);
      var hand = M(a, sph(0.5, 12, 10), skin, 0.005 * sx, -0.548, 0.032, 0.078, 0.103, 0.060);
      M(a, cap(0.011, 0.035, 8), skin, 0.005 * sx - 0.032 * sx, -0.535, 0.05).rotation.z = 0.65 * sx;
      return a;
    }
    var armL = arm(-1), armR = arm(1);

    // ---- 法杖（挂在右臂，随手摆动）----
    var staff = G(armR, 0.048, -0.435, 0.080);
    M(staff, cyl(0.020, 0.025, 1.84, 12), mWood, 0, 0.08, 0);
    [0.50, 0.70, 0.88].forEach(function (yy) { var r = M(staff, tor(0.026, 0.008, 14, 6), mGold, 0, yy, 0); r.rotation.x = Math.PI / 2; });
    var r2 = M(staff, tor(0.027, 0.009, 14, 6), mGold, 0, -0.66, 0); r2.rotation.x = Math.PI / 2;
    var bot = M(staff, cone(0.030, 0.13, 10), mGold, 0, -0.90, 0); bot.rotation.x = Math.PI;
    // 杖首：金月环托珠
    var cres = M(staff, new T.TorusGeometry(0.100, 0.018, 10, 26, Math.PI * 1.45), mGold, 0, 1.012, 0);
    cres.rotation.z = -Math.PI * 0.72;
    M(staff, cone(0.032, 0.10, 8), mGold, 0, 0.982, 0);
    var orb = M(staff, sph(0.072, 20, 16), mOrb, 0, 1.032, 0);
    var shardM = mat(0xc8f3ff, { r: 0.2, e: 0x8ee4ff, ei: 1.9 });
    [[0.105, 1.075, 0.02, 0.022], [-0.10, 1.06, 0.04, 0.018], [0.02, 1.13, -0.05, 0.016], [-0.04, 0.965, 0.06, 0.015]].forEach(function (sd) {
      var sh = M(staff, octa(sd[3]), shardM, sd[0], sd[1], sd[2]); sh.rotation.y = 0.4; sh.rotation.z = 0.3;
    });
    // 流苏
    M(staff, cyl(0.005, 0.005, 0.12, 6), mGold, 0.065, 0.93, 0);
    M(staff, sph(0.02, 8, 6), mGold, 0.065, 0.865, 0);
    M(staff, cone(0.024, 0.16, 8), mat(0xb64b52, { r: 0.7, ds: true }), 0.065, 0.78, 0);

    // ---- 颈 + 头 ----
    M(root, cyl(0.042, 0.050, 0.13, 12), skin, 0, 1.495, 0);
    var head = G(root, 0, 1.60, 0.008);
    head.scale.setScalar(1.12);
    M(head, sph(0.115, 20, 16), skin, 0, 0, 0, 0.94, 1.05, 0.96);
    face(head, skin, { fem: false, iris: 0x3f55a8, ew: 0.049, eh: 0.031, mouth: 0xa86b64, browCol: 0x101322, browTilt: 0.14, browW: 0.058, mouthW: 0.028 });
    hairShell(head, mHair, mHairHi, { len: 0.58, tilt: -0.34 });
    [-1, 1].forEach(function (sx) { lock(head, mHair, 0.19, 0.030, 0.016, sx * 0.100, 0.032, 0.042, -0.05, 0, sx * 0.06); });
    // 刘海：三七分细碎斜扫
    lock(head, mHair, 0.090, 0.045, 0.016, -0.046, 0.090, 0.082, -0.38, 0, 0.40);
    lock(head, mHairHi, 0.075, 0.032, 0.014, -0.010, 0.096, 0.088, -0.36, 0, 0.16);
    lock(head, mHair, 0.065, 0.036, 0.015, 0.032, 0.094, 0.084, -0.38, 0, -0.26);
    lock(head, mHair, 0.055, 0.028, 0.013, 0.074, 0.084, 0.066, -0.32, 0, -0.52);
    // 高马尾（脑后长垂）+ 发冠金簪
    var tailG = G(head, 0, 0.100, -0.085);
    M(tailG, sph(0.050, 14, 10), mHair, 0, -0.01, 0, 1.1, 0.9, 1.1);
    [[-0.034, 0.0, -0.01, 0.46, 0.058, 0.05], [0.0, 0.01, -0.03, 0.56, 0.068, 0.0], [0.034, 0.0, -0.01, 0.44, 0.056, -0.06]].forEach(function (b, i) {
      var lk = lock(tailG, i === 1 ? mHairHi : mHair, b[3], b[4], 0.034, b[0], -0.02, -0.02, 0.26, 0, b[5]); lk.position.z = -0.02;
    });
    // 发冠：金箍 + 竖簪 + 横簪
    M(head, cyl(0.034, 0.044, 0.062, 12, true), mGold, 0, 0.152, -0.035);
    M(head, cyl(0.040, 0.046, 0.026, 12, true), mGold, 0, 0.118, -0.030);
    var pk = M(head, box(0.011, 0.10, 0.011), mGold, 0, 0.198, -0.035);
    M(head, sph(0.015, 8, 6), mJade, 0, 0.224, -0.035);
    var hp = M(head, cyl(0.005, 0.003, 0.20, 6), mGold, 0.0, 0.168, -0.035); hp.rotation.z = Math.PI / 2; hp.rotation.y = 0.3;
    // 额前细金链 + 青玉坠
    var circ = M(head, tor(0.112, 0.0045, 28, 6), mGold, 0, 0.056, -0.004); circ.rotation.x = 1.44;
    M(head, octa(0.015), mJade, 0, 0.062, 0.111).scale.z = 0.4;

    return { kind: 'mage', root: root, armL: armL, armR: armR, head: head, staff: staff, orb: orb, mats: collectMats(root) };
  }

  // ==========================================================================
  // 3. zombie · 行尸（破衣村夫）—— 1.63m 枯瘦 / 灰青皮 / 暗金瞳 / 破褐短褐
  // ==========================================================================
  function makeZombie() {
    var root = new T.Group();
    var skin = mat(0x9fae93, { r: 0.78 }), skinD = mat(0x7f8f79, { r: 0.8 });
    var mHair = mat(0x1b1a1d, { r: 0.5, ds: true }), mHairHi = mat(0x333136, { r: 0.45, ds: true });
    var mCloth = mat(0x5e574b, { r: 0.9, ds: true }), mClothD = mat(0x433d34, { r: 0.92, ds: true }), mInner = mat(0xb9ae97, { r: 0.88, ds: true });
    var mRope = mat(0xa58d5f, { r: 0.85 }), mShoe = mat(0x2a2521, { r: 0.85 });
    var mEye = mat(0xffc04d, { r: 0.3, e: 0xffa531, ei: 1.8 });

    // ---- 腿（髋为轴；裤管 + 绑腿 + 布鞋）----
    function leg(sx) {
      var l = G(root, 0.105 * sx, 0.80, 0);
      M(l, cyl(0.088, 0.072, 0.38, 12), mClothD, 0, -0.18, 0);       // 破裤
      M(l, box(0.05, 0.05, 0.02), mCloth, -0.06 * sx, -0.12, 0.065).rotation.z = 0.3; // 补丁
      var sh = G(l, 0, -0.39, 0);
      M(sh, cap(0.043, 0.25, 10), skin, 0, -0.150, 0);              // 小腿
      M(sh, cyl(0.047, 0.050, 0.030, 12), mat(0x8e836d, { r: 0.85 }), 0, -0.10, 0);  // 绑腿旧布
      M(sh, cyl(0.045, 0.048, 0.028, 12), mat(0x837862, { r: 0.85 }), 0, -0.17, 0);
      M(sh, cyl(0.044, 0.047, 0.026, 12), mClothD, 0, -0.24, 0);
      M(sh, sph(0.5, 12, 10), mShoe, 0, -0.355, 0.052, 0.125, 0.088, 0.26);  // 布鞋
      M(sh, box(0.112, 0.026, 0.255), mat(0x151311, { r: 0.9 }), 0, -0.396, 0.052);
      M(sh, box(0.032, 0.036, 0.03), skinD, 0.012, -0.338, 0.175);   // 露趾破口
      return { l: l, s: sh };
    }
    var legL = leg(-1), legR = leg(1);

    // ---- 躯干（腰为轴）----
    var body = G(root, 0, 0.80, 0);
    // 短褐上衣
    lathe(body, mCloth, [[0.185, -0.04], [0.19, 0.06], [0.178, 0.16], [0.196, 0.30], [0.205, 0.40], [0.125, 0.465], [0.066, 0.48]], 22, 0, 0, 1, 1, 0.68);
    // 内领
    lathe(body, mInner, [[0.07, 0.42], [0.085, 0.46], [0.06, 0.49]], 16, 0, 0, 1, 1, 0.7);
    // 破衣下摆：一圈长短不一的碎布条
    for (var i = 0; i < 12; i++) {
      var an = i / 12 * Math.PI * 2 + 0.26;
      var rr = 0.192 + (i % 3) * 0.008;
      var lk = lock(body, i % 2 ? mCloth : mClothD, 0.17 + (i % 4) * 0.045, 0.075, 0.016, Math.sin(an) * rr, 0.0, Math.cos(an) * rr * 0.72, 0.06 * Math.cos(an), an + Math.PI, (i % 5 - 2) * 0.05);
      lk.scale.z = 0.72;
    }
    // 交领破襟（斜搭）
    rot(M(body, box(0.040, 0.30, 0.020), mInner, -0.045, 0.325, 0.120), -0.09, 0, 0.44);
    rot(M(body, box(0.046, 0.31, 0.022), mClothD, 0.060, 0.320, 0.122), -0.09, 0, -0.42);
    // 胸前后补丁 + 破口
    M(body, box(0.085, 0.075, 0.016), mClothD, -0.075, 0.22, 0.124).rotation.z = 0.12;
    M(body, box(0.06, 0.05, 0.018), mInner, 0.065, 0.135, 0.118).rotation.z = -0.2;
    // 草绳腰带 + 结 + 垂绳
    M(body, cyl(0.184, 0.188, 0.036, 22, true), mRope, 0, 0.035, 0).scale.z = 0.69;
    M(body, sph(0.028, 10, 8), mRope, -0.045, 0.028, 0.125, 1.2, 0.9, 0.7);
    rot(M(body, cyl(0.011, 0.013, 0.24, 8), mRope, -0.055, -0.085, 0.132), 0.10, 0, 0.16);
    rot(M(body, cyl(0.010, 0.012, 0.18, 8), mRope, -0.015, -0.065, 0.135), 0.10, 0, -0.22);
    // 肩
    M(body, sph(0.072, 12, 10), mCloth, -0.20, 0.40, 0, 1.0, 0.92, 0.9);
    M(body, sph(0.072, 12, 10), mCloth, 0.20, 0.40, 0, 1.0, 0.92, 0.9);

    // ---- 手臂（肩为轴；破袖 + 枯臂 + 张爪）----
    function arm(sx) {
      var a = G(body, 0.212 * sx, 0.395, 0);
      M(a, sph(0.072, 12, 10), mCloth, 0, 0, 0);
      // 破袖筒（及肘，袖口撕成三角）
      M(a, cyl(0.070, 0.092, 0.28, 14, true), mCloth, 0.004 * sx, -0.14, 0);
      for (var t = -1; t <= 1; t++) {
        lock(a, mClothD, 0.08 + (t === 0 ? 0.03 : 0), 0.06, 0.015, 0.05 * t * sx + 0.03 * sx, -0.28, 0.04 + (t === 0 ? 0.04 : 0), 0.1, 0, 0.2 * t);
      }
      M(a, tor(0.091, 0.011, 16, 6), mClothD, 0.004 * sx, -0.275, 0).rotation.x = Math.PI / 2;
      // 前臂（枯瘦）
      M(a, cap(0.036, 0.24, 10), skin, 0.006 * sx, -0.40, 0.005);
      M(a, sph(0.034, 10, 8), skinD, 0.006 * sx, -0.30, 0.008, 1, 0.8, 1);
      // 手：掌 + 四指 + 拇指
      var hx = 0.008 * sx, hy = -0.565, hz = 0.02;
      M(a, sph(0.5, 12, 10), skin, hx, hy, hz, 0.085, 0.105, 0.05);
      for (var f = 0; f < 4; f++) {
        var fx = hx + (f - 1.5) * 0.022;
        var fg = G(a, fx, hy - 0.035, hz + 0.006);
        var f1 = M(fg, cap(0.0105, 0.060, 6), skin, 0, -0.035, 0.004); f1.rotation.x = -0.45 - f * 0.05;
        var f2 = M(fg, cap(0.009, 0.045, 6), skinD, 0, -0.088, 0.038); f2.rotation.x = -1.15;
        M(fg, cone(0.012, 0.028, 5), mat(0x3d3a30, { r: 0.5, m: 0.3 }), 0, -0.118, 0.062).rotation.x = -2.0;
      }
      var th = M(a, cap(0.011, 0.05, 6), skin, hx - 0.038 * sx, hy - 0.015, hz + 0.012); th.rotation.z = 0.85 * sx; th.rotation.x = -0.5;
      // 手上伤痕
      M(a, box(0.045, 0.010, 0.012), mat(0x5d3a3a, { r: 0.8 }), hx, hy + 0.012, hz + 0.024).rotation.z = 0.3;
      return a;
    }
    var armL = arm(-1), armR = arm(1);

    // ---- 颈 + 头 ----
    M(body, cyl(0.036, 0.045, 0.10, 12), skinD, 0, 0.495, 0.008);
    var head = G(body, 0, 0.600, 0.030);
    head.scale.setScalar(1.06);
    M(head, sph(0.115, 20, 16), skin, 0, 0, 0, 0.94, 1.05, 0.96);
    // 颧骨（轻，不堆成獠牙吻部）
    [-1, 1].forEach(function (sx) { M(head, sph(0.5, 10, 8), skin, sx * 0.078, -0.018, 0.074, 0.052, 0.06, 0.04); });
    var fc = face(head, skin, { fem: false, socket: true, glow: true, iris: 0xffc04d, glowEI: 1.8, gap: true, browTilt: -0.32, browCol: 0x141518, browW: 0.062, browH: 0.011, mouthY: -0.052, noEars: false });
    // 破相加：嘴角撕裂线
    [-1, 1].forEach(function (sx) { rot(M(head, box(0.035, 0.007, 0.012), mat(0x2a1717, { r: 0.9 }), sx * 0.046, -0.044, 0.098), 0, 0, sx * 0.5); });
    // 乱发：发帽 + 竖立的碎发 + 歪束发髻 + 半散长发
    var zCap = M(head, new T.SphereGeometry(0.123, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.58), mHair, 0, 0.012, -0.006, 1.03, 1.05, 1.04); zCap.rotation.x = -0.22;
    M(head, new T.SphereGeometry(0.118, 16, 12, 0, Math.PI * 2, Math.PI * 0.30, Math.PI * 0.50), mHair, 0, -0.004, -0.032, 1.0, 1.1, 0.9);
    lock(head, mHair, 0.085, 0.05, 0.02, -0.055, 0.088, 0.075, -0.40, 0, 0.30);
    lock(head, mHairHi, 0.070, 0.04, 0.018, -0.010, 0.095, 0.088, -0.36, 0, 0.05);
    lock(head, mHair, 0.095, 0.045, 0.02, 0.045, 0.09, 0.078, -0.42, 0, -0.28);
    lock(head, mHair, 0.060, 0.032, 0.016, 0.085, 0.078, 0.055, -0.34, 0, -0.55);
    // 竖立乱翘的碎发
    lock(head, mHair, 0.085, 0.032, 0.016, -0.085, 0.100, 0.010, 0.3, 0, 0.95);
    lock(head, mHairHi, 0.09, 0.034, 0.016, 0.060, 0.112, -0.010, 0.25, 0, -0.85);
    lock(head, mHair, 0.07, 0.03, 0.014, 0.0, 0.118, 0.0, 0.35, 0, 0.1);
    // 歪髻 + 破布条
    M(head, sph(0.046, 12, 10), mHair, 0.038, 0.135, -0.045, 1.1, 0.9, 1.0);
    M(head, tor(0.040, 0.008, 14, 6), mClothD, 0.038, 0.118, -0.045).rotation.x = 1.1;
    lock(head, mHair, 0.20, 0.04, 0.02, 0.075, 0.105, -0.06, 0.45, 0, -0.55);
    lock(head, mHair, 0.16, 0.04, 0.02, -0.07, 0.06, -0.08, 0.4, 0, 0.4);
    // 颈后碎发
    lock(head, mHair, 0.20, 0.055, 0.024, -0.03, -0.01, -0.10, 0.25, 0, 0.1);
    lock(head, mHairHi, 0.17, 0.05, 0.022, 0.035, -0.01, -0.10, 0.25, 0, -0.12);

    var eyes = [fc.eyeL, fc.eyeR];
    return { kind: 'zombie', root: root, body: body, armL: armL, armR: armR, legL: legL.l, legR: legR.l, shinL: legL.s, shinR: legR.s, head: head, eyes: eyes, mats: collectMats(root) };
  }

  // ==========================================================================
  // 4. immortal · 白衣剑仙（御剑）—— 1.9m 清冷 / 银白长发 / 冰蓝仙袍 / 飞剑 / 旋转背光
  // ==========================================================================
  function makeImmortal() {
    var root = new T.Group();
    var skin = mat(0xf4e6da, { r: 0.55 });
    var mHair = mat(0xeaf0f6, { r: 0.38, ds: true }), mHairD = mat(0xb4c8db, { r: 0.4, ds: true });
    var mWhite = mat(0xf6f8fb, { r: 0.66, ds: true }), mWhiteD = mat(0xd7e3ef, { r: 0.68, ds: true });
    var mIce = mat(0x9fd0ec, { r: 0.5, ds: true }), mIceD = mat(0x5a9cc4, { r: 0.5, ds: true });
    var mGold = mat(0xe9c97c, { r: 0.3, m: 0.7 }), mSilver = mat(0xdbe6f2, { r: 0.25, m: 0.85 });
    var mBoot = mat(0xe3ecf5, { r: 0.6 });
    var mBlade = mat(0xeaf6ff, { r: 0.15, m: 0.85, e: 0x8fd4ff, ei: 0.35 });
    var mGlow = mat(0xa8e4ff, { r: 0.2, e: 0x6cc8ff, ei: 2.2 });
    var mJade = mat(0x8fd6b8, { r: 0.25, m: 0.1, e: 0x2f9b7a, ei: 0.4 });

    // ---- 飞剑（剑身沿 +Z，剑尖朝前；人立于剑上）----
    var sword = G(root, 0, 0.0, 0.02);
    M(sword, box(0.095, 0.020, 1.42), mBlade, 0, 0.0, 0.36);
    M(sword, box(0.048, 0.026, 1.30), mat(0xffffff, { r: 0.2, m: 0.6, e: 0xbfe9ff, ei: 0.6 }), 0, 0.0, 0.34);
    var tip = M(sword, cone(0.066, 0.30, 4), mBlade, 0, 0.0, 1.20); tip.rotation.x = Math.PI / 2; tip.rotation.y = Math.PI / 4; tip.scale.x = 0.72; tip.scale.z = 0.12;
    M(sword, box(0.26, 0.052, 0.065), mGold, 0, 0.0, -0.375);
    M(sword, octa(0.026), mGlow, 0, 0.0, -0.375);
    var hilt = M(sword, cyl(0.030, 0.033, 0.34, 10), mat(0x233a5c, { r: 0.6 }), 0, 0.0, -0.59); hilt.rotation.x = Math.PI / 2;
    [0, 1, 2].forEach(function (i) { var r = M(sword, tor(0.032, 0.006, 12, 6), mSilver, 0, 0.0, -0.48 - i * 0.10); r.rotation.y = Math.PI / 2; });
    M(sword, sph(0.044, 12, 10), mGold, 0, 0.0, -0.79, 1, 0.9, 0.8);
    ribbon(sword, mat(0x7fb8dc, { r: 0.6, ds: true }), 0.46, 0.038, 0.035, -0.02, -0.03, -0.79, 0.12, 0.2, 0.1, 0.4);
    ribbon(sword, mat(0xf6f8fb, { r: 0.6, ds: true }), 0.38, 0.030, 0.03, 0.025, -0.03, -0.80, 0.10, -0.15, -0.1, 1.3);
    var glowMap = tex(64, 256, function (x, w, h) {
      var g = x.createLinearGradient(0, 0, w, 0); g.addColorStop(0, 'rgba(120,200,255,0)'); g.addColorStop(0.5, 'rgba(150,220,255,0.55)'); g.addColorStop(1, 'rgba(120,200,255,0)');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
    });
    var gl = M(sword, new T.PlaneGeometry(0.40, 1.62), new T.MeshBasicMaterial({ map: glowMap, transparent: true, opacity: 0.5, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }), 0, -0.03, 0.34);
    gl.rotation.x = -Math.PI / 2; gl.renderOrder = 2;
    [[0.06, 0.05, 0.9], [-0.07, 0.04, 0.2], [0.03, 0.06, -0.15], [-0.05, 0.05, 1.15]].forEach(function (s) { M(sword, sph(0.014, 6, 6), mGlow, s[0], s[1], s[2]); });

    // ---- 身（靴立于剑面）----
    [-1, 1].forEach(function (sx) {
      M(root, sph(0.5, 12, 10), mBoot, sx * 0.088, 0.085, 0.055, 0.11, 0.105, 0.25);
      M(root, box(0.105, 0.028, 0.255), mIceD, sx * 0.088, 0.032, 0.055);
      var ank = M(root, tor(0.046, 0.009, 14, 6), mSilver, sx * 0.088, 0.14, 0.0); ank.rotation.x = Math.PI / 2;
    });
    // 内白裙
    lathe(root, mWhite, [[0.285, 0.235], [0.272, 0.36], [0.232, 0.60], [0.192, 0.84], [0.172, 1.0]], 28, 16, 0.026);
    // 外层冰纱（半透，前开）
    lathe(root, mat(0x9ccdea, { r: 0.55, ds: true, t: true, o: 0.55 }), [[0.312, 0.225], [0.292, 0.38], [0.242, 0.64], [0.196, 0.88], [0.176, 1.0]], 26, 12, 0.045, 1, 1, 1, Math.PI * 0.10, Math.PI * 1.80);
    // 身后冰蓝披纱（拖曳在后，增加轮廓层次）
    lathe(root, mat(0xcfe8fa, { r: 0.6, ds: true, t: true, o: 0.42 }), [[0.40, 0.24], [0.37, 0.50], [0.30, 0.84], [0.225, 1.18], [0.18, 1.40]], 20, 9, 0.06, 1, 1, 1, Math.PI * 0.56, Math.PI * 0.88);
    // 裙摆渐变冰蓝 + 银边
    lathe(root, mIce, [[0.292, 0.235], [0.286, 0.27], [0.276, 0.33]], 28, 16, 0.026);
    var hem = M(root, tor(0.29, 0.010, 48, 8), mIceD, 0, 0.24, 0); hem.rotation.x = Math.PI / 2;
    var hem2 = M(root, tor(0.280, 0.006, 48, 6), mSilver, 0, 0.275, 0); hem2.rotation.x = Math.PI / 2;

    // 腰封（冰蓝绦 + 银扣 + 前垂带 + 两侧飘带）
    M(root, cyl(0.180, 0.186, 0.075, 24, true), mIce, 0, 1.02, 0).scale.z = 0.68;
    M(root, cyl(0.186, 0.186, 0.018, 24, true), mSilver, 0, 1.052, 0).scale.z = 0.68;
    M(root, tor(0.040, 0.011, 18, 6), mSilver, 0, 1.02, 0.128);
    M(root, sph(0.022, 10, 8), mGlow, 0, 1.02, 0.14);
    lock(root, mat(0xcfe9fa, { r: 0.6, ds: true }), 0.56, 0.085, 0.014, 0, 0.995, 0.178, -0.27, 0, 0);
    lock(root, mat(0xe8f5fd, { r: 0.6, ds: true }), 0.46, 0.060, 0.012, -0.065, 0.995, 0.168, -0.2, 0, 0.08);
    lock(root, mat(0xe8f5fd, { r: 0.6, ds: true }), 0.46, 0.060, 0.012, 0.065, 0.995, 0.168, -0.2, 0, -0.08);
    // 前襟冰蓝滚边
    [-1, 1].forEach(function (sx) {
      ribbon(root, mIceD, 0.72, 0.028, 0.018, sx * 0.092, 1.0, 0.174, -0.25, 0, sx * 0.035, sx);
    });

    // 上袍
    lathe(root, mWhite, [[0.178, 1.00], [0.184, 1.12], [0.198, 1.30], [0.205, 1.40], [0.134, 1.465], [0.066, 1.485]], 24, 0, 0, 1, 1, 0.66);
    // 交领：白 + 冰蓝缘
    [-1, 1].forEach(function (sx) {
      rot(M(root, box(0.030, 0.20, 0.024), mat(0xffffff, { r: 0.6 }), sx * 0.038, 1.382, 0.110), -0.08, 0, -sx * 0.42);
      rot(M(root, box(0.022, 0.225, 0.018), mIceD, sx * 0.056, 1.375, 0.108), -0.08, 0, -sx * 0.42);
    });
    // 云肩（银边小披）
    lathe(root, mat(0xe9f4fc, { r: 0.55, ds: true }), [[0.245, 1.30], [0.232, 1.375], [0.182, 1.435], [0.115, 1.47], [0.068, 1.485]], 24, 0, 0, 1, 1, 0.74, Math.PI * 0.10, Math.PI * 1.80);
    var shT = M(root, tor(0.245, 0.009, 40, 6), mSilver, 0, 1.302, 0); shT.rotation.x = Math.PI / 2; shT.scale.z = 0.74;
    M(root, sph(0.058, 12, 10), mWhite, -0.190, 1.40, 0, 1, 0.92, 0.9);
    M(root, sph(0.058, 12, 10), mWhite, 0.190, 1.40, 0, 1, 0.92, 0.9);
    // 肩头银云扣 + 冰穗
    [-1, 1].forEach(function (sx) {
      M(root, octa(0.028), mSilver, sx * 0.196, 1.412, 0.042);
      M(root, cyl(0.004, 0.004, 0.10, 6), mGold, sx * 0.205, 1.35, 0.055);
      M(root, cone(0.020, 0.13, 8), mat(0xe9f4fb, { r: 0.6, ds: true }), sx * 0.205, 1.29, 0.055);
    });

    // ---- 手臂（广袖自然垂立）----
    function arm(sx) {
      var a = G(root, 0.202 * sx, 1.40, 0);
      a.rotation.z = 0.075 * sx;
      M(a, sph(0.058, 12, 10), mWhite, 0, 0, 0);
      M(a, cap(0.040, 0.20, 10), mWhiteD, 0.005 * sx, -0.15, 0);
      M(a, cyl(0.056, 0.118, 0.48, 16, true), mWhite, 0.004 * sx, -0.26, 0);
      M(a, cyl(0.088, 0.124, 0.14, 16, true), mWhiteD, 0.004 * sx, -0.42, 0);
      var cuff = M(a, tor(0.118, 0.013, 26, 8), mIce, 0.004 * sx, -0.497, 0); cuff.rotation.x = Math.PI / 2;
      M(a, cyl(0.102, 0.114, 0.06, 16, true), mIce, 0.004 * sx, -0.482, 0);
      lock(a, mat(0xbfe0f6, { r: 0.55, ds: true, t: true, o: 0.7 }), 0.30, 0.09, 0.014, 0.090 * sx, -0.495, 0.03, 0, 0, 0.20 * sx);
      lock(a, mWhiteD, 0.22, 0.065, 0.014, 0.035 * sx, -0.50, 0.06, 0, 0, 0.46 * sx);
      M(a, cap(0.030, 0.11, 10), skin, 0.005 * sx, -0.475, 0.02);
      M(a, sph(0.5, 12, 10), skin, 0.005 * sx, -0.565, 0.03, 0.072, 0.102, 0.055);
      M(a, cap(0.011, 0.040, 8), skin, 0.005 * sx - 0.028 * sx, -0.55, 0.042).rotation.z = 0.55 * sx;
      return a;
    }
    var armL = arm(-1), armR = arm(1);

    // 仙绦（四条细飘带：绕臂后曳 + 肩后翻飞）
    function tubeRibbon(pts, r, m) {
      var curve = new T.CatmullRomCurve3(pts.map(function (p) { return new T.Vector3(p[0], p[1], p[2]); }));
      return M(root, new T.TubeGeometry(curve, 30, r, 6, false), m);
    }
    var mRib = mat(0xbfe4fb, { r: 0.4, ds: true, e: 0x5fb6e8, ei: 0.6, t: true, o: 0.86 });
    var mRibW = mat(0xffffff, { r: 0.4, ds: true, e: 0x9fd4ff, ei: 0.5, t: true, o: 0.82 });
    tubeRibbon([[-0.15, 1.36, -0.12], [-0.28, 1.20, -0.26], [-0.32, 0.90, -0.36], [-0.24, 0.66, -0.44]], 0.014, mRib);
    tubeRibbon([[0.15, 1.36, -0.12], [0.28, 1.20, -0.26], [0.32, 0.90, -0.36], [0.24, 0.66, -0.44]], 0.014, mRib);
    tubeRibbon([[-0.10, 1.34, -0.16], [-0.28, 1.28, -0.28], [-0.44, 1.10, -0.40], [-0.52, 0.84, -0.48]], 0.010, mRibW);
    tubeRibbon([[0.10, 1.34, -0.16], [0.28, 1.28, -0.28], [0.44, 1.10, -0.40], [0.52, 0.84, -0.48]], 0.010, mRibW);

    // ---- 颈 + 头 ----
    M(root, cyl(0.041, 0.048, 0.125, 12), skin, 0, 1.495, 0);
    var head = G(root, 0, 1.60, 0.008);
    head.scale.setScalar(1.12);
    M(head, sph(0.115, 20, 16), skin, 0, 0, 0, 0.94, 1.05, 0.96);
    face(head, skin, { fem: false, iris: 0x4f97d6, ew: 0.052, eh: 0.034, mouth: 0xb0605c, browCol: 0x4a5d76, browTilt: 0.10, browW: 0.054, mouthW: 0.026 });
    // 银白长发
    hairShell(head, mHairD, mHair, { len: 0.58, tilt: -0.34 });
    [-1, 1].forEach(function (sx) {
      lock(head, mHair, 0.32, 0.034, 0.018, sx * 0.101, 0.028, 0.042, -0.05, 0, sx * 0.07);
      lock(head, mHairD, 0.22, 0.022, 0.012, sx * 0.108, 0.020, 0.052, -0.04, 0, sx * 0.12);
    });
    lock(head, mHairD, 0.095, 0.046, 0.016, -0.050, 0.090, 0.082, -0.38, 0, 0.40);
    lock(head, mHair, 0.080, 0.034, 0.014, -0.014, 0.096, 0.088, -0.36, 0, 0.16);
    lock(head, mHairD, 0.070, 0.036, 0.015, 0.032, 0.094, 0.084, -0.38, 0, -0.28);
    lock(head, mHair, 0.055, 0.028, 0.013, 0.072, 0.084, 0.066, -0.32, 0, -0.52);
    var backCfg = [[-0.070, -0.045, -0.090, 0.50, 0.066, 0.05], [-0.035, -0.055, -0.110, 0.62, 0.074, 0.02], [0.004, -0.058, -0.116, 0.70, 0.078, 0.0], [0.042, -0.055, -0.110, 0.60, 0.074, -0.02], [0.074, -0.045, -0.088, 0.48, 0.062, -0.07]];
    backCfg.forEach(function (b, i) { lock(head, i % 2 ? mHair : mHairD, b[3], b[4], 0.034, b[0], b[1], b[2], 0.10, 0, b[5]); });
    // 半束发髻 + 金冠 + 玉簪
    M(head, sph(0.050, 14, 10), mHair, 0, 0.112, -0.060, 1.15, 0.88, 1.0);
    M(head, cyl(0.040, 0.048, 0.062, 12, true), mGold, 0, 0.146, -0.060);
    M(head, cyl(0.036, 0.044, 0.026, 12, true), mGold, 0, 0.112, -0.060);
    M(head, box(0.011, 0.095, 0.011), mGold, 0, 0.192, -0.060);
    M(head, octa(0.017), mGlow, 0, 0.224, -0.060);
    var hp = M(head, cyl(0.005, 0.003, 0.21, 6), mJade, 0, 0.166, -0.060); hp.rotation.z = Math.PI / 2; hp.rotation.y = 0.35;
    // 额头仙印（淡金菱）
    var mk = M(head, octa(0.013), mGold, 0, 0.062, 0.113); mk.scale.z = 0.22;

    // ---- 背光（halo：整组绕 Z 自转，环上缀金焰/冰晶，转起来有可见流光）----
    var halo = G(root, 0, 1.58, -0.20);
    M(halo, tor(0.36, 0.012, 56, 8), mGold, 0, 0, 0);
    M(halo, tor(0.315, 0.006, 56, 6), mIce, 0, 0, 0);
    var haloMap = tex(128, 128, function (x, w, h) {
      var g = x.createRadialGradient(w / 2, h / 2, w * 0.20, w / 2, h / 2, w * 0.50);
      g.addColorStop(0, 'rgba(160,220,255,0)'); g.addColorStop(0.70, 'rgba(150,215,255,0.30)'); g.addColorStop(0.88, 'rgba(190,235,255,0.55)'); g.addColorStop(1, 'rgba(160,220,255,0)');
      x.fillStyle = g; x.fillRect(0, 0, w, h);
    });
    var disc = M(halo, new T.CircleGeometry(0.36, 40), new T.MeshBasicMaterial({ map: haloMap, transparent: true, opacity: 0.85, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }), 0, 0, -0.01);
    disc.renderOrder = 1;
    for (var i = 0; i < 8; i++) {
      var ang = i / 8 * Math.PI * 2 + 0.20;
      var px = Math.cos(ang) * 0.36, py = Math.sin(ang) * 0.36;
      if (i % 2 === 0) {
        var fl = M(halo, cone(0.026, 0.10, 6), mat(0xffe6a8, { r: 0.3, e: 0xffcf70, ei: 1.4 }), px, py, 0.004);
        fl.rotation.z = ang - Math.PI / 2;
        M(halo, octa(0.022), mGlow, Math.cos(ang + 0.32) * 0.36, Math.sin(ang + 0.32) * 0.36, 0.004);
      } else {
        var g2 = M(halo, octa(0.024), mGlow, px, py, 0.004); g2.rotation.z = ang; g2.scale.z = 0.4;
      }
    }

    return { kind: 'immortal', root: root, head: head, halo: halo, armL: armL, armR: armR, sword: sword, mats: collectMats(root) };
  }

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
    lathe(body, mStrawD, [[0.245, 0.055], [0.275, 0.15], [0.292, 0.245], [0.205, 0.315], [0.10, 0.335]], 22, 0, 0, 1, 1, 0.86);
    var matS = [mStraw, mStrawL, mStrawD];
    for (var i = 0; i < 18; i++) {
      var a = i / 18 * Math.PI * 2 + 0.12, r = 0.286 + (i % 3) * 0.008;
      lock(body, matS[i % 3], 0.16 + (i % 4) * 0.032, 0.058, 0.014, Math.sin(a) * r, 0.262, Math.cos(a) * r * 0.86, -0.24 * Math.cos(a), a, 0.24 * Math.sin(a));
    }
    for (var i2 = 0; i2 < 14; i2++) {
      var a2 = i2 / 14 * Math.PI * 2 + 0.34, r2 = 0.255;
      lock(body, matS[(i2 + 1) % 3], 0.125 + (i2 % 3) * 0.028, 0.052, 0.013, Math.sin(a2) * r2, 0.192, Math.cos(a2) * r2 * 0.86, -0.22 * Math.cos(a2), a2, 0.22 * Math.sin(a2));
    }
    // 肩头草垫
    [-1, 1].forEach(function (sx) { M(body, sph(0.5, 10, 8), mStrawD, sx * 0.215, 0.305, 0, 0.17, 0.085, 0.16); });

    // ---- 双臂（肩为轴 → 前臂 fore）----
    function arm(sx) {
      var a = G(body, 0.232 * sx, 0.355, 0);
      M(a, sph(0.062, 12, 10), mSkin, 0, 0, 0);
      M(a, cap(0.040, 0.17, 10), mSkin, 0.004 * sx, -0.12, 0);
      lock(a, mStraw, 0.11, 0.07, 0.02, 0.035 * sx, -0.035, 0.02, 0, 0, 0.35 * sx);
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
    var hat = G(head, 0, 0.098, 0.0);
    hat.rotation.x = -0.08; hat.rotation.z = 0.06; hat.scale.set(0.93, 1.0, 0.93);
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
    var mCanopy = mat(0xd9a2a2, { r: 0.62, ds: true, map: umbMap, e: 0x4a0d12, ei: 0.45 });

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
    var mStone = mat(0x70756d, { r: 0.93, fs: true }), mStoneD = mat(0x4c514b, { r: 0.95, fs: true }), mStoneL = mat(0x8d9389, { r: 0.9, fs: true });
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
    var mLamp = new T.MeshStandardMaterial({ color: 0xffb04e, map: paperMap, emissive: 0xff7a20, emissiveIntensity: 1.7, roughness: 0.58, metalness: 0.0, side: T.DoubleSide });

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
      var br = M(head, new T.TorusGeometry(0.055, 0.008, 5, 14, Math.PI), mGold, sx * 0.108, 0.148, 0.004); br.rotation.x = 0.12;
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
      var g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#a02324'); g.addColorStop(0.5, '#8a1c20'); g.addColorStop(1, '#65131a');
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
      var g = x.createLinearGradient(0, 40, 500, 240); g.addColorStop(0, '#9c1b20'); g.addColorStop(0.55, '#b53026'); g.addColorStop(1, '#dc9a44');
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
      M(head, sph(0.5, 10, 8), mRedP, sx * 0.108, -0.036, 0.086, 0.05, 0.04, 0.016);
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
        [-1, 1].forEach(function (sx) { var bow = M(tg, sph(0.5, 10, 8), j % 2 ? mPaperGold : mRedP, sx * 0.048, -dy, 0.020, 0.088, 0.056, 0.020); bow.rotation.z = sx * 0.45; });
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

  // ---- 出口 ----
  var BUILD = { elf: makeElf, mage: makeMage, zombie: makeZombie, immortal: makeImmortal, xiao: makeXiao, san: makeSan, shi: makeShi, deng: makeDeng, kite: makeKite };
  function make(kind) { return BUILD[kind] ? BUILD[kind]() : null; }
  global.DaoFig = { make: make, v: '3.9', parts: Object.keys(BUILD) };
})(typeof window !== 'undefined' ? window : this);
