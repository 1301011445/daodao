/* ==========================================================================
   DaoFig v4.0 「手办质感 · 商业级」角色套件  第 1 部分：基础工具 + 人形头部/五官/发型
   接口与 v3.9 完全一致：DaoFig.make(kind) → rig；对外骨骼命名不变。
   ========================================================================== */
(function (global) {
  var T = global.THREE;
  if (!T) return;

  /* ---------- 基础工具 ---------- */
  function mat(c, o) {
    o = o || {};
    var m = new T.MeshStandardMaterial({
      color: c, roughness: o.r == null ? 0.62 : o.r, metalness: o.m == null ? 0 : o.m,
      emissive: o.e == null ? 0x000000 : o.e, emissiveIntensity: o.ei == null ? 1 : o.ei,
      transparent: !!o.t, opacity: o.o == null ? 1 : o.o, side: o.ds ? T.DoubleSide : T.FrontSide,
      map: o.map || null, flatShading: !!o.fs, depthWrite: o.dw === false ? false : true
    });
    return m;
  }
  function shade(c, k) {
    var col = new T.Color(c); col.multiplyScalar(k);
    return col.getHex();
  }
  function G(parent, x, y, z) {
    var g = new T.Group(); g.position.set(x || 0, y || 0, z || 0);
    if (parent) parent.add(g); return g;
  }
  function M(parent, geo, m, x, y, z, sx, sy, sz) {
    var mesh = new T.Mesh(geo, m);
    mesh.position.set(x || 0, y || 0, z || 0);
    if (sx != null) mesh.scale.set(sx, sy == null ? sx : sy, sz == null ? sx : sz);
    if (parent) parent.add(mesh);
    return mesh;
  }
  function rot(m, rx, ry, rz) { m.rotation.set(rx || 0, ry || 0, rz || 0); return m; }
  function sph(r, w, h) { return new T.SphereGeometry(r, w || 16, h || 12); }
  function cyl(rt, rb, h, seg, open) { return new T.CylinderGeometry(rt, rb, h, seg || 16, 1, !!open); }
  function cone(r, h, seg) { return new T.ConeGeometry(r, h, seg || 16); }
  function box(w, h, d) { return new T.BoxGeometry(w, h, d); }
  function cap(r, len, seg) { return new T.CapsuleGeometry(r, len, 4, seg || 8); }
  function tor(r, tube, seg, tubeSeg) { return new T.TorusGeometry(r, tube, tubeSeg || 8, seg || 24); }
  function oct(r) { return new T.OctahedronGeometry(r, 0); }
  function tex(w, h, draw) {
    var c = document.createElement('canvas'); c.width = w; c.height = h;
    var g = c.getContext('2d'); draw(g, w, h);
    var t = new T.CanvasTexture(c);
    if (T.SRGBColorSpace) t.colorSpace = T.SRGBColorSpace; else t.encoding = 3001;
    t.anisotropy = 4; t.needsUpdate = true; return t;
  }
  function collectMats(root) {
    var set = [], seen = new Set();
    root.traverse(function (o) {
      if (!o.material) return;
      var ms = Array.isArray(o.material) ? o.material : [o.material];
      ms.forEach(function (m) { if (m && !seen.has(m)) { seen.add(m); set.push(m); } });
    });
    return set;
  }
  function curve(parent, pts, r, m, seg, radial, closed) {
    var cv = new T.CatmullRomCurve3(pts.map(function (p) { return new T.Vector3(p[0], p[1], p[2]); }));
    var geo = new T.TubeGeometry(cv, seg || 14, r, radial || 6, !!closed);
    return M(parent, geo, m);
  }
  /* 旋转体：prof = [[r,y], ...] 自下而上；pleats>0 时做褶皱起伏；可给 phiStart/phiLen 做开襟外壳 */
  function lathe(parent, m, prof, seg, pleats, amp, sx, sy, sz, phiStart, phiLen) {
    var pts = prof.map(function (p) { return new T.Vector2(Math.max(0.0005, p[0]), p[1]); });
    var geo = new T.LatheGeometry(pts, seg || 28, phiStart || 0, phiLen || Math.PI * 2);
    if (pleats && amp) {
      var pos = geo.attributes.position;
      for (var i = 0; i < pos.count; i++) {
        var x = pos.getX(i), z = pos.getZ(i), rr = Math.sqrt(x * x + z * z);
        if (rr < 1e-4) continue;
        var ph = Math.atan2(x, z);
        var k = 1 + amp * Math.cos(ph * pleats);
        pos.setX(i, x * k); pos.setZ(i, z * k);
      }
      geo.computeVertexNormals();
    }
    var mesh = M(parent, geo, m, 0, 0, 0);
    mesh.scale.set(sx == null ? 1 : sx, sy == null ? 1 : sy, sz == null ? 1 : sz);
    return mesh;
  }
  /* 四肢：自挂点沿 -Y 垂下，rTop→(bulge)→rBot 平滑收放 */
  function limb(parent, m, L, rTop, rBot, bulge, seg, bulgeAt) {
    var n = 10, pts = [], ba = bulgeAt == null ? 0.45 : bulgeAt;
    if (bulge == null) bulge = (rTop + rBot) * 0.5;
    for (var i = 0; i <= n; i++) {
      var u = i / n, y = -L * (1 - u), r;
      if (u < ba) { var t = u / ba; r = rBot + (bulge - rBot) * Math.sin(t * Math.PI * 0.5); }
      else { var t2 = (u - ba) / (1 - ba); r = bulge + (rTop - bulge) * t2; }
      pts.push([Math.max(0.0005, r), y]);
    }
    return lathe(parent, m, pts, seg || 16);
  }
  /* 柳叶形发片/布片/羽片：自挂点沿 -Y 垂落，上窄下尖 */
  var _lockCache = {};
  function lockGeo(L, W, D) {
    var key = L + '|' + W + '|' + D;
    if (_lockCache[key]) return _lockCache[key];
    var hw = W * 0.5, g = new T.BufferGeometry();
    var rings = 9, rf = [[0.030, 0.7, 0.35], [0.070, 1.0, 0.82], [0.160, 1.05, 1.0], [0.300, 1.0, 0.95], [0.450, 0.94, 0.82], [0.590, 0.82, 0.66], [0.720, 0.66, 0.5], [0.840, 0.44, 0.33], [0.930, 0.22, 0.17], [1.0, 0.02, 0.02]];
    var verts = [], idx = [], sides = 10;
    for (var i = 0; i < rings; i++) {
      var it = rf[i], w = hw * it[1], d = D * it[2], y = -L * it[0];
      for (var s = 0; s < sides; s++) {
        var a = s / sides * Math.PI * 2;
        verts.push(Math.cos(a) * w, y, Math.sin(a) * d);
      }
    }
    for (i = 0; i < rings - 1; i++) for (var s2 = 0; s2 < sides; s2++) {
      var a0 = i * sides + s2, a1 = i * sides + (s2 + 1) % sides, b0 = a0 + sides, b1 = a1 + sides;
      idx.push(a0, b0, a1, a1, b0, b1);
    }
    g.setAttribute('position', new T.Float32BufferAttribute(verts, 3));
    g.setIndex(idx); g.computeVertexNormals();
    _lockCache[key] = g; return g;
  }
  function lock(parent, m, L, W, D, x, y, z, rx, ry, rz) {
    return rot(M(parent, lockGeo(L, W, D), m, x || 0, y || 0, z || 0), rx || 0, ry || 0, rz || 0);
  }
  /* 波带（飘带/衣带/尾带），自挂点沿 -Y 垂下 */
  function ribbonGeo(L, W, wave, phase, taper) {
    var seg = 14, g = new T.PlaneGeometry(W, L, 1, seg); g.translate(0, -L / 2, 0);
    var p = g.attributes.position, tp = taper == null ? 0.22 : taper;
    for (var i = 0; i < p.count; i++) {
      var y = p.getY(i), u = -y / L;
      var s = 1 - tp * u;
      p.setX(i, p.getX(i) * s);
      var e = Math.min(1, u * 4);
      p.setZ(i, Math.sin(u * Math.PI * 2 * (wave || 1.2) + (phase || 0)) * 0.035 * e);
    }
    g.computeVertexNormals(); return g;
  }
  function ribbon(parent, m, L, W, wave, phase, x, y, z, rx, ry, rz) {
    return rot(M(parent, ribbonGeo(L, W, wave, phase), m, x || 0, y || 0, z || 0), rx || 0, ry || 0, rz || 0);
  }

  /* ---------- 人形五官 ---------- */
  function buildEye(head, C, o, sx) {
    var g = G(head, sx * o.x, o.y, 0);
    var w = o.w, h = o.h;
    // 眼睑底影（很淡，只塑眼窝）
    M(g, sph(0.5, 16, 12), C.mSkinSh, 0, 0.002, o.z - 0.026, w * 1.10, h * 1.02, 0.028);
    // 眼白
    M(g, sph(0.5, 20, 14), C.mSclera, 0, 0, o.z, w * 0.90, h * 0.80, 0.034);
    // 虹膜外环（大，占满眼眶）→ 内环（微亮）→ 瞳孔
    M(g, sph(0.5, 20, 14), mat(o.iris, { r: 0.22 }), 0, -0.002, o.z + 0.009, w * 0.86, h * 0.92, 0.022);
    M(g, sph(0.5, 20, 14), mat(o.iris2, { r: 0.2, e: o.iris2, ei: 0.20 }), 0, -0.010, o.z + 0.013, w * 0.62, h * 0.62, 0.017);
    M(g, sph(0.5, 16, 12), mat(o.pupil, { r: 0.18 }), 0, -0.002, o.z + 0.017, w * 0.34, h * 0.48, 0.015);
    // 高光
    M(g, sph(0.5, 10, 8), mat(0xffffff, { r: 0.08, e: 0xffffff, ei: 0.7 }), -w * 0.20, h * 0.22, o.z + 0.022, w * 0.24, h * 0.26, 0.010);
    M(g, sph(0.5, 8, 6), mat(0xffffff, { r: 0.08, e: 0xffffff, ei: 0.45 }), w * 0.18, -h * 0.20, o.z + 0.022, w * 0.11, h * 0.11, 0.008);
    // 上眼线：细弧贴住眼白上缘 + 眼尾小挑
    curve(g, [[-sx * w * 0.44, h * 0.10, o.z + 0.006], [-sx * w * 0.24, h * 0.33, o.z + 0.014], [sx * w * 0.02, h * 0.40, o.z + 0.016], [sx * w * 0.46, h * 0.13, o.z + 0.010]], 0.0048, C.mLash, 14, 6);
    curve(g, [[sx * w * 0.40, h * 0.16, o.z + 0.008], [sx * w * 0.54, h * 0.24, o.z + 0.004], [sx * w * 0.64, h * 0.36, o.z]], 0.0028, C.mLash, 6, 5);
    // 眉：细、略淡、短（贴近眼，留出额头给刘海）
    var by = o.browY == null ? h * 0.66 : o.browY;
    curve(g, [[-sx * w * 0.46, by, o.z + 0.004], [-sx * w * 0.02, by + 0.005, o.z + 0.012], [sx * w * 0.52, by - 0.004, o.z + 0.002]], 0.0030, mat(o.brow || C.browC, { r: 0.5 }), 10, 5);
    return g;
  }

  function buildHumanHead(head, C) {
    var f = C.face || {};
    // 颅骨 + 下颌 + 下巴尖（鹅蛋/瓜子脸）
    M(head, sph(0.130, 32, 26), C.mSkin, 0, 0.014, 0, 0.92, 1.02, 0.96);
    M(head, sph(0.104, 26, 18), C.mSkin, 0, -0.044, 0.010, 0.86, 0.78, 0.90);
    M(head, sph(0.032, 14, 10), C.mSkin, 0, -0.094, 0.048, 1.0, 0.9, 0.9);
    // 耳
    M(head, sph(0.028, 12, 8), C.mSkin, -0.121, -0.002, -0.004, 0.40, 1.0, 0.60);
    M(head, sph(0.028, 12, 8), C.mSkin, 0.121, -0.002, -0.004, 0.40, 1.0, 0.60);
    // 鼻（小而挺）
    if (f.nose !== false) {
      M(head, sph(0.5, 12, 10), C.mSkin, 0, -0.028, 0.126, 0.030, 0.046, 0.032);
      M(head, sph(0.5, 10, 8), C.mSkinSh, 0, -0.044, 0.128, 0.022, 0.012, 0.020);
    }
    // 唇（小而柔）
    var lipW = f.lipW || 0.042;
    M(head, sph(0.5, 14, 10), C.mLip, 0, -0.068, 0.109, lipW, 0.010, 0.013);
    M(head, sph(0.5, 14, 10), C.mLip, 0, -0.075, 0.108, lipW * 0.78, 0.012, 0.014);
    if (f.mouthLine !== false) M(head, sph(0.5, 12, 6), mat(shade(C.lip || 0xb85c5c, 0.55), { r: 0.6 }), 0, -0.0715, 0.1165, lipW * 0.80, 0.0034, 0.009);
    // 眼
    var eo = Object.assign({
      x: 0.050, y: 0.004, z: 0.117, w: 0.068, h: 0.072,
      iris: 0x2f6f8c, iris2: 0x9fe4f0, pupil: 0x0c1018, brow: C.browC
    }, C.eye || {});
    var eyeL = buildEye(head, C, eo, -1), eyeR = buildEye(head, C, eo, 1);
    return { eyeL: eyeL, eyeR: eyeR };
  }

  /* ---------- 发型 ---------- */
  function hairCap(head, mH, s, rx) {
    var x = M(head, new T.SphereGeometry(0.141, 34, 22, 0, Math.PI * 2, 0, Math.PI * 0.60), mH, 0, 0.020, -0.012, s || 0.99, 1.04, 1.03);
    x.rotation.x = rx == null ? -0.18 : rx;
    return x;
  }
  /* 刘海：短而贴额，止于眉上；两侧鬓发包住太阳穴 */
  function bangsDefault(head, mH, mHi) {
    var fr = [
      [0.075, 0.068, 0.000, 0.132, 0.088, -0.50, 0.00, 0.00],
      [0.078, 0.060, 0.036, 0.130, 0.086, -0.46, 0.24, 0.10],
      [0.078, 0.060, -0.036, 0.130, 0.086, -0.46, -0.24, -0.10],
      [0.088, 0.056, 0.070, 0.122, 0.074, -0.36, 0.50, 0.24],
      [0.088, 0.056, -0.070, 0.122, 0.074, -0.36, -0.50, -0.24],
      [0.105, 0.054, 0.098, 0.108, 0.054, -0.24, 0.78, 0.36],
      [0.105, 0.054, -0.098, 0.108, 0.054, -0.24, -0.78, -0.36],
      [0.140, 0.048, 0.116, 0.072, 0.038, -0.10, 0.90, 0.12],
      [0.140, 0.048, -0.116, 0.072, 0.038, -0.10, -0.90, -0.12]
    ];
    fr.forEach(function (b, i) { lock(head, (i === 0 || i === 3 || i === 4) ? mHi : mH, b[0], b[1], 0.018, b[2], b[3], b[4], b[5], b[6], b[7]); });
  }
  function hairSide(head, mH, mHi, len, x, z) {
    [-1, 1].forEach(function (sx) {
      lock(head, mH, len, 0.050, 0.022, sx * (x || 0.118), 0.030, z || 0.036, -0.05, sx * 0.26, sx * 0.08);
      lock(head, mHi, len * 0.80, 0.038, 0.018, sx * ((x || 0.118) + 0.010), 0.006, (z || 0.036) - 0.022, -0.02, sx * 0.20, sx * 0.12);
    });
  }
  function hairBackShell(head, mH, backLen, topR, botR, phiStart, phiLen) {
    var bl = backLen == null ? 0.52 : backLen;
    var pr = topR || 0.155, br = botR || 0.05;
    var prof = [[br, -bl], [br + (pr - br) * 0.30, -bl * 0.86], [pr * 0.97, -bl * 0.55], [pr, -bl * 0.24], [pr * 0.95, 0.00], [pr * 0.82, 0.085], [0.070, 0.128]];
    return lathe(head, mH, prof, 28, 0, 0, 1, 1, 1, phiStart == null ? Math.PI * 0.38 : phiStart, phiLen == null ? Math.PI * 1.24 : phiLen);
  }

  /* 兽类发光眼：返回带 emissive 的 mesh（rig.eyes 用） */
  function beastEye(parent, x, y, z, rx, ry, rz, w, h, color, ei, matFn) {
    var m = matFn || mat(color, { r: 0.25, e: color, ei: ei == null ? 1.2 : ei });
    var e = M(parent, sph(0.5, 20, 14), m, x, y, z, w, h, w * 0.55);
    rot(e, rx, ry, rz);
    return e;
  }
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
  }/* ==========================================================================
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