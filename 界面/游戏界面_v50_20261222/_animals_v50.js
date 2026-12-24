// ===== v5.0 灵兽/动物重构（手办质感 · 商业级）：鹿/兔/牛/羊/鸡/犬/龙 7 种 —— PBR + 环境反射 + 512×2 程序化贴图 + 分层细节 + 眼白虹膜高光 =====
    var _anEnv = null;
    function anEnv(){
      if (_anEnv) return _anEnv;
      var cv = document.createElement('canvas'); cv.width = 512; cv.height = 256;
      var c = cv.getContext('2d');
      var g = c.createLinearGradient(0, 0, 0, 256);
      g.addColorStop(0, '#bcd8f2'); g.addColorStop(0.42, '#7d99b6'); g.addColorStop(0.52, '#3b4a3a'); g.addColorStop(1, '#161a14');
      c.fillStyle = g; c.fillRect(0, 0, 512, 256);
      function blob(x, y, r, col){ var rg = c.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, col); rg.addColorStop(0.55, col.replace(/[\d.]+\)$/, '0.32)')); rg.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = rg; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill(); }
      blob(110, 58, 130, 'rgba(255,246,220,1)');
      blob(360, 80, 110, 'rgba(140,190,255,0.8)');
      blob(256, 210, 150, 'rgba(255,170,110,0.32)');
      var t = new THREE.CanvasTexture(cv);
      t.mapping = THREE.EquirectangularReflectionMapping;
      if (THREE.SRGBColorSpace) t.colorSpace = THREE.SRGBColorSpace;
      _anEnv = t; return t;
    }
    var _anTex = {};
    function anTex(name, draw, w, h){
      w = w || 256; h = h || 256;
      if (_anTex[name]) return _anTex[name];
      var ss = 2, cv = document.createElement('canvas'); cv.width = w * ss; cv.height = h * ss;
      var c = cv.getContext('2d'); c.scale(ss, ss); draw(c, w, h);
      var t = new THREE.CanvasTexture(cv);
      if (THREE.SRGBColorSpace) t.colorSpace = THREE.SRGBColorSpace;
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
      _anTex[name] = t; return t;
    }
    function anRnd(seed){ var s = seed % 2147483647; if (s <= 0) s += 2147483646; return function(){ s = s * 16807 % 2147483647; return (s - 1) / 2147483646; }; }
    function anMat(col, o){ o = o || {};
      var p = { color: col, roughness: (o.r == null ? 0.78 : o.r), metalness: (o.m == null ? 0.04 : o.m) };
      if (o.map) p.map = o.map;
      if (o.e) { p.emissive = o.e; p.emissiveIntensity = (o.ei == null ? 1 : o.ei); }
      if (o.side) p.side = o.side;
      if (o.transparent) { p.transparent = true; p.opacity = (o.opacity == null ? 1 : o.opacity); p.depthWrite = false; }
      var mm = new G.MeshStandardMaterial(p);
      if (o.env !== false) { mm.envMap = anEnv(); mm.envMapIntensity = (o.envI == null ? 0.5 : o.envI); }
      return mm;
    }
    function anPut(parent, geo, mat, x, y, z, sx, sy, sz, rx, ry, rz){
      var me = new G.Mesh(geo, mat); me.position.set(x || 0, y || 0, z || 0);
      if (sx != null) me.scale.set(sx, sy == null ? sx : sy, sz == null ? sx : sz);
      if (rx) me.rotation.x = rx; if (ry) me.rotation.y = ry; if (rz) me.rotation.z = rz;
      parent.add(me); return me;
    }
    function anGrp(parent, x, y, z){ var g = new G.Group(); g.position.set(x || 0, y || 0, z || 0); parent.add(g); return g; }
    function anLathe(parent, pts, mat, x, y, z, seg, rx, ry, rz){
      var v = []; for (var i = 0; i < pts.length; i++) v.push(new G.Vector2(pts[i][0], pts[i][1]));
      var me = new G.Mesh(new G.LatheGeometry(v, seg || 20), mat);
      me.position.set(x || 0, y || 0, z || 0); if (rx) me.rotation.x = rx; if (ry) me.rotation.y = ry; if (rz) me.rotation.z = rz;
      parent.add(me); return me;
    }
    // 通用眼：眼白球 + 虹膜 + 瞳孔（可选竖瞳）+ 高光；x 正负决定左右朝向
    function anEye(parent, x, y, z, r, irisCol, o){
      o = o || {};
      var e = anGrp(parent, x, y, z);
      var sgn = x < 0 ? -1 : 1;
      e.rotation.y = (o.yaw != null ? o.yaw : 0.32 * sgn);
      var mW = anMat(0xf7f5ee, { r: 0.26 }), mI = anMat(irisCol, { r: 0.2, e: o.glow || null, ei: 0.7 }), mP = anMat(0x0a0908, { r: 0.16 }), mH = anMat(0xffffff, { r: 0.1, env: false, e: 0xffffff, ei: 0.35 });
      anPut(e, new G.SphereGeometry(r, 14, 12), mW, 0, 0, 0, 0.94, 0.88, 0.72);
      if (o.slit){
        anPut(e, new G.SphereGeometry(r * 0.80, 14, 12), mI, 0, 0, r * 0.36, 0.80, 0.86, 0.44);
        anPut(e, new G.SphereGeometry(r * 0.34, 10, 8), mP, 0, 0, r * 0.58, 0.40, 0.98, 0.42);
      } else {
        anPut(e, new G.SphereGeometry(r * 0.74, 14, 12), mI, 0, 0, r * 0.40, 0.88, 0.92, 0.48);
        anPut(e, new G.SphereGeometry(r * 0.40, 10, 8), mP, 0, 0, r * 0.63, 0.82, 0.92, 0.44);
      }
      anPut(e, new G.SphereGeometry(r * 0.20, 8, 6), mH, -r * 0.26, r * 0.26, r * 0.74);
      return e;
    }
    // 毛皮贴图：底色 + 2 层毛流短笔触 + 可选斑点（鹿）
    function anFur(name, base, lite, dark, seed, spots){
      return anTex(name, function(c, w, h){
        c.fillStyle = base; c.fillRect(0, 0, w, h);
        var rnd = anRnd(seed || 7);
        for (var i = 0; i < 2400; i++){
          var x = rnd() * w, y = rnd() * h, l = 4 + rnd() * 9, a = (rnd() - 0.5) * 0.3;
          c.strokeStyle = rnd() < 0.55 ? lite : dark; c.globalAlpha = 0.10 + rnd() * 0.18;
          c.lineWidth = 0.8 + rnd() * 1.1;
          c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(a) * l, y + Math.cos(a) * l); c.stroke();
        }
        c.globalAlpha = 1;
        if (spots){
          for (var s = 0; s < spots.length; s++){
            var sp = spots[s]; c.fillStyle = '#f4ecd8'; c.globalAlpha = 0.82;
            c.beginPath(); c.ellipse(sp[0], sp[1], sp[2], sp[2] * 0.78, 0.3, 0, Math.PI * 2); c.fill();
          }
          c.globalAlpha = 1;
        }
      }, 256, 256);
    }
    // 龙鳞贴图：叠瓦弧形鳞片 + 高光边
    function anScaleTex(){
      return anTex('an_scale', function(c, w, h){
        var g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#49a985'); g.addColorStop(0.5, '#2f8a6a'); g.addColorStop(1, '#1f6350');
        c.fillStyle = g; c.fillRect(0, 0, w, h);
        var r = 16, cols = Math.ceil(w / (r * 0.9)) + 2, rows = Math.ceil(h / (r * 0.62)) + 2;
        for (var row = rows; row >= -1; row--) for (var col = cols; col >= -1; col--){
          var x = col * r * 0.9 + (row % 2 ? r * 0.45 : 0), y = row * r * 0.62;
          var gr = c.createRadialGradient(x, y - r * 0.3, 1, x, y, r);
          gr.addColorStop(0, 'rgba(170,240,198,0.55)'); gr.addColorStop(0.55, 'rgba(46,140,108,0.25)'); gr.addColorStop(1, 'rgba(10,40,32,0.55)');
          c.fillStyle = gr; c.beginPath(); c.arc(x, y, r * 0.94, 0.12 * Math.PI, 0.88 * Math.PI); c.lineTo(x, y - r * 0.45); c.closePath(); c.fill();
          c.strokeStyle = 'rgba(8,34,26,0.5)'; c.lineWidth = 1; c.stroke();
        }
      }, 256, 256);
    }
    // 龙腹贴图：暖金腹甲横纹
    function anBellyTex(){
      return anTex('an_belly', function(c, w, h){
        var g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#f2dc9a'); g.addColorStop(0.55, '#dcc076'); g.addColorStop(1, '#b89a52');
        c.fillStyle = g; c.fillRect(0, 0, w, h);
        for (var y = 0; y < h; y += 18){
          c.fillStyle = 'rgba(255,246,214,0.35)'; c.fillRect(0, y, w, 7);
          c.fillStyle = 'rgba(108,82,32,0.45)'; c.fillRect(0, y + 12, w, 3);
        }
        c.fillStyle = 'rgba(120,90,40,0.22)'; for (var x = 0; x < w; x += 64) c.fillRect(x, 0, 3, h);
      }, 128, 256);
    }
    // 羊毛卷贴图：卷曲旋涡
    function anWoolTex(){
      return anTex('an_wool', function(c, w, h){
        c.fillStyle = '#efe9dc'; c.fillRect(0, 0, w, h);
        var rnd = anRnd(88);
        for (var i = 0; i < 520; i++){
          var x = rnd() * w, y = rnd() * h, r = 5 + rnd() * 8, a0 = rnd() * 6.28;
          c.strokeStyle = rnd() < 0.5 ? 'rgba(255,255,250,0.55)' : 'rgba(178,166,146,0.45)'; c.lineWidth = 1.2 + rnd() * 0.8;
          c.beginPath(); c.arc(x, y, r, a0, a0 + 2.4); c.stroke();
          c.beginPath(); c.arc(x + Math.cos(a0 + 3) * r * 0.4, y + Math.sin(a0 + 3) * r * 0.4, r * 0.45, a0, a0 + 3.6); c.stroke();
        }
      }, 256, 256);
    }
    // 芦花鸡羽贴图：白底 + 深色横斑
    function anHenTex(){
      return anTex('an_hen', function(c, w, h){
        c.fillStyle = '#f2ecdf'; c.fillRect(0, 0, w, h);
        var rnd = anRnd(131);
        for (var i = 0; i < 900; i++){
          var x = rnd() * w, y = rnd() * h, l = 6 + rnd() * 12;
          c.strokeStyle = rnd() < 0.62 ? 'rgba(46,42,38,0.55)' : 'rgba(150,110,70,0.35)'; c.lineWidth = 1.6 + rnd() * 1.8;
          c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + l * 0.5, y + 2, x + l, y - 1); c.stroke();
        }
        for (var k = 0; k < 120; k++){
          c.strokeStyle = 'rgba(255,255,255,0.5)'; c.lineWidth = 1;
          var x2 = rnd() * w, y2 = rnd() * h;
          c.beginPath(); c.moveTo(x2, y2); c.lineTo(x2 + 5, y2 + 7); c.stroke();
        }
      }, 256, 256);
    }
    // 角/须：CatmullRom 平滑曲线等分为多段锥形圆柱 + 端点圆帽
    function anHorn(parent, pts, r0, r1, mat){
      var out = new G.Group(); parent.add(out);
      var V = G.Vector3, v = [];
      for (var i = 0; i < pts.length; i++) v.push(new V(pts[i][0], pts[i][1], pts[i][2]));
      var curve = new G.CatmullRomCurve3(v);
      var n = Math.max(10, (pts.length - 1) * 4);
      var P = curve.getPoints(n), prev = P[0];
      anPut(out, new G.SphereGeometry(r0, 8, 6), mat, prev.x, prev.y, prev.z);
      for (var k = 1; k <= n; k++){
        var cur = P[k], d = cur.clone().sub(prev), len = d.length();
        var ra = r0 + (r1 - r0) * ((k - 1) / n), rb = r0 + (r1 - r0) * (k / n);
        var me = new G.Mesh(new G.CylinderGeometry(rb, ra, len * 1.04, 8), mat);
        me.position.copy(prev).add(cur).multiplyScalar(0.5);
        me.quaternion.setFromUnitVectors(new V(0, 1, 0), d.normalize());
        out.add(me); prev = cur;
      }
      anPut(out, new G.SphereGeometry(r1, 8, 6), mat, prev.x, prev.y, prev.z);
      return out;
    }
    function anTube(parent, pts, r, mat, seg, rad){
      var v = []; for (var i = 0; i < pts.length; i++) v.push(new G.Vector3(pts[i][0], pts[i][1], pts[i][2]));
      var curve = new G.CatmullRomCurve3(v);
      var me = new G.Mesh(new G.TubeGeometry(curve, seg || 10, r, rad || 6, false), mat);
      parent.add(me); return me;
    }

    // ---------- 1) 山鹿：梅花鹿毛皮 + 分叉鹿角 + 叶形耳 + 蹄/筒骨 ----------
    function makeDeer(){
      var root = new G.Group(); root.userData.anKind = 'deer';
      var mFur = anMat(0xffffff, { r: 0.82, map: anFur('an_deer', '#a87448', '#d8a870', '#63401f', 11,
        [[26,52,6],[60,78,5],[92,50,6],[128,86,6],[160,58,5],[196,96,6],[228,62,5],[20,128,5],[70,150,6],[120,132,5],[170,158,6],[222,138,5],[44,206,5],[104,204,6],[158,214,5],[206,200,5]]) });
      var mCream = anMat(0xf0dfc2, { r: 0.86 });
      var mHoof = anMat(0x2c231c, { r: 0.42, m: 0.08 });
      var mAntler = anMat(0xe9dcc2, { r: 0.52, envI: 0.45 });
      var mNose = anMat(0x2a1d16, { r: 0.32 });
      var mDk = anMat(0x5a3a22, { r: 0.8 });
      // 躯干（车削，自臀向胸）
      anLathe(root, [[0.02,-0.50],[0.13,-0.46],[0.21,-0.37],[0.245,-0.22],[0.25,-0.04],[0.265,0.14],[0.27,0.28],[0.235,0.38],[0.15,0.45],[0.02,0.48]], mFur, 0, 0.80, 0, 24, Math.PI / 2);
      anPut(root, new G.SphereGeometry(0.082, 12, 10), mCream, 0, 0.895, -0.472, 0.58, 1.22, 0.52, 0.52);
      // 颈
      anPut(root, new G.SphereGeometry(0.165, 16, 12), mFur, 0, 0.905, 0.33, 1.0, 0.95, 0.92);
      var neck = anGrp(root, 0, 0.925, 0.335); neck.rotation.x = -0.50;
      anLathe(neck, [[0.02,-0.02],[0.142,0.0],[0.132,0.07],[0.114,0.18],[0.100,0.29],[0.092,0.38],[0.084,0.43],[0.02,0.45]], mFur, 0, 0, 0, 20);
      anPut(neck, new G.SphereGeometry(0.10, 12, 10), mCream, 0, 0.085, 0.075, 0.74, 1.22, 0.55);
      // 头
      var head = anGrp(neck, 0, 0.455, 0); head.scale.set(1.10, 1.10, 1.10);
      anPut(head, new G.SphereGeometry(0.135, 20, 16), mFur, 0, 0.012, 0.015, 0.88, 0.94, 1.04);
      anPut(head, new G.SphereGeometry(0.088, 16, 12), mCream, 0, -0.034, 0.135, 0.80, 0.72, 1.24);
      anPut(head, new G.SphereGeometry(0.105, 12, 10), mFur, 0, 0.032, 0.095, 0.72, 0.62, 0.95);
      anPut(head, new G.SphereGeometry(0.032, 10, 8), mNose, 0, -0.030, 0.245, 1.12, 0.82, 0.86);
      anEye(head, -0.098, 0.040, 0.085, 0.043, 0x3a2414, { yaw: -0.52 });
      anEye(head, 0.098, 0.040, 0.085, 0.043, 0x3a2414, { yaw: 0.52 });
      // 耳（叶形：外毛 + 内粉）
      function ear(sx){
        var eg = anGrp(head, sx * 0.098, 0.108, -0.012);
        eg.rotation.z = -sx * 0.78; eg.rotation.x = -0.10;
        anPut(eg, new G.SphereGeometry(0.068, 12, 10), mFur, 0, 0.090, 0, 0.42, 1.30, 0.26);
        anPut(eg, new G.SphereGeometry(0.053, 10, 8), anMat(0xe8c2b0, { r: 0.78 }), 0, 0.092, 0.013, 0.40, 1.24, 0.22);
        return eg;
      }
      ear(-1); ear(1);
      // 鹿角（主干 + 两叉）
      function antler(sx){
        var ag = anGrp(head, sx * 0.052, 0.112, -0.012); ag.rotation.z = -sx * 0.30; ag.rotation.x = -0.20;
        anHorn(ag, [[0,0,0],[0,0.14,-0.03],[0.01*sx,0.28,-0.075],[0.02*sx,0.38,-0.10]], 0.018, 0.010, mAntler);
        anHorn(ag, [[0.01*sx,0.15,-0.035],[0.085*sx,0.20,-0.01],[0.12*sx,0.30,0.0]], 0.013, 0.008, mAntler);
        anHorn(ag, [[0.015*sx,0.25,-0.065],[0.075*sx,0.34,-0.075],[0.10*sx,0.44,-0.07]], 0.012, 0.007, mAntler);
        return ag;
      }
      antler(-1); antler(1);
      // 四肢（髋/肩轴；0=左前 1=右前 2=左后 3=右后，对角同相）
      var legs = [];
      var LP = [[-0.155, 0.66, 0.265], [0.155, 0.66, 0.265], [-0.155, 0.66, -0.30], [0.155, 0.66, -0.30]];
      for (var i = 0; i < 4; i++){
        var lg = anGrp(root, LP[i][0], LP[i][1], LP[i][2]);
        anPut(lg, new G.SphereGeometry(0.088, 12, 10), mFur, 0, -0.02, 0, 0.9, 1.2, 1.0);
        anPut(lg, new G.CapsuleGeometry(0.068, 0.20, 4, 10), mFur, 0, -0.145, i < 2 ? 0.005 : -0.012, 1, 1, 0.95, i < 2 ? -0.06 : 0.10);
        anPut(lg, new G.SphereGeometry(0.052, 12, 10), mFur, 0, -0.285, i < 2 ? -0.005 : -0.03);
        anPut(lg, new G.CylinderGeometry(0.032, 0.027, 0.30, 10), mDk, 0, -0.435, i < 2 ? -0.01 : -0.035);
        anPut(lg, new G.SphereGeometry(0.040, 10, 8), mFur, 0, -0.575, i < 2 ? -0.01 : -0.035);
        anPut(lg, new G.CylinderGeometry(0.044, 0.054, 0.078, 10), mHoof, 0, -0.622, i < 2 ? -0.008 : -0.033);
        legs.push(lg);
      }
      return { kind: 'deer', root: root, legs: legs, neck: neck, head: head };
    }

    // ---------- 2) 雪兔：绒毛球身 + 长耳（外毛内粉）+ 大脚掌 + 门牙 ----------
    function makeRabbit(){
      var root = new G.Group(); root.userData.anKind = 'rabbit';
      var mFur = anMat(0xffffff, { r: 0.88, map: anFur('an_rabbit', '#ece5da', '#ffffff', '#b6a896', 23) });
      var mWhite = anMat(0xfaf7f1, { r: 0.9 });
      var mPink = anMat(0xe9aeb2, { r: 0.7 });
      var mNose = anMat(0xd98892, { r: 0.42 });
      var mTooth = anMat(0xfbf6e6, { r: 0.35 });
      anLathe(root, [[0.02,-0.21],[0.14,-0.19],[0.20,-0.10],[0.205,0.0],[0.17,0.09],[0.10,0.14],[0.02,0.15]], mFur, 0, 0.225, 0.0, 22, 0.20);
      anPut(root, new G.SphereGeometry(0.105, 12, 10), mWhite, 0, 0.24, 0.145, 1, 1.15, 0.72);
      // 后腿脚掌 + 前爪
      anPut(root, new G.SphereGeometry(0.078, 14, 10), mFur, -0.092, 0.052, 0.075, 0.82, 0.58, 1.95);
      anPut(root, new G.SphereGeometry(0.078, 14, 10), mFur, 0.092, 0.052, 0.075, 0.82, 0.58, 1.95);
      anPut(root, new G.SphereGeometry(0.080, 12, 10), mFur, -0.115, 0.125, -0.02, 0.85, 0.95, 1.1);
      anPut(root, new G.SphereGeometry(0.080, 12, 10), mFur, 0.115, 0.125, -0.02, 0.85, 0.95, 1.1);
      anPut(root, new G.SphereGeometry(0.040, 10, 8), mWhite, -0.055, 0.058, 0.165, 1.0, 0.82, 1.35);
      anPut(root, new G.SphereGeometry(0.040, 10, 8), mWhite, 0.055, 0.058, 0.165, 1.0, 0.82, 1.35);
      anPut(root, new G.SphereGeometry(0.078, 14, 12), mWhite, 0, 0.215, -0.195, 1.0, 0.95, 0.95);
      // 头
      var head = anGrp(root, 0, 0.405, 0.135);
      anPut(head, new G.SphereGeometry(0.125, 20, 16), mFur, 0, 0.0, 0.0, 0.96, 0.92, 1.0);
      anPut(head, new G.SphereGeometry(0.060, 12, 10), mWhite, -0.044, -0.030, 0.082, 1.0, 0.86, 0.95);
      anPut(head, new G.SphereGeometry(0.060, 12, 10), mWhite, 0.044, -0.030, 0.082, 1.0, 0.86, 0.95);
      anPut(head, new G.SphereGeometry(0.021, 10, 8), mNose, 0, -0.016, 0.135, 1.2, 0.85, 0.8);
      anPut(head, new G.SphereGeometry(0.018, 8, 6), mTooth, -0.010, -0.060, 0.118, 0.9, 1.15, 0.55);
      anPut(head, new G.SphereGeometry(0.018, 8, 6), mTooth, 0.010, -0.060, 0.118, 0.9, 1.15, 0.55);
      anEye(head, -0.073, 0.028, 0.086, 0.046, 0x2a1810, { yaw: -0.35 });
      anEye(head, 0.073, 0.028, 0.086, 0.046, 0x2a1810, { yaw: 0.35 });
      // 长耳（耳根在头顶，随 tick 抖）
      function ear(sx){
        var eg = anGrp(head, sx * 0.050, 0.088, -0.012);
        eg.rotation.z = -sx * 0.15; eg.rotation.x = 0.06;
        anPut(eg, new G.SphereGeometry(0.070, 14, 12), mFur, 0, 0.112, 0, 0.40, 1.62, 0.24);
        anPut(eg, new G.SphereGeometry(0.052, 12, 10), mPink, 0, 0.116, 0.013, 0.40, 1.56, 0.20);
        return eg;
      }
      var eL = ear(-1), eR = ear(1);
      return { kind: 'rabbit', root: root, head: head, earL: eL, earR: eR };
    }

    // ---------- 3) 水牛：瘤牛肩峰 + 弯角 + 鼻环 + 垂皮 + 蹄 ----------
    function makeOx(){
      var root = new G.Group(); root.userData.anKind = 'ox';
      var mHide = anMat(0xffffff, { r: 0.80, map: anFur('an_ox', '#5d4838', '#8d7256', '#2e2218', 37) });
      var mBelly = anMat(0x9c8062, { r: 0.86 });
      var mHorn = anMat(0xd9cdb2, { r: 0.48, envI: 0.5 });
      var mHoof = anMat(0x2a2420, { r: 0.55, m: 0.04, envI: 0.15 });
      var mNose = anMat(0x2e231c, { r: 0.36 });
      var mGold = anMat(0xd8a83c, { r: 0.32, m: 0.75, envI: 1.0 });
      var mDk = anMat(0x3a2c20, { r: 0.82 });
      anLathe(root, [[0.02,-0.64],[0.20,-0.60],[0.33,-0.50],[0.38,-0.30],[0.40,-0.05],[0.41,0.18],[0.38,0.38],[0.32,0.50],[0.20,0.58],[0.02,0.60]], mHide, 0, 1.02, 0, 24, Math.PI / 2);
      anPut(root, new G.SphereGeometry(0.34, 16, 12), mBelly, 0, 0.895, 0.0, 0.86, 0.55, 1.62);
      anPut(root, new G.SphereGeometry(0.26, 16, 12), mHide, 0, 1.12, 0.34, 0.95, 0.88, 1.0);
      anPut(root, new G.SphereGeometry(0.095, 12, 10), mHide, 0, 1.32, 0.30, 1.1, 0.75, 1.5);
      // 四肢（0=左前 1=右前 2=左后 3=右后，对角同相）
      var legs = [];
      var LP = [[-0.215, 0.78, 0.37], [0.215, 0.78, 0.37], [-0.215, 0.78, -0.40], [0.215, 0.78, -0.40]];
      for (var i = 0; i < 4; i++){
        var lg = anGrp(root, LP[i][0], LP[i][1], LP[i][2]);
        anPut(lg, new G.SphereGeometry(0.115, 12, 10), mHide, 0, -0.015, 0, 0.92, 1.15, 1.0);
        anPut(lg, new G.CapsuleGeometry(0.098, 0.24, 4, 12), mHide, 0, -0.155, 0, 1, 1, 0.94);
        anPut(lg, new G.SphereGeometry(0.088, 12, 10), mHide, 0, -0.31, 0.008);
        anPut(lg, new G.CylinderGeometry(0.060, 0.070, 0.30, 12), mHide, 0, -0.455, 0.008);
        anPut(lg, new G.SphereGeometry(0.078, 12, 10), mHide, 0, -0.600, 0.008);
        anPut(lg, new G.CylinderGeometry(0.060, 0.100, 0.125, 12), mHoof, 0, -0.715, 0.012);
        legs.push(lg);
      }
      // 颈/垂皮
      anPut(root, new G.SphereGeometry(0.30, 16, 12), mHide, 0, 1.14, 0.60, 0.86, 0.95, 0.82);
      anPut(root, new G.SphereGeometry(0.20, 14, 12), mHide, 0, 0.985, 0.64, 0.58, 0.98, 0.52);
      // 头
      var head = anGrp(root, 0, 1.16, 0.72);
      anPut(head, new G.SphereGeometry(0.22, 20, 16), mHide, 0, 0.0, 0.02, 0.94, 0.92, 1.0);
      anPut(head, new G.SphereGeometry(0.16, 18, 14), anMat(0xc7b299, { r: 0.78 }), 0, -0.072, 0.195, 0.96, 0.86, 1.06);
      anPut(head, new G.SphereGeometry(0.060, 12, 10), mHide, 0, -0.145, 0.195, 0.9, 0.7, 1.1);
      anPut(head, new G.SphereGeometry(0.026, 10, 8), mNose, -0.060, -0.058, 0.345, 1.0, 0.9, 0.55);
      anPut(head, new G.SphereGeometry(0.026, 10, 8), mNose, 0.060, -0.058, 0.345, 1.0, 0.9, 0.55);
      anPut(head, new G.TorusGeometry(0.070, 0.014, 8, 20), mGold, 0, -0.125, 0.315, 1, 1, 1, 0.28);
      anPut(head, new G.SphereGeometry(0.030, 8, 6), mGold, 0, -0.150, 0.315, 1, 0.8, 0.8);
      anEye(head, -0.158, 0.048, 0.132, 0.052, 0x2a1a0e, { yaw: -0.50 });
      anEye(head, 0.158, 0.048, 0.132, 0.052, 0x2a1a0e, { yaw: 0.50 });
      anPut(head, new G.SphereGeometry(0.075, 10, 8), mHide, 0, 0.155, 0.075, 1.35, 0.48, 1.1);
      // 耳（垂向两侧）
      function ear(sx){
        var eg = anGrp(head, sx * 0.235, 0.045, -0.02);
        eg.rotation.z = -sx * 0.55; eg.rotation.x = -0.05;
        anPut(eg, new G.SphereGeometry(0.095, 12, 10), mHide, sx * 0.075, 0, 0, 1.25, 0.52, 0.46);
        anPut(eg, new G.SphereGeometry(0.070, 10, 8), anMat(0xd4b29c, { r: 0.74 }), sx * 0.080, 0.004, 0.022, 1.2, 0.44, 0.40);
        return eg;
      }
      ear(-1); ear(1);
      // 弯角（外展→上挑→内收）
      anHorn(head, [[-0.135,0.105,0.045],[-0.255,0.175,0.040],[-0.345,0.310,0.015],[-0.315,0.455,-0.015],[-0.215,0.520,-0.045]], 0.050, 0.016, mHorn);
      anHorn(head, [[0.135,0.105,0.045],[0.255,0.175,0.040],[0.345,0.310,0.015],[0.315,0.455,-0.015],[0.215,0.520,-0.045]], 0.050, 0.016, mHorn);
      anPut(head, new G.SphereGeometry(0.065, 10, 8), mDk, 0, 0.215, 0.02, 1.35, 0.55, 0.95);
      // 尾（绳 + 尾穗，摆动轴在根）
      var tail = anGrp(root, 0, 1.12, -0.63); tail.rotation.x = -0.32;
      anPut(tail, new G.CylinderGeometry(0.022, 0.018, 0.48, 8), mDk, 0, -0.24, 0);
      anPut(tail, new G.SphereGeometry(0.060, 10, 8), mDk, 0, -0.53, 0, 1.05, 1.85, 1.05);
      return { kind: 'ox', root: root, head: head, legs: legs, tail: tail };
    }


    // 人形两角沿用 DaoFig v4.0（旧代码里混在动物段中间，v5.0 重构时保留）
    function makeZombie(){ return DaoFig.make('zombie'); }
    function makeImmortal(){ return DaoFig.make('immortal'); }

    // ---------- 4) 绵羊：卷毛贴图 + 云朵毛团 + 深色脸/垂耳 ----------
    function makeSheep(){
      var root = new G.Group(); root.userData.anKind = 'sheep';
      var mWool = anMat(0xffffff, { r: 0.92, map: anWoolTex() });
      var mFace = anMat(0x3b332d, { r: 0.74 });
      var mSnout = anMat(0x2e2723, { r: 0.66 });
      var mLeg = anMat(0x3a332e, { r: 0.62 });
      var mHoof = anMat(0x221d19, { r: 0.55, m: 0.04, envI: 0.15 });
      anLathe(root, [[0.02,-0.42],[0.22,-0.38],[0.32,-0.26],[0.35,-0.08],[0.36,0.08],[0.33,0.24],[0.24,0.36],[0.10,0.42],[0.02,0.43]], mWool, 0, 0.78, 0, 24, Math.PI / 2);
      // 云朵毛团（确定性摆放，形成蓬松轮廓）
      var rnd = anRnd(2026);
      var puffs = [[0,0.93,-0.34,0.17],[0,0.96,-0.16,0.16],[0,0.97,0.02,0.17],[0,0.95,0.20,0.16],[0,0.90,0.34,0.15],[-0.18,0.90,-0.26,0.15],[0.18,0.90,-0.26,0.15],[-0.20,0.91,-0.06,0.16],[0.20,0.91,-0.06,0.16],[-0.20,0.90,0.14,0.15],[0.20,0.90,0.14,0.15],[-0.16,0.86,0.30,0.14],[0.16,0.86,0.30,0.14]];
      for (var i = 0; i < puffs.length; i++){
        anPut(root, new G.SphereGeometry(puffs[i][3] * (0.94 + rnd() * 0.14), 12, 10), mWool, puffs[i][0], puffs[i][1], puffs[i][2], 1.05 + rnd() * 0.12, 0.92, 1.0, rnd() * 0.6, rnd() * 1.2, 0);
      }
      anPut(root, new G.SphereGeometry(0.085, 12, 10), mWool, 0, 0.875, -0.435, 1.05, 1.0, 0.9);
      // 四肢（0=左前 1=右前 2=左后 3=右后）
      var legs = [];
      var LP = [[-0.165, 0.54, 0.225], [0.165, 0.54, 0.225], [-0.165, 0.54, -0.225], [0.165, 0.54, -0.225]];
      for (var j = 0; j < 4; j++){
        var lg = anGrp(root, LP[j][0], LP[j][1], LP[j][2]);
        anPut(lg, new G.SphereGeometry(0.095, 12, 10), mWool, 0, -0.005, 0, 0.95, 0.95, 0.98);
        anPut(lg, new G.CylinderGeometry(0.044, 0.050, 0.34, 12), mLeg, 0, -0.255, 0);
        anPut(lg, new G.SphereGeometry(0.056, 10, 8), mLeg, 0, -0.414, 0.005);
        anPut(lg, new G.CylinderGeometry(0.040, 0.064, 0.080, 12), mHoof, 0, -0.470, 0.008);
        legs.push(lg);
      }
      // 头
      var head = anGrp(root, 0, 0.955, 0.415);
      anPut(head, new G.SphereGeometry(0.142, 20, 16), mFace, 0, -0.015, 0.02, 0.88, 1.0, 1.16);
      anPut(head, new G.SphereGeometry(0.100, 14, 12), mSnout, 0, -0.078, 0.145, 0.74, 0.62, 0.82);
      anPut(head, new G.SphereGeometry(0.018, 8, 6), mHoof, -0.032, -0.075, 0.222, 1.1, 0.8, 0.5);
      anPut(head, new G.SphereGeometry(0.018, 8, 6), mHoof, 0.032, -0.075, 0.222, 1.1, 0.8, 0.5);
      // 羊毛帽（顶 + 两侧）
      anPut(head, new G.SphereGeometry(0.135, 14, 12), mWool, 0, 0.095, -0.032, 1.04, 0.82, 1.00);
      anPut(head, new G.SphereGeometry(0.090, 12, 10), mWool, -0.078, 0.128, 0.015, 1.0, 0.86, 1.0);
      anPut(head, new G.SphereGeometry(0.090, 12, 10), mWool, 0.078, 0.128, 0.015, 1.0, 0.86, 1.0);
      anPut(head, new G.SphereGeometry(0.078, 12, 10), mWool, 0, 0.075, 0.105, 1.0, 0.72, 0.9);
      anEye(head, -0.084, 0.012, 0.108, 0.037, 0x9a7a34, { yaw: -0.42 });
      anEye(head, 0.084, 0.012, 0.108, 0.037, 0x9a7a34, { yaw: 0.42 });
      // 垂耳
      function ear(sx){
        var eg = anGrp(head, sx * 0.155, 0.010, -0.005);
        eg.rotation.z = -sx * 0.78; eg.rotation.x = -0.06;
        anPut(eg, new G.SphereGeometry(0.072, 12, 10), mFace, sx * 0.075, -0.005, 0, 1.42, 0.44, 0.62);
        anPut(eg, new G.SphereGeometry(0.052, 10, 8), anMat(0xc59a8a, { r: 0.74 }), sx * 0.078, -0.002, 0.022, 1.36, 0.36, 0.52);
        return eg;
      }
      ear(-1); ear(1);
      return { kind: 'sheep', root: root, head: head, legs: legs };
    }

    // ---------- 5) 芦花鸡：羽纹贴图 + 红冠/肉垂 + 墨绿尾羽 + 三趾 ----------
    function makeChicken(){
      var root = new G.Group(); root.userData.anKind = 'chicken';
      var mFea = anMat(0xffffff, { r: 0.84, map: anHenTex() });
      var mDark = anMat(0x1d2a25, { r: 0.38, m: 0.32, envI: 0.9 });
      var mRed = anMat(0xd2342a, { r: 0.45, e: 0x501008, ei: 0.22 });
      var mBeak = anMat(0xe6a232, { r: 0.4, envI: 0.6 });
      var mLeg = anMat(0xe0a22e, { r: 0.45 });
      anLathe(root, [[0.02,-0.20],[0.10,-0.18],[0.155,-0.10],[0.165,0.0],[0.14,0.10],[0.09,0.165],[0.045,0.195],[0.02,0.20]], mFea, 0, 0.29, 0.02, 20, -0.42);
      anPut(root, new G.SphereGeometry(0.115, 14, 12), anMat(0xf7f2e6, { r: 0.86 }), 0, 0.30, 0.11, 0.86, 1.0, 0.7, -0.42);
      // 脖颈
      anPut(root, new G.CylinderGeometry(0.052, 0.070, 0.13, 12), mFea, 0, 0.405, 0.105, 1, 1, 0.95, -0.3);
      // 尾羽（墨绿扇）
      for (var i = 0; i < 5; i++){
        var a = (i - 2) * 0.26;
        anPut(root, new G.SphereGeometry(0.075, 10, 8), mDark, Math.sin(a) * 0.10, 0.415 + Math.cos(a) * 0.02, -0.175 - Math.abs(i - 2) * 0.006, 0.32, 1.55 - Math.abs(i - 2) * 0.1, 0.22, -0.95 - Math.abs(i - 2) * 0.12, 0, a * 0.9);
      }
      // 翅（肩轴 group）
      function wing(sx){
        var wg = anGrp(root, sx * 0.142, 0.335, 0.015);
        wg.rotation.z = sx * 0.30;
        anPut(wg, new G.SphereGeometry(0.095, 12, 10), mFea, sx * 0.012, -0.045, -0.035, 0.30, 0.82, 1.35, 0.28, sx * 0.10, 0);
        anPut(wg, new G.SphereGeometry(0.070, 10, 8), anMat(0x6a6058, { r: 0.78 }), sx * 0.020, -0.060, -0.085, 0.26, 0.72, 1.35, 0.42, sx * 0.12, 0);
        anPut(wg, new G.ConeGeometry(0.034, 0.115, 8), mDark, sx * 0.022, -0.078, -0.122, 0.5, 1, 0.42, 1.85, 0, 0);
        return wg;
      }
      var wL = wing(-1), wR = wing(1);
      // 头
      var head = anGrp(root, 0, 0.475, 0.145);
      anPut(head, new G.SphereGeometry(0.076, 18, 14), mFea, 0, 0.0, 0.0, 0.94, 0.95, 1.0);
      // 冠（三瓣）
      anPut(head, new G.SphereGeometry(0.030, 10, 8), mRed, 0, 0.074, -0.032, 0.85, 1.1, 1.3);
      anPut(head, new G.SphereGeometry(0.036, 10, 8), mRed, 0, 0.084, 0.006, 0.85, 1.15, 1.35);
      anPut(head, new G.SphereGeometry(0.026, 10, 8), mRed, 0, 0.070, 0.042, 0.85, 1.0, 1.25);
      // 肉垂
      anPut(head, new G.SphereGeometry(0.021, 8, 6), mRed, -0.016, -0.070, 0.055, 0.9, 1.35, 0.8);
      anPut(head, new G.SphereGeometry(0.021, 8, 6), mRed, 0.016, -0.070, 0.055, 0.9, 1.35, 0.8);
      // 喙（上/下）
      anPut(head, new G.ConeGeometry(0.030, 0.085, 10), mBeak, 0, -0.008, 0.098, 1, 0.9, 0.72, Math.PI / 2);
      anPut(head, new G.ConeGeometry(0.022, 0.060, 8), anMat(0xc98a22, { r: 0.5 }), 0, -0.030, 0.086, 1, 0.7, 0.6, Math.PI / 2);
      anEye(head, -0.057, 0.020, 0.042, 0.027, 0x2a1c0e, { yaw: -0.62 });
      anEye(head, 0.057, 0.020, 0.042, 0.027, 0x2a1c0e, { yaw: 0.62 });
      // 腿（髋轴）+ 三趾 + 后趾
      function leg(sx){
        var lg = anGrp(root, sx * 0.055, 0.155, 0.025);
        anPut(lg, new G.CylinderGeometry(0.012, 0.014, 0.115, 8), mLeg, 0, -0.062, 0.004);
        anPut(lg, new G.SphereGeometry(0.017, 8, 6), mLeg, 0, -0.120, 0.004);
        anPut(lg, new G.CylinderGeometry(0.009, 0.011, 0.075, 8), mLeg, 0, -0.138, 0.032, 1, 1, 1, 1.35, 0, 0);
        anPut(lg, new G.CylinderGeometry(0.008, 0.010, 0.060, 8), mLeg, sx * 0.028, -0.138, 0.022, 1, 1, 1, 1.35, sx * 0.55, 0);
        anPut(lg, new G.CylinderGeometry(0.008, 0.010, 0.060, 8), mLeg, -sx * 0.028, -0.138, 0.022, 1, 1, 1, 1.35, -sx * 0.55, 0);
        anPut(lg, new G.CylinderGeometry(0.007, 0.009, 0.048, 8), mLeg, 0, -0.134, -0.020, 1, 1, 1, -1.35, 0, 0);
        return lg;
      }
      var legL = leg(-1), legR = leg(1);
      return { kind: 'chicken', root: root, head: head, wL: wL, wR: wR, legL: legL, legR: legR };
    }

    // ---------- 6) 柴犬/土狗：赤毛+白胸白袜+立耳+卷尾 ----------
    function makeDog(){
      var root = new G.Group(); root.userData.anKind = 'dog';
      var mFur = anMat(0xffffff, { r: 0.84, map: anFur('an_dog', '#c98f52', '#f0d3a4', '#7a4f26', 51) });
      var mCream = anMat(0xf4e3c4, { r: 0.86 });
      var mPink = anMat(0xd99a8e, { r: 0.6 });
      var mBlack = anMat(0x1c1814, { r: 0.22, envI: 0.8 });
      var mDk = anMat(0x6a4526, { r: 0.82 });
      anLathe(root, [[0.02,-0.36],[0.13,-0.33],[0.185,-0.24],[0.20,-0.10],[0.205,0.04],[0.215,0.16],[0.20,0.27],[0.15,0.35],[0.06,0.38],[0.02,0.39]], mFur, 0, 0.50, 0, 24, Math.PI / 2);
      anPut(root, new G.SphereGeometry(0.20, 16, 12), mCream, 0, 0.455, 0.265, 0.74, 0.96, 0.74);
      anPut(root, new G.SphereGeometry(0.15, 16, 12), mFur, 0, 0.615, 0.345, 0.95, 0.95, 0.95);
      // 四肢（0=左前 1=右前 2=左后 3=右后）
      var legs = [];
      var LP = [[-0.115, 0.38, 0.245], [0.115, 0.38, 0.245], [-0.115, 0.38, -0.25], [0.115, 0.38, -0.25]];
      for (var i = 0; i < 4; i++){
        var lg = anGrp(root, LP[i][0], LP[i][1], LP[i][2]);
        anPut(lg, new G.SphereGeometry(0.070, 12, 10), mFur, 0, -0.005, 0, 0.95, 1.15, 1.0);
        anPut(lg, new G.CapsuleGeometry(0.056, 0.13, 4, 10), mFur, 0, -0.095, 0, 1, 1, 0.96);
        anPut(lg, new G.SphereGeometry(0.050, 12, 10), mFur, 0, -0.185, 0.008);
        anPut(lg, new G.CylinderGeometry(0.036, 0.042, 0.155, 10), mCream, 0, -0.268, 0.008);
        anPut(lg, new G.SphereGeometry(0.055, 14, 10), mCream, 0, -0.352, 0.036, 0.94, 0.56, 1.28);
        legs.push(lg);
      }
      // 卷尾（根轴 group，tick 摆 rotation.z）
      var tail = anGrp(root, 0, 0.655, -0.335); tail.rotation.x = -0.45;
      anTube(tail, [[0,-0.02,0],[0,0.05,-0.09],[0,0.17,-0.14],[0,0.29,-0.08],[0,0.325,0.04]], 0.040, mFur, 12, 8);
      anPut(tail, new G.SphereGeometry(0.046, 10, 8), mCream, 0, 0.325, 0.045);
      // 头
      var head = anGrp(root, 0, 0.695, 0.415);
      anPut(head, new G.SphereGeometry(0.135, 20, 16), mFur, 0, 0.01, 0.0, 0.98, 0.95, 1.0);
      anPut(head, new G.SphereGeometry(0.072, 12, 10), mCream, -0.060, -0.028, 0.060, 1.0, 0.95, 1.0);
      anPut(head, new G.SphereGeometry(0.072, 12, 10), mCream, 0.060, -0.028, 0.060, 1.0, 0.95, 1.0);
      anPut(head, new G.SphereGeometry(0.086, 16, 12), mCream, 0, -0.024, 0.132, 0.74, 0.64, 1.18);
      anPut(head, new G.SphereGeometry(0.080, 14, 12), mFur, 0, 0.030, 0.095, 0.64, 0.54, 1.15);
      anPut(head, new G.SphereGeometry(0.035, 12, 10), mBlack, 0, -0.006, 0.216, 1.12, 0.85, 0.88);
      anPut(head, new G.SphereGeometry(0.024, 8, 6), mPink, 0, -0.050, 0.160, 1.0, 0.48, 1.15);
      anEye(head, -0.072, 0.045, 0.100, 0.038, 0x3a2412, { yaw: -0.32 });
      anEye(head, 0.072, 0.045, 0.100, 0.038, 0x3a2412, { yaw: 0.32 });
      anPut(head, new G.SphereGeometry(0.020, 8, 6), mCream, -0.064, 0.096, 0.102, 1.2, 0.8, 0.5);
      anPut(head, new G.SphereGeometry(0.020, 8, 6), mCream, 0.064, 0.096, 0.102, 1.2, 0.8, 0.5);
      // 立耳（尖三角锥 + 内粉）
      function ear(sx){
        var eg = anGrp(head, sx * 0.095, 0.118, -0.012);
        eg.rotation.z = -sx * 0.20; eg.rotation.x = -0.06;
        anPut(eg, new G.ConeGeometry(0.074, 0.175, 12), mFur, 0, 0.072, 0, 1.0, 1.0, 0.48);
        anPut(eg, new G.ConeGeometry(0.048, 0.125, 10), mPink, 0, 0.058, 0.026, 1.0, 1.0, 0.42);
        return eg;
      }
      ear(-1); ear(1);
      return { kind: 'dog', root: root, head: head, legs: legs, tail: tail };
    }

    // ---------- 7) 青龙：7 段鳞身 + 金腹甲 + 背鳍 + 鹿角 + 长须 + 爪 ----------
    function makeDragon(){
      var root = new G.Group(); root.userData.anKind = 'dragon';
      var mScale = anMat(0xffffff, { r: 0.46, m: 0.18, envI: 0.75, map: anScaleTex() });
      var mScaleDk = anMat(0x256b58, { r: 0.44, m: 0.22, envI: 0.7 });
      var mBelly = anMat(0xffffff, { r: 0.5, envI: 0.55, map: anBellyTex() });
      var mFin = anMat(0x1d6b58, { r: 0.42, e: 0x124d40, ei: 0.3, side: G.DoubleSide });
      var mHorn = anMat(0xe8d8b0, { r: 0.46, envI: 0.5 });
      var mMane = anMat(0x3aa882, { r: 0.5, e: 0x1a6b56, ei: 0.3 });
      var mIvory = anMat(0xf2ead2, { r: 0.34 });
      var mNose = anMat(0x143c32, { r: 0.3 });
      var segs = [];
      for (var i = 0; i < 7; i++){
        var sg = anGrp(root, 0, 2.2, -i * 0.62); var r = 0.35 - i * 0.021;
        var zs = 1.62;
        anPut(sg, new G.SphereGeometry(r, 18, 14), mScale, 0, 0, 0, 1.0, 0.92, zs);
        anPut(sg, new G.SphereGeometry(r * 0.80, 16, 12), mBelly, 0, -r * 0.56, 0, 0.78, 0.46, zs * 0.92);
        anPut(sg, new G.ConeGeometry(r * 0.28, r * 0.98, 6), mFin, 0, r * 0.90, -0.04, 0.32, 1.0, 1.0, -0.45);
        if (i >= 1 && i <= 4){
          anPut(sg, new G.ConeGeometry(r * 0.20, r * 0.52, 6), mFin, -r * 0.86, 0.0, 0.0, 1.0, 1.0, 0.36, 0, 0, 1.25);
          anPut(sg, new G.ConeGeometry(r * 0.20, r * 0.52, 6), mFin, r * 0.86, 0.0, 0.0, 1.0, 1.0, 0.36, 0, 0, -1.25);
        }
        segs.push(sg);
      }
      // 颈后鬃毛（第一段后侧一圈）
      for (var k = 0; k < 9; k++){
        var a = (k - 4) * 0.36;
        anPut(segs[0], new G.ConeGeometry(0.095, 0.46, 8), mMane, Math.sin(a) * 0.30, Math.cos(a) * 0.27 - 0.02, -0.34, 0.60, 1, 0.60, -1.28, 0, -a * 0.9);
      }
      // 爪（第 3、5 段下）
      function claw(sg, sx, zoff){
        var cg = anGrp(sg, sx * 0.27, -0.20, zoff);
        cg.rotation.z = sx * 0.95;
        anPut(cg, new G.CylinderGeometry(0.062, 0.074, 0.19, 10), mScaleDk, 0, -0.055, 0.02, 1, 1, 0.92, 0.35);
        anPut(cg, new G.SphereGeometry(0.074, 12, 10), mScaleDk, 0, -0.155, 0.055);
        for (var t = -1; t <= 1; t++) anPut(cg, new G.ConeGeometry(0.028, 0.15, 8), mIvory, t * 0.056, -0.225, 0.085 + Math.abs(t) * -0.02, 1, 1, 0.8, 2.0, t * 0.45, 0);
        return cg;
      }
      claw(segs[2], -1, 0.10); claw(segs[2], 1, 0.10);
      claw(segs[4], -1, 0.0); claw(segs[4], 1, 0.0);
      // 尾鳍
      var tf = anGrp(segs[6], 0, 0.02, -0.32);
      for (var f = -2; f <= 2; f++){
        anPut(tf, new G.ConeGeometry(0.085, 0.46, 8), mFin, f * 0.07, f * 0.05, -0.12 - (2 - Math.abs(f)) * 0.04, 0.5, 1.0, 1.0, -2.15, 0, f * 0.42);
      }
      // 头
      var head = anGrp(segs[0], 0, 0.05, 0.42); head.scale.set(1.2, 1.2, 1.2);
      anPut(head, new G.SphereGeometry(0.26, 20, 16), mScale, 0, 0.02, 0.0, 0.95, 0.86, 1.0);
      anPut(head, new G.SphereGeometry(0.20, 18, 14), mScale, 0, -0.015, 0.255, 0.78, 0.62, 1.45);
      anPut(head, new G.SphereGeometry(0.18, 16, 12), mBelly, 0, -0.092, 0.295, 0.66, 0.32, 1.18);
      anPut(head, new G.SphereGeometry(0.028, 10, 8), mNose, -0.072, 0.022, 0.525, 1.0, 0.82, 0.6);
      anPut(head, new G.SphereGeometry(0.028, 10, 8), mNose, 0.072, 0.022, 0.525, 1.0, 0.82, 0.6);
      // 眉骨
      anPut(head, new G.SphereGeometry(0.105, 12, 10), mScaleDk, -0.150, 0.142, 0.130, 1.15, 0.42, 1.05, 0.12, 0, 0.34);
      anPut(head, new G.SphereGeometry(0.105, 12, 10), mScaleDk, 0.150, 0.142, 0.130, 1.15, 0.42, 1.05, 0.12, 0, -0.34);
      anEye(head, -0.185, 0.060, 0.185, 0.072, 0xffc23a, { slit: true, glow: 0xff9a18, yaw: -0.52 });
      anEye(head, 0.185, 0.060, 0.185, 0.072, 0xffc23a, { slit: true, glow: 0xff9a18, yaw: 0.52 });
      // 鹿角
      anHorn(head, [[-0.115,0.185,-0.02],[-0.205,0.345,-0.14],[-0.185,0.505,-0.30],[-0.105,0.585,-0.44]], 0.048, 0.016, mHorn);
      anHorn(head, [[0.115,0.185,-0.02],[0.205,0.345,-0.14],[0.185,0.505,-0.30],[0.105,0.585,-0.44]], 0.048, 0.016, mHorn);
      anHorn(head, [[-0.185,0.36,-0.17],[-0.27,0.46,-0.12],[-0.30,0.56,-0.06]], 0.028, 0.010, mHorn);
      anHorn(head, [[0.185,0.36,-0.17],[0.27,0.46,-0.12],[0.30,0.56,-0.06]], 0.028, 0.010, mHorn);
      // 长须（Tube 曲线）
      anTube(head, [[-0.118,-0.045,0.42],[-0.27,0.005,0.53],[-0.42,-0.035,0.50],[-0.53,-0.16,0.37],[-0.58,-0.31,0.20]], 0.017, mHorn, 16, 6);
      anTube(head, [[0.118,-0.045,0.42],[0.27,0.005,0.53],[0.42,-0.035,0.50],[0.53,-0.16,0.37],[0.58,-0.31,0.20]], 0.017, mHorn, 16, 6);
      // 牙
      anPut(head, new G.ConeGeometry(0.020, 0.075, 8), mIvory, -0.070, -0.085, 0.455, 1, 1, 0.8, Math.PI);
      anPut(head, new G.ConeGeometry(0.020, 0.075, 8), mIvory, 0.070, -0.085, 0.455, 1, 1, 0.8, Math.PI);
      anPut(head, new G.ConeGeometry(0.016, 0.060, 8), mIvory, -0.098, -0.082, 0.395, 1, 1, 0.8, Math.PI);
      anPut(head, new G.ConeGeometry(0.016, 0.060, 8), mIvory, 0.098, -0.082, 0.395, 1, 1, 0.8, Math.PI);
      // 颊鬃
      anPut(head, new G.ConeGeometry(0.085, 0.36, 8), mMane, -0.20, 0.02, -0.14, 0.55, 1, 0.55, -1.85, 0, 0.55);
      anPut(head, new G.ConeGeometry(0.085, 0.36, 8), mMane, 0.20, 0.02, -0.14, 0.55, 1, 0.55, -1.85, 0, -0.55);
      anPut(head, new G.ConeGeometry(0.075, 0.32, 8), mMane, 0, 0.14, -0.17, 0.55, 1, 0.55, -1.95, 0, 0);
      return { kind: 'dragon', root: root, segs: segs, head: head };
    }