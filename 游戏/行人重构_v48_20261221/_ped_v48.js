// ===== v4.8 行人重构：手办质感 · 商业级行人（成人比例 · 五官清楚 · 程序化贴图 2× 超采样 · PBR + envMap · 按材质合批）=====
    // 接口与 v2.9 完全一致：person(parent, top, bottom, opt) → Group；g.userData.walk = {legs:[L,R], arms:[L,R], head}
    // 旧版（18 件低模）：圆柱躯干 + 半球发 + 贴片眼。新版（手办质感）：
    //   躯干 Lathe 轮廓（肩/胸/腰/胯）× z 压扁；圆领滚边/立领/门襟/纽扣/腰带/扣环/百褶裙（10 褶贴图）/衣摆；
    //   头：头颅 + 下颌 + 耳 + 鼻梁鼻头 + 眼白 + 虹膜贴图（瞳孔/放射纹/高光）+ 上睑线 + 眉 + 上下唇；
    //   发：顶盖 + 后脑 + 鬓角 + 刘海鲜（女：空气刘海/斜分长刘海/齐刘海 + 马尾/盘发/长直发；男：侧分碎发/短碎）；
    //   臂：肩头 + 短袖（或长袖衬衫）+ 前臂 + 掌/指/拇指；腿：西裤（男）/ 小腿+短袜（女裙装），鞋面 + 鞋底。
    // 材质：皮肤/发丝/织物/百褶/皮革/虹膜 程序化贴图（画布 512，2× 超采样，anisotropy 8，sRGB），全部挂 envMap（0.30–0.70）。
    var P_SKIN = [0xe7b896, 0xdaa681, 0xebbe9a, 0xd19b73];
    var P_HAIR = [0x241c16, 0x33251c, 0x1b1917, 0x3f342a, 0x4a3a2c];
    var _pedEnv = null, _pedTx = {}, _pedMat = {};
    function pedShade(c, k){ var col = new G.Color(c); col.multiplyScalar(k); return col.getHex(); }
    function pedEnvTex(){
      if (_pedEnv) return _pedEnv;
      var cv = document.createElement('canvas'); cv.width = 256; cv.height = 128;
      var c = cv.getContext('2d');
      var g = c.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#cfe0f2'); g.addColorStop(0.46, '#5a6b80'); g.addColorStop(0.56, '#2a313c'); g.addColorStop(1, '#12161c');
      c.fillStyle = g; c.fillRect(0, 0, 256, 128);
      function blob(x, y, r, col){ var rg = c.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, col); rg.addColorStop(0.55, col.replace(/[\d.]+\)$/, '0.30)')); rg.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = rg; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
      blob(60, 30, 62, 'rgba(255,242,220,1)');
      blob(196, 42, 52, 'rgba(150,190,255,0.8)');
      blob(128, 108, 70, 'rgba(255,170,110,0.35)');
      var t = new G.CanvasTexture(cv); t.mapping = G.EquirectangularReflectionMapping;
      if (G.SRGBColorSpace) t.colorSpace = G.SRGBColorSpace;
      _pedEnv = t; return t;
    }
    function pedTex(name, w, h, draw){
      if (_pedTx[name]) return _pedTx[name];
      var ss = 2; var cv = document.createElement('canvas'); cv.width = w * ss; cv.height = h * ss;
      var cx = cv.getContext('2d'); cx.scale(ss, ss); draw(cx, w, h);
      var t = new G.CanvasTexture(cv);
      if (G.SRGBColorSpace) t.colorSpace = G.SRGBColorSpace;
      t.wrapS = t.wrapT = G.RepeatWrapping; t.anisotropy = 8;
      _pedTx[name] = t; return t;
    }
    function pedTexInit(){
      if (_pedTx.cloth) return;
      // 织物经纬纹（低对比可平铺）
      pedTex('cloth', 256, 256, function(c, w, h){
        c.fillStyle = '#f1f1f1'; c.fillRect(0, 0, w, h);
        var x, y, i;
        for (y = 0; y < h; y += 4){ c.strokeStyle = 'rgba(0,0,0,0.032)'; c.lineWidth = 0.8; c.beginPath(); c.moveTo(0, y + 0.5); c.lineTo(w, y + 0.5); c.stroke(); }
        for (x = 0; x < w; x += 4){ c.strokeStyle = 'rgba(255,255,255,0.05)'; c.lineWidth = 0.8; c.beginPath(); c.moveTo(x + 0.5, 0); c.lineTo(x + 0.5, h); c.stroke(); }
        for (i = 0; i < 900; i++){ c.fillStyle = (i % 2 ? 'rgba(0,0,0,' : 'rgba(255,255,255,') + (0.03 + (i % 5) * 0.008) + ')'; c.fillRect(Math.random() * w, Math.random() * h, 1.2, 1.2); }
      });
      // 百褶裙：环向 10 道褶（余弦明暗，仅纵向，不叠横纹）
      pedTex('pleat', 256, 256, function(c, w, h){
        var x;
        for (x = 0; x < w; x++){
          var k = 0.5 + 0.5 * Math.cos(x / w * Math.PI * 2 * 10);
          var sh = Math.round(186 + 58 * k);
          c.fillStyle = 'rgb(' + sh + ',' + sh + ',' + sh + ')';
          c.fillRect(x, 0, 1, h);
        }
        for (var i = 0; i < 300; i++){ c.fillStyle = 'rgba(0,0,0,0.03)'; c.fillRect(Math.random() * w, Math.random() * h, 1, 3); }
      });
      // 发丝：纵向弯曲丝线（暗线 + 亮线）
      pedTex('hair', 256, 256, function(c, w, h){
        c.fillStyle = '#e8e8e8'; c.fillRect(0, 0, w, h);
        for (var i = 0; i < 300; i++){
          var x = Math.random() * w, len = 40 + Math.random() * 190, y0 = Math.random() * h;
          c.strokeStyle = (i % 3 === 0) ? 'rgba(255,255,255,0.22)' : 'rgba(0,0,0,' + (0.05 + Math.random() * 0.10) + ')';
          c.lineWidth = 0.7 + Math.random() * 1.1;
          c.beginPath(); c.moveTo(x, y0);
          c.bezierCurveTo(x + (Math.random() - 0.5) * 8, y0 + len * 0.4, x + (Math.random() - 0.5) * 10, y0 + len * 0.7, x + (Math.random() - 0.5) * 12, y0 + len);
          c.stroke();
        }
      });
      // 皮肤：极细毛孔噪点（近白，靠材质色着色）
      pedTex('skin', 256, 256, function(c, w, h){
        c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h);
        for (var i = 0; i < 1500; i++){
          c.fillStyle = (i % 2 ? 'rgba(190,130,100,' : 'rgba(255,238,225,') + (0.012 + (i % 4) * 0.006) + ')';
          c.beginPath(); c.arc(Math.random() * w, Math.random() * h, 0.6 + Math.random() * 0.9, 0, 7); c.fill();
        }
      });
      // 皮革：粒面压纹
      pedTex('leather', 256, 256, function(c, w, h){
        c.fillStyle = '#ececec'; c.fillRect(0, 0, w, h);
        for (var i = 0; i < 560; i++){
          var x = Math.random() * w, y = Math.random() * h, r = 2 + Math.random() * 4;
          c.strokeStyle = 'rgba(0,0,0,' + (0.04 + Math.random() * 0.06) + ')'; c.lineWidth = 1;
          c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke();
        }
      });
      // 虹膜：外圈暗环 + 虹膜色 + 放射纹 + 瞳孔 + 左上主高光 + 右下反光
      function iris(name, base, ring){
        pedTex(name, 64, 64, function(c, w, h){
          var cx = w / 2, cy = h / 2, R = w / 2;
          var g = c.createRadialGradient(cx, cy, R * 0.2, cx, cy, R);
          g.addColorStop(0, base); g.addColorStop(0.55, base); g.addColorStop(0.82, ring); g.addColorStop(1, '#140d09');
          c.fillStyle = g; c.beginPath(); c.arc(cx, cy, R, 0, 7); c.fill();
          for (var i = 0; i < 28; i++){
            var a = i / 28 * Math.PI * 2;
            c.strokeStyle = 'rgba(255,230,200,0.16)'; c.lineWidth = 0.8;
            c.beginPath(); c.moveTo(cx + Math.cos(a) * R * 0.42, cy + Math.sin(a) * R * 0.42); c.lineTo(cx + Math.cos(a) * R * 0.86, cy + Math.sin(a) * R * 0.86); c.stroke();
          }
          c.fillStyle = '#0d0a08'; c.beginPath(); c.arc(cx, cy, R * 0.40, 0, 7); c.fill();
          c.fillStyle = 'rgba(255,255,255,0.95)'; c.beginPath(); c.arc(cx - R * 0.26, cy - R * 0.28, R * 0.15, 0, 7); c.fill();
          c.fillStyle = 'rgba(255,255,255,0.55)'; c.beginPath(); c.arc(cx + R * 0.24, cy + R * 0.26, R * 0.07, 0, 7); c.fill();
        });
      }
      iris('iris0', '#7a4a26', '#3c2413'); iris('iris1', '#3f2c1f', '#1d140e');
    }
    // 材质分级（PBR）：织物 rough 0.80–0.84 / 皮革 0.42 / 发 0.40 / 皮肤 0.58 / 眼白 0.26 / 虹膜 0.16 / 唇 0.46
    function pedMat(key, c, o){
      var hit = _pedMat[key]; if (hit) return hit;
      o = o || {};
      var m = new G.MeshStandardMaterial({ color: c, roughness: o.r == null ? 0.78 : o.r, metalness: o.m == null ? 0.03 : o.m });
      if (o.map) m.map = o.map;
      m.envMap = pedEnvTex(); m.envMapIntensity = o.envI == null ? 0.45 : o.envI;
      _pedMat[key] = m; return m;
    }
    // 头部椭球面 z（贴五官/发丝用）：头颅 r=0.105，scale(0.94,1.06,0.98)
    function pedFaceZ(x, y){
      var q = 1 - (x / 0.0987) * (x / 0.0987) - (y / 0.1113) * (y / 0.1113);
      return 0.1029 * Math.sqrt(q > 0.03 ? q : 0.03);
    }
    function person(parent, top, bottom, opt){
      opt = opt || {};
      pedTexInit();
      var g = new G.Group();
      var seed = opt.seed || 0;
      var skinC = opt.skin || P_SKIN[seed % P_SKIN.length];
      var hairC = opt.hair || P_HAIR[seed % P_HAIR.length];
      var fem = !!opt.female;
      var longSleeve = !fem && (opt.longSleeve != null ? opt.longSleeve : (seed % 3 === 0));
      var hairStyle = fem ? (seed % 3) : (seed % 2);
      var irisKey = fem ? 'iris0' : (seed % 2 ? 'iris1' : 'iris0');
      var mTop = pedMat('top|' + top, top, { map: _pedTx.cloth, r: 0.80, envI: 0.38 });
      var mTrim = pedMat('trim|' + top, pedShade(top, 0.64), { map: _pedTx.cloth, r: 0.70, envI: 0.45 });
      var mBot = fem ? pedMat('skirt|' + bottom, bottom, { map: _pedTx.pleat, r: 0.82, envI: 0.35 })
                     : pedMat('pant|' + bottom, bottom, { map: _pedTx.cloth, r: 0.84, envI: 0.35 });
      var mSkin = pedMat('skin|' + skinC, skinC, { map: _pedTx.skin, r: 0.74, m: 0.0, envI: 0.18 });
      var mHair = pedMat('hair|' + hairC, hairC, { map: _pedTx.hair, r: 0.56, m: 0.02, envI: 0.36 });
      var shoeC = fem ? 0x2c2327 : 0x1f1b19;
      var mShoe = pedMat('shoe|' + shoeC, shoeC, { map: _pedTx.leather, r: 0.42, m: 0.06, envI: 0.58 });
      var mSock = pedMat('sock', 0xece8de, { map: _pedTx.cloth, r: 0.86, envI: 0.30 });
      var mEyeW = pedMat('eyeW', 0xf5f1e8, { r: 0.26, m: 0.0, envI: 0.55 });
      var mIris = pedMat('iris|' + irisKey, 0xffffff, { map: _pedTx[irisKey], r: 0.16, m: 0.0, envI: 0.70 });
      var mLip = pedMat('lip|' + (fem ? 1 : 0), fem ? 0xb06460 : 0xa5675c, { r: 0.46, m: 0.0, envI: 0.45 });

      function add(par, geo, m, x, y, z, sx, sy, sz, rx, ry, rz){
        var me = new G.Mesh(geo, m); me.position.set(x || 0, y || 0, z || 0);
        if (sx != null) me.scale.set(sx, sy == null ? sx : sy, sz == null ? sx : sz);
        if (rx) me.rotation.x = rx; if (ry) me.rotation.y = ry; if (rz) me.rotation.z = rz;
        par.add(me); return me;
      }
      function sph(r, w, h, ps, pl, ts, tl){ return new G.SphereGeometry(r, w || 12, h || 8, ps || 0, pl == null ? Math.PI * 2 : pl, ts || 0, tl == null ? Math.PI : tl); }
      function cyl(rt, rb, h, s, open){ return new G.CylinderGeometry(rt, rb, h, s || 12, 1, !!open); }
      function bx(w, h, d){ return new G.BoxGeometry(w, h, d); }
      function lathe(pts, seg){ return new G.LatheGeometry(pts.map(function(p){ return new G.Vector2(p[0], p[1]); }), seg || 18); }

      var HIP_Y = 0.86, SH_X = fem ? 0.152 : 0.160, SH_Y = 1.372, HEAD_Y = 1.585;
      var shR = fem ? 0.044 : 0.050;

      // ---------- 躯干（Lathe：自下而上 胯→腰→胸→肩；z 压扁 0.66）----------
      var prof = fem ? [[0.150,0.945],[0.140,0.978],[0.124,1.022],[0.122,1.084],[0.132,1.164],[0.148,1.252],[0.162,1.320],[0.162,1.368],[0.150,1.400],[0.120,1.425],[0.078,1.442],[0.048,1.452]]
                      : [[0.170,0.895],[0.166,0.930],[0.152,1.000],[0.150,1.070],[0.158,1.150],[0.172,1.236],[0.182,1.316],[0.186,1.372],[0.176,1.402],[0.142,1.430],[0.090,1.448],[0.052,1.458]];
      add(g, lathe(prof, 16), mTop, 0, 0, 0, 1, 1, 0.66);
      add(g, sph(shR, 8, 6), mTop, -(SH_X + 0.002), SH_Y - 0.016, 0, 1.0, 0.94, 0.94);
      add(g, sph(shR, 8, 6), mTop,  (SH_X + 0.002), SH_Y - 0.016, 0, 1.0, 0.94, 0.94);
      // 颈
      add(g, cyl(0.040, 0.047, 0.120, 10), mSkin, 0, 1.447, 0.002);

      if (fem){
        // 胸线（贴合躯干，仅前侧微隆）
        add(g, sph(0.050, 8, 6), mTop, -0.056, 1.270, 0.044, 1.02, 0.94, 0.64);
        add(g, sph(0.050, 8, 6), mTop,  0.056, 1.270, 0.044, 1.02, 0.94, 0.64);
        // 圆领滚边
        add(g, new G.TorusGeometry(0.044, 0.0075, 6, 16), mTrim, 0, 1.449, 0.004, 1, 0.90, 1, Math.PI / 2);
        // 前襟贴条 + 纽扣 2 颗
        add(g, bx(0.024, 0.125, 0.012), mTrim, 0, 1.350, 0.1045, 1, 1, 1, -0.03);
        add(g, sph(0.007, 6, 5), mTrim, 0, 1.392, 0.1095);
        add(g, sph(0.007, 6, 5), mTrim, 0, 1.334, 0.1105);
        // 腰带 + 扣
        add(g, cyl(0.1325, 0.1345, 0.040, 18, true), mTrim, 0, 1.022, 0, 1, 1, 0.68);
        add(g, bx(0.034, 0.028, 0.012), mTrim, 0, 1.022, 0.0945);
        // 百褶裙（Lathe 自下而上：裙摆→腰；z 0.76）+ 裙摆滚边
        add(g, lathe([[0.252,0.568],[0.250,0.585],[0.236,0.665],[0.214,0.755],[0.190,0.850],[0.168,0.930],[0.146,0.995],[0.128,1.030]], 18), mBot, 0, 0, 0, 1, 1, 0.76);
        add(g, cyl(0.2550, 0.2535, 0.016, 18, true), mTrim, 0, 0.572, 0, 1, 1, 0.76);
      } else {
        // 立领
        add(g, cyl(0.052, 0.064, 0.028, 14, true), mTrim, 0, 1.461, 0.004, 1, 1, 0.94);
        // 开领 V 口（两片）
        // 门襟（曲面弧片，贴胸）
        add(g, new G.CylinderGeometry(0.190, 0.170, 0.17, 4, 1, true, -0.13, 0.26), mTrim, 0, 1.255, 0, 1, 1, 0.663);
        // 纽扣 3 颗
        add(g, sph(0.008, 6, 5), mTrim, 0, 1.305, 0.1235);
        add(g, sph(0.008, 6, 5), mTrim, 0, 1.248, 0.1185);
        add(g, sph(0.008, 6, 5), mTrim, 0, 1.192, 0.1125);
        // 衬衫下摆（盖住裤腰）
        add(g, cyl(0.170, 0.186, 0.16, 16, true), mTop, 0, 0.848, 0, 1, 1, 0.80);
      }

      // ---------- 头（受保护转动轴：head.rotation.y）----------
      var head = grp(g, 0, HEAD_Y, 0);
      add(head, sph(0.105, 14, 10), mSkin, 0, 0, 0, 0.94, 1.06, 0.98);
      add(head, sph(0.076, 8, 6), mSkin, 0, -0.056, 0.020, 0.86, 0.80, 0.86);
      add(head, sph(0.0165, 6, 4), mSkin, 0, -0.022, 0.097, 0.70, 1.0, 1.0);
      add(head, sph(0.011, 5, 4), mSkin, 0, -0.004, 0.097, 0.62, 1.55, 0.85);
      // 唇
      add(head, sph(0.0180, 8, 4), mLip, 0, -0.0468, 0.0935, 1.00, fem ? 0.30 : 0.25, 0.50);
      add(head, sph(0.0152, 8, 4), mLip, 0, -0.0536, 0.0925, 1.06, fem ? 0.40 : 0.32, 0.52);
      [-1, 1].forEach(function(sx){
        add(head, sph(0.024, 6, 4), mSkin, sx * 0.097, -0.004, 0.002, 0.42, 1.15, 0.70);
        // 眼白 + 虹膜（贴图含瞳孔/高光）+ 上睑线
        add(head, sph(0.0188, 8, 6), mEyeW, sx * 0.036, 0.009, 0.0888, 1.0, 0.80, 0.50);
        add(head, new G.CircleGeometry(0.0102, 14), mIris, sx * 0.036, 0.009, 0.0984);
        add(head, new G.TorusGeometry(0.0196, 0.0026, 4, 10, Math.PI), mHair, sx * 0.036, 0.0112, 0.0968, 1, 1, 1, -0.24);
        // 眉
        add(head, bx(fem ? 0.030 : 0.035, fem ? 0.0048 : 0.0056, 0.010), mHair, sx * 0.0368, fem ? 0.0362 : 0.0352, 0.0942, 1, 1, 1, 0, -sx * 0.26, -sx * (fem ? 0.10 : 0.05));
      });
      // 发：顶盖（θ=0.40π，额前发际线 y≈0.051）+ 后脑（不盖耳）+ 两鬓
      add(head, sph(0.1145, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.40), mHair, 0, 0.010, -0.010, 1.0, 1.06, 1.04);
      add(head, sph(0.104, 10, 6), mHair, 0, 0.004, -0.050, 1.0, 0.96, 0.72);
      add(head, sph(0.042, 6, 4), mHair, -0.087, 0.024, 0.008, 0.56, 1.22, 0.96);
      add(head, sph(0.042, 6, 4), mHair,  0.087, 0.024, 0.008, 0.56, 1.22, 0.96);
      // 刘海片：贴合头型的球面前片（略大于顶盖半径，thetaEnd 控制刘海长度：cos→y；phi 居中于正前 +z）
      function fringe(phi0, phiLen, thetaEnd, rz, rx){
        add(head, sph(0.1098, 16, 3, phi0, phiLen, Math.PI * 0.30, Math.PI * (thetaEnd - 0.30)), mHair, 0, 0.010, -0.010, 1.0, 1.06, 1.04, rx || 0, 0, rz || 0);
      }
      var FRONT = Math.PI / 2;
      if (fem){
        if (hairStyle === 0){
          // 空气刘海：薄（thetaEnd 0.404），中分感，两侧略收
          fringe(FRONT - 1.80, 3.60, 0.408, 0, 0);
          // 两缕垂落发束点缀（贴额，细）
          add(head, sph(1, 6, 4), mHair, -0.030, 0.056, pedFaceZ(-0.030, 0.052) + 0.010, 0.0105, 0.024, 0.008, 0.06, 0, -0.10);
          add(head, sph(1, 6, 4), mHair,  0.034, 0.058, pedFaceZ(0.034, 0.054) + 0.010, 0.0105, 0.022, 0.008, 0.06, 0,  0.12);
          // 马尾：发圈 + 尾束（微弯）
          add(head, sph(0.040, 8, 6), mHair, 0, 0.012, -0.100, 1.0, 1.0, 0.86);
          add(head, new G.CapsuleGeometry(0.030, 0.12, 2, 8), mHair, 0, -0.086, -0.142, 1.0, 1.0, 0.90, -0.26);
          add(head, new G.CapsuleGeometry(0.021, 0.09, 2, 6), mHair, 0, -0.200, -0.182, 1.0, 1.0, 0.88, -0.08);
        } else if (hairStyle === 1){
          // 斜分长刘海：整片略斜（rz −0.14），左长右短
          fringe(FRONT - 1.80, 3.60, 0.428, -0.13, 0);
          add(head, sph(1, 6, 4), mHair, -0.056, 0.052, pedFaceZ(-0.056, 0.050) + 0.010, 0.0115, 0.026, 0.008, 0.06, 0, -0.30);
          // 盘发：后脑低发髻 + 发圈
          add(head, sph(0.050, 10, 6), mHair, 0, 0.028, -0.106, 1.10, 0.94, 0.82);
          add(head, new G.TorusGeometry(0.042, 0.0075, 4, 10), mTrim, 0, 0.004, -0.098, 1, 1, 1, 0.72);
        } else {
          // 齐刘海：整片垂到眉上（thetaEnd 0.424），齐边
          fringe(FRONT - 1.80, 3.60, 0.430, 0, 0);
          // 长直发：后披（及肩）
          add(head, new G.CapsuleGeometry(0.082, 0.16, 2, 10), mHair, 0, -0.118, -0.056, 1.06, 1.0, 0.58);
          add(head, sph(0.090, 10, 6), mHair, 0, -0.020, -0.050, 1.04, 0.72, 0.58);
        }
        // 鬓发（耳前两缕，短，贴脸）
        add(head, cyl(0.0085, 0.004, 0.062, 6, true), mHair, -0.090, -0.012, 0.032, 1, 1, 0.72, 0.08, 0, -0.06);
        add(head, cyl(0.0085, 0.004, 0.062, 6, true), mHair,  0.090, -0.012, 0.032, 1, 1, 0.72, 0.08, 0,  0.06);
      } else {
        // 男发：鬓角（短）+ 侧分碎发 / 短碎
        add(head, cyl(0.0085, 0.005, 0.044, 6, true), mHair, -0.090, -0.004, 0.032, 1, 1, 0.70, 0.08, 0, -0.06);
        add(head, cyl(0.0085, 0.005, 0.044, 6, true), mHair,  0.090, -0.004, 0.032, 1, 1, 0.70, 0.08, 0,  0.06);
        if (hairStyle === 0){
          // 侧分：刘海片偏右 + 斜向（rz +0.12），左额露出
          fringe(FRONT - 0.34, 2.16, 0.418, 0.11, 0);
          // 头顶蓬度（偏右，显侧分）
          add(head, sph(0.082, 10, 5, 0, Math.PI * 2, 0, Math.PI * 0.34), mHair, 0.014, 0.040, 0.014, 1.0, 0.74, 1.0, 0, 0, -0.14);
        } else {
          // 短碎：整片短刘海（thetaEnd 0.407，眉上 1.2cm），发梢参差感靠两侧鬓角
          fringe(FRONT - 1.80, 3.60, 0.412, 0, 0);
          add(head, sph(0.080, 10, 5, 0, Math.PI * 2, 0, Math.PI * 0.32), mHair, 0, 0.042, 0.012, 1.0, 0.70, 1.0);
        }
      }

      // ---------- 臂（肩部转动轴 Group：肩头 + 袖 + 前臂/手）----------
      var arms = [];
      [-1, 1].forEach(function(sx){
        var ag = grp(g, sx * SH_X, SH_Y - 0.016, 0);
        add(ag, sph(shR * 0.94, 8, 6), mTop, sx * 0.002, 0.004, 0, 1.0, 0.98, 0.96);
        if (longSleeve){
          // 长袖衬衫：上臂袖 + 前臂袖（同材质）→ 袖口一圈
          add(ag, cyl(0.050, 0.046, 0.26, 8), mTop, 0, -0.130, 0);
          add(ag, cyl(0.044, 0.039, 0.22, 8), mTop, 0, -0.352, 0);
        } else {
          // 短袖：袖筒（略外张）+ 前臂（肤色）
          add(ag, cyl(fem ? 0.042 : 0.049, fem ? 0.040 : 0.046, fem ? 0.150 : 0.175, 8), mTop, 0, fem ? -0.085 : -0.098, 0);
          add(ag, cyl(0.040, 0.031, 0.30, 8), mSkin, 0, -0.325, 0);
        }
        // 手：掌 + 指 + 拇指
        add(ag, sph(0.036, 6, 4), mSkin, 0, -0.510, 0.002, 0.60, 1.12, 0.90);
        add(ag, sph(0.030, 6, 4), mSkin, 0, -0.556, 0.004, 0.58, 1.00, 0.84);
        add(ag, sph(0.014, 5, 3), mSkin, 0, -0.502, 0.024, 0.82, 1.50, 0.82, 0.24);
        arms.push(ag);
      });

      // ---------- 腿（髋部转动轴 Group：裤管/小腿 + 袜 + 鞋面 + 鞋底）----------
      var legs = [];
      [-1, 1].forEach(function(sx){
        var lg = grp(g, sx * (fem ? 0.078 : 0.080), HIP_Y, 0);
        if (fem){
          // 裙下：大腿（肤色）→ 小腿 → 短袜 → 鞋（两段圆柱叠合，无膝球）
          add(lg, cyl(0.070, 0.050, 0.40, 8), mSkin, 0, -0.200, 0);
          add(lg, cyl(0.048, 0.033, 0.31, 8), mSkin, 0, -0.500, 0);
          // 短袜（踝上）
          add(lg, cyl(0.0365, 0.034, 0.105, 8), mSock, 0, -0.688, 0);
          add(lg, sph(0.038, 8, 4), mSock, 0, -0.742, 0, 1.0, 0.70, 1.0);
        } else {
          // 西裤：大腿 + 小腿（同材质，直筒）
          add(lg, cyl(0.082, 0.070, 0.44, 8), mBot, 0, -0.215, 0);
          add(lg, cyl(0.070, 0.054, 0.37, 8), mBot, 0, -0.598, 0);
        }
        // 鞋：后跟 + 鞋面（前掌拉长）+ 鞋底
        add(lg, sph(0.044, 6, 4), mShoe, 0, -0.784, -0.018, 0.90, 1.06, 0.98);
        add(lg, sph(0.046, 12, 5), mShoe, 0, -0.794, 0.032, 0.90, 0.82, 1.92);
        add(lg, cyl(0.048, 0.048, 0.020, 14), mShoe, 0, -0.850, 0.030, 0.92, 1, 2.02);
        if (fem){
          // 玛丽珍搭扣带
          add(lg, bx(0.090, 0.012, 0.016), mShoe, 0, -0.784, 0.058);
        }
        legs.push(lg);
      });

      var tall = fem ? 0.962 : (seed % 3 === 0 ? 1.022 : 1.0);
      g.scale.setScalar(tall);
      g.userData.walk = { legs: legs, arms: arms, head: head };
      g.userData.ped = { v: 48, fem: fem, hair: hairStyle, long: longSleeve, tall: tall };
      parent.add(g); return g;
    }
    function walkSwing(g, phase, amp){
      var w = g && g.userData && g.userData.walk; if (!w) return;
      var a = Math.sin(phase) * (amp == null ? 0.52 : amp);
      w.legs[0].rotation.x = a; w.legs[1].rotation.x = -a;
      w.arms[0].rotation.x = -a * 0.82; w.arms[1].rotation.x = a * 0.82;
      w.head.rotation.y = Math.sin(phase * 0.5) * 0.07;
    }