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
