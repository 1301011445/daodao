// ==================== Arch v1（v4.5 建筑重构） ====================
    // 「手办质感 · 商业级」建筑构件库：每栋建筑先在局部坐标搭好（+z 为立面），再 flatten 烘进 root，
    // 由 v4.3 的 Bake.zone 按材质整场合并 —— 细节变多，draw call 不涨反降。
    var Arch = (function(){
      var T = THREE;
      function B(p, w, h, d, m, x, y, z){ return put(p, new T.BoxGeometry(w, h, d), m, x || 0, y || 0, z || 0); }
      function CY(p, rt, rb, h, seg, m, x, y, z){ return put(p, new T.CylinderGeometry(rt, rb, h, seg || 8), m, x || 0, y || 0, z || 0); }
      function SP(p, r, m, x, y, z, sx, sy, sz){ var me = put(p, new T.SphereGeometry(r, 10, 8), m, x || 0, y || 0, z || 0); if (sx != null) me.scale.set(sx, sy == null ? sx : sy, sz == null ? sx : sz); return me; }
      function uvScale(geo, sx, sy){ var a = geo.attributes.uv; for (var i = 0; i < a.count; i++) a.setXY(i, a.getX(i) * sx, a.getY(i) * sy); return geo; }
      function tex(w, h, fn){ var cv = document.createElement('canvas'); cv.width = w; cv.height = h; var c = cv.getContext('2d'); fn(c, w, h); var t = new T.CanvasTexture(cv); try { if (T.SRGBColorSpace) t.colorSpace = T.SRGBColorSpace; } catch(e){} return t; }
      // 把局部组摊平进 root：几何乘上世界矩阵 → Bake.zone 能跨建筑同材质合并
      function flatten(g, root){
        g.updateMatrixWorld(true);
        var list = [];
        g.traverse(function(o){ if (o.isMesh) list.push(o); });
        for (var i = 0; i < list.length; i++){
          var o = list[i], geo = o.geometry.clone();
          geo.applyMatrix4(o.matrixWorld);
          var me = new T.Mesh(geo, o.material);
          me.userData = o.userData || {};
          root.add(me);
        }
        if (g.parent) g.parent.remove(g);
      }
      // ---- 共享贴图 / 材质 ----
      var _tx = {};
      function glassTex(key, base, hi, lit){
        if (_tx[key]) return _tx[key];
        var t = tex(128, 128, function(c){
          c.fillStyle = '#182531'; c.fillRect(0, 0, 128, 128);
          for (var r = 0; r < 4; r++) for (var q = 0; q < 4; q++){
            var x = q * 32, y = r * 32;
            var g = c.createLinearGradient(0, y + 3, 0, y + 30);
            g.addColorStop(0, hi); g.addColorStop(0.45, base); g.addColorStop(1, '#1c2a39');
            c.fillStyle = g; c.fillRect(x + 1.5, y + 3, 29, 27);
            if ((r * 4 + q) % 13 === 4 || (r * 3 + q) % 17 === 7){ c.fillStyle = lit; c.globalAlpha = 0.86; c.fillRect(x + 2.5, y + 4, 27, 25); c.globalAlpha = 1;
              c.fillStyle = 'rgba(0,0,0,0.16)'; c.fillRect(x + 2.5, y + 15, 27, 2); }
            c.fillStyle = 'rgba(8,14,20,0.5)'; c.fillRect(x + 1.5, y + 22, 29, 1.5);
            c.fillStyle = 'rgba(255,255,255,0.10)'; c.fillRect(x + 6, y + 4, 3, 25);
            c.fillStyle = '#1b2835'; c.fillRect(x, y + 30, 32, 2); c.fillRect(x, y, 1.5, 32);
          }
        });
        t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4;
        _tx[key] = t; return t;
      }
      function tileTex(key, c1, c2, c3){
        if (_tx[key]) return _tx[key];
        var t = tex(64, 64, function(c){
          c.fillStyle = c1; c.fillRect(0, 0, 64, 64);
          for (var x = 0; x < 64; x += 8){ c.fillStyle = c2; c.fillRect(x, 0, 3, 64); c.fillStyle = c3; c.fillRect(x + 3, 0, 1, 64); }
          for (var y = 0; y < 64; y += 10){ c.fillStyle = 'rgba(0,0,0,0.24)'; c.fillRect(0, y, 64, 2); c.fillStyle = 'rgba(255,255,255,0.05)'; c.fillRect(0, y + 2, 64, 1); }
        });
        t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4;
        _tx[key] = t; return t;
      }
      var _tileM = {};
      function tileMat(key){
        if (_tileM[key]) return _tileM[key];
        var t = key === 'c' ? tileTex('tile_c', '#4d555d', '#3a4148', '#5d666f') : tileTex('tile_g', '#333940', '#232830', '#3f474f');
        _tileM[key] = new T.MeshStandardMaterial({ color: 0xffffff, map: t, roughness: 0.78, metalness: 0.08 });
        return _tileM[key];
      }
      var _signM = {};
      function signMat(text, bg, fg){
        var key = text + '|' + bg + '|' + fg;
        if (_signM[key]) return _signM[key];
        var t = tex(512, 128, function(c, W, H){
          c.fillStyle = bg; c.fillRect(0, 0, W, H);
          c.strokeStyle = fg; c.globalAlpha = 0.7; c.lineWidth = 5; c.strokeRect(6, 6, W - 12, H - 12); c.globalAlpha = 1;
          c.fillStyle = fg; c.textAlign = 'center'; c.textBaseline = 'middle';
          var fs = Math.min(88, Math.floor((W - 56) / Math.max(1, text.length) * 0.95));
          c.font = 'bold ' + fs + 'px "Noto Serif CJK SC","Source Han Serif SC","Noto Sans CJK SC","KaiTi",serif';
          c.fillText(text, W / 2, H / 2 + 4);
        });
        _signM[key] = new T.MeshBasicMaterial({ map: t });
        return _signM[key];
      }
      function sign(p, text, w, h, x, y, z, bg, fg){
        B(p, w + 0.12, h + 0.12, 0.12, mat(0x1f1a15, { roughness: 0.7 }), x, y, z);
        return put(p, new T.PlaneGeometry(w, h), signMat(text, bg, fg), x, y, z + 0.07);
      }
      // 单扇窗：外框 + 玻璃 + 十字棂 + 窗台（z 为墙面立面位置）
      function win(p, x, y, z, w, h, frameM, glassM, sillM){
        B(p, w + 0.2, h + 0.2, 0.12, frameM, x, y, z + 0.02);        // 外框（贴墙）
        B(p, w, h, 0.06, glassM, x, y, z + 0.1);                     // 玻璃（凸出框面）
        B(p, 0.055, h, 0.05, frameM, x, y, z + 0.14);                // 竖棂
        B(p, w, 0.055, 0.05, frameM, x, y + h * 0.1, z + 0.14);      // 横棂
        B(p, w + 0.36, 0.09, 0.22, sillM, x, y - h / 2 - 0.14, z + 0.05);
      }

      // ================= 城镇商铺 =================
      var TOWN_SIGNS = ['清心茶', '老街面馆', '云锦布庄', '三元书肆', '顺记杂货', '回春药铺', '悦来客栈', '瑞香斋', '陈酿坊', '丰年米行', '巧手裁缝', '百炼铁铺', '糖水小铺', '雨巷伞庄'];
      var AWNING = [[0xb5473c, 0xf2ead8], [0x3f6f8f, 0xf2ead8], [0x4b8a5a, 0xf2ead8], [0xc99a3c, 0x4a3a2c]];
      function shop(root, side, k, w, d, h, wallC, signText, awn, z2){
        var g = new T.Group(); root.add(g);
        g.position.set(side * (10.5 + d / 2), 0, z2);
        g.rotation.y = side < 0 ? Math.PI / 2 : -Math.PI / 2;
        var fz = d / 2;
        var wallM = mat(wallC), trimM = mat(0xece5d6), stoneM = mat(0x75706a), darkM = mat(0x39424c);
        var glassM = mat(0xffe0a0, { emissive: 0xffbf66, emissiveIntensity: 0.5, roughness: 0.3, metalness: 0.1 });
        var frameM = mat(0x4b3a2e, { roughness: 0.72 });
        var sillM = mat(0xdad3c2);
        var NF = Math.max(2, Math.min(4, Math.round(h / 3.3)));
        var GH = 3.5, UH = 2.95;
        var H = GH + (NF - 1) * UH;
        // 勒脚 + 墙身
        B(g, w + 0.14, 0.55, d + 0.14, stoneM, 0, 0.275, 0);
        B(g, w - 0.02, H - 0.55, d - 0.02, wallM, 0, 0.55 + (H - 0.55) / 2, 0);
        // 楼层线脚
        for (var fl = 1; fl < NF; fl++) B(g, w + 0.2, 0.16, d + 0.2, trimM, 0, GH + (fl - 1) * UH, 0);
        // 檐口 + 女儿墙 + 压顶
        B(g, w + 0.5, 0.26, d + 0.5, trimM, 0, H + 0.13, 0);
        B(g, w + 0.1, 0.62, d + 0.1, wallM, 0, H + 0.26 + 0.31, 0);
        B(g, w + 0.34, 0.1, d + 0.34, trimM, 0, H + 0.26 + 0.67, 0);
        // 屋顶小件（楼梯间 / 水箱 轮换）
        if (k % 3 === 0) B(g, 2.2, 1.5, 2.4, wallM, -w * 0.2, H + 0.26 + 0.75, -d * 0.14);
        else if (k % 3 === 1){ var wt = mat(0xb9c0c6, { metalness: 0.5, roughness: 0.45 }); CY(g, 0.7, 0.7, 1.3, 10, wt, w * 0.2, H + 0.26 + 0.72, -d * 0.1); B(g, 1.8, 0.12, 1.8, mat(0x50565e), w * 0.2, H + 0.26, -d * 0.1); }
        // 上层窗 + 阳台 / 空调外机
        for (var fl2 = 1; fl2 < NF; fl2++){
          var y0 = GH + (fl2 - 1) * UH;
          var nw = w >= 7 ? 3 : 2;
          var pitch = (w - 1.2) / nw;
          for (var q = 0; q < nw; q++) win(g, -w / 2 + 0.6 + pitch * (q + 0.5), y0 + UH * 0.54, fz - 0.02, 1.15, 1.45, frameM, glassM, sillM);
          if (k % 2 === fl2 % 2){
            B(g, w * 0.62, 0.12, 0.85, trimM, 0, y0 + 0.06, fz + 0.42);
            B(g, w * 0.62, 0.07, 0.07, frameM, 0, y0 + 0.95, fz + 0.82);
            for (var b2 = 0; b2 <= 8; b2++) B(g, 0.05, 0.82, 0.05, frameM, -w * 0.31 + b2 * w * 0.62 / 8, y0 + 0.5, fz + 0.82);
          } else {
            B(g, 0.62, 0.46, 0.3, mat(0xc9ccc8), w * 0.3, y0 + 0.62, fz + 0.17);
            B(g, 0.5, 0.04, 0.02, darkM, w * 0.3, y0 + 0.62, fz + 0.33);
          }
        }
        // 落水管
        CY(g, 0.055, 0.055, H + 0.3, 6, darkM, w / 2 - 0.18, (H + 0.3) / 2, fz + 0.14);
        // 底层店面：壁柱
        B(g, 0.42, GH - 0.55, 0.28, stoneM, -w / 2 + 0.21, 0.55 + (GH - 0.55) / 2, fz + 0.06);
        B(g, 0.42, GH - 0.55, 0.28, stoneM, w / 2 - 0.21, 0.55 + (GH - 0.55) / 2, fz + 0.06);
        // 橱窗（门两侧，暖光）
        var dw = 1.15, dh = 2.08;
        var sideW = (w - 1.1 - dw) / 2 - 0.14;
        [-1, 1].forEach(function(sg){
          var cx = sg * (dw / 2 + 0.16 + sideW / 2);
          B(g, sideW + 0.16, 1.98, 0.1, frameM, cx, 0.55 + 1.4, fz);
          B(g, sideW, 1.82, 0.08, glassM, cx, 0.55 + 1.4, fz + 0.04);
          B(g, 0.055, 1.82, 0.05, frameM, cx, 0.55 + 1.4, fz + 0.085);
          B(g, sideW, 0.055, 0.05, frameM, cx, 0.55 + 1.7, fz + 0.085);
          B(g, sideW + 0.26, 0.11, 0.22, sillM, cx, 0.55 + 0.36, fz + 0.06);
        });
        // 门：门框 + 门扇 + 两块玻璃 + 拉手
        B(g, dw + 0.22, dh + 0.16, 0.12, frameM, 0, 0.55 + (dh + 0.16) / 2, fz);
        B(g, dw, dh, 0.08, mat(0x2c231d, { roughness: 0.7 }), 0, 0.55 + dh / 2, fz + 0.05);
        B(g, dw * 0.4, dh * 0.52, 0.05, glassM, -dw * 0.23, 0.55 + dh * 0.6, fz + 0.09);
        B(g, dw * 0.4, dh * 0.52, 0.05, glassM, dw * 0.23, 0.55 + dh * 0.6, fz + 0.09);
        B(g, 0.05, 0.3, 0.06, mat(0xd9b45a, { metalness: 0.6, roughness: 0.3 }), 0.2, 1.55, fz + 0.12);
        // 台阶
        B(g, dw + 1.0, 0.14, 0.7, stoneM, 0, 0.07, fz + 0.42);
        // 遮阳篷（条纹）
        var aw = w - 0.9, sw = aw / 7, ay = 2.95, az = fz + 0.06;
        for (var st = 0; st < 7; st++){
          var sl = B(g, sw + 0.01, 0.07, 1.1, mat(st % 2 ? awn[1] : awn[0], { roughness: 0.8 }), -aw / 2 + sw * (st + 0.5), ay - 0.12, az + 0.45);
          sl.rotation.x = 0.36;
        }
        B(g, aw + 0.1, 0.16, 0.1, frameM, 0, ay, az + 0.02);
        // 招牌（雨棚上方）
        sign(g, signText, 2.9, 0.52, 0, 3.24, fz + 0.06, '#26201a', '#f0d48a');
        flatten(g, root);
      }
      function town(root){
        var cols = [0xd9cfc0, 0xc7d2dc, 0xe3d3c2, 0xbfc9b7, 0xd8c3c9];
        for (var k = 0; k < 7; k++){
          var signs = [TOWN_SIGNS[k * 2], TOWN_SIGNS[k * 2 + 1]];
          var aws = [AWNING[k % 4], AWNING[(k + 2) % 4]];
          for (var si = 0; si < 2; si++){
            var side = si === 0 ? -1 : 1;
            var h = rnd(8.4, 11.6), w2 = rnd(6.4, 7.8), d2 = rnd(6.4, 8.4), z2 = 2 - k * 10 + rnd(-0.5, 0.5);
            shop(root, side, k * 2 + si, w2, d2, h, cols[(k + si * 2) % cols.length], signs[si], aws[si], z2);
          }
        }
      }

      // ================= 学校教学楼 =================
      function school(root){
        var g = new T.Group(); root.add(g);
        g.position.set(0, 0, -36);
        var wallM = mat(0xf1ede2), trimM = mat(0xded6c4), stoneM = mat(0x8d8679), darkM = mat(0x46505a);
        var glassM = mat(0x9fd0e8, { roughness: 0.15, metalness: 0.3, emissive: 0x35526a, emissiveIntensity: 0.5 });
        var frameM = mat(0x55647a, { roughness: 0.5 });
        var sillM = mat(0xe8e1d2);
        var W = 40, D = 10, fz = D / 2, GH = 3.8, UH = 3.3, NF = 4, PY = 0.5;
        var H = GH + UH * (NF - 1);
        // 台基
        B(g, W + 2.6, PY, D + 2.6, stoneM, 0, PY / 2, -0.3);
        // 主体
        B(g, W, H, D, wallM, 0, PY + H / 2, 0);
        // 楼层线脚
        for (var fl = 1; fl < NF; fl++) B(g, W + 0.24, 0.2, D + 0.24, trimM, 0, PY + GH + (fl - 1) * UH, 0);
        // 檐口 + 女儿墙 + 压顶
        B(g, W + 0.6, 0.3, D + 0.6, trimM, 0, PY + H + 0.15, 0);
        B(g, W + 0.16, 0.66, D + 0.16, wallM, 0, PY + H + 0.3 + 0.33, 0);
        B(g, W + 0.42, 0.12, D + 0.42, trimM, 0, PY + H + 0.3 + 0.71, 0);
        // 屋顶：楼梯间 + 水箱
        B(g, 5.2, 1.9, 3.8, wallM, -13, PY + H + 1.25, -1.2);
        B(g, 5.5, 0.16, 4.1, trimM, -13, PY + H + 2.27, -1.2);
        CY(g, 0.85, 0.85, 1.5, 10, mat(0xbfc6cc, { metalness: 0.5, roughness: 0.4 }), 11, PY + H + 1.02, -1.2);
        B(g, 0.12, 1.75, 1.9, darkM, 11, PY + H + 0.9, -1.2);
        // 壁柱（窗间）
        var bays = 12, pitch = W / bays;
        for (var q = 0; q <= bays; q++) B(g, 0.36, H, 0.2, trimM, -W / 2 + q * pitch, PY + H / 2, fz + 0.05);
        // 窗：每层 12 间
        for (var f2 = 0; f2 < NF; f2++){
          var y0 = PY + (f2 === 0 ? 0 : GH + (f2 - 1) * UH);
          for (var q2 = 0; q2 < bays; q2++){
            if (f2 === 0 && q2 >= 5 && q2 <= 6) continue;
            win(g, -W / 2 + (q2 + 0.5) * pitch, y0 + (f2 === 0 ? 1.95 : 1.8), fz - 0.02, 2.0, 1.6, frameM, glassM, sillM);
          }
        }
        // 外廊（2~4 层）：挑板 + 栏杆 + 立柱
        for (var f3 = 1; f3 < NF; f3++){
          var y1 = PY + GH + (f3 - 1) * UH;
          B(g, W + 0.1, 0.16, 1.1, trimM, 0, y1 - 0.02, fz + 0.55);
          B(g, W + 0.1, 0.1, 0.12, trimM, 0, y1 + 1.06, fz + 1.08);
          B(g, W + 0.1, 0.08, 0.08, darkM, 0, y1 + 0.56, fz + 1.08);
          for (var b3 = 0; b3 <= bays * 2; b3++) B(g, 0.055, 1.0, 0.055, darkM, -W / 2 + b3 * pitch / 2, y1 + 0.52, fz + 1.08);
          for (var c3 = 0; c3 <= bays; c3 += 2) B(g, 0.34, UH, 0.34, trimM, -W / 2 + c3 * pitch, y1 + UH / 2, fz + 1.0);
        }
        // 门厅（中央突出）+ 雨棚 + 柱
        var pw = 11.5, pd = 2.0, ph = 4.9;
        B(g, pw, ph, pd, trimM, 0, PY + ph / 2, fz + pd / 2 - 0.05);
        B(g, pw + 1.4, 0.3, pd + 1.5, trimM, 0, PY + ph + 0.15, fz + pd / 2 + 0.15);
        [[-4.6], [-1.55], [1.55], [4.6]].forEach(function(cp){
          B(g, 0.42, ph, 0.42, wallM, cp[0], PY + ph / 2, fz + pd - 0.1);
          B(g, 0.56, 0.22, 0.56, stoneM, cp[0], PY + 0.11, fz + pd - 0.1);
          B(g, 0.52, 0.2, 0.52, stoneM, cp[0], PY + ph - 0.1, fz + pd - 0.1);
        });
        // 玻璃门 + 门框 + 拉手
        var edw = 3.4, edh = 3.0;
        B(g, edw + 0.4, edh + 0.3, 0.14, frameM, 0, PY + (edh + 0.3) / 2, fz + pd - 0.1);
        B(g, edw, edh, 0.1, glassM, 0, PY + edh / 2, fz + pd - 0.05);
        B(g, 0.08, edh, 0.06, frameM, 0, PY + edh / 2, fz + pd + 0.01);
        B(g, edw, 0.08, 0.06, frameM, 0, PY + edh * 0.5, fz + pd + 0.01);
        B(g, 0.06, 0.5, 0.08, mat(0xd9b45a, { metalness: 0.6, roughness: 0.3 }), 0.32, PY + 1.35, fz + pd + 0.02);
        B(g, 0.06, 0.5, 0.08, mat(0xd9b45a, { metalness: 0.6, roughness: 0.3 }), -0.32, PY + 1.35, fz + pd + 0.02);
        // 台阶（三级）
        for (var s = 0; s < 3; s++) B(g, pw - 0.6 + s * 0.5, 0.17, 0.66, stoneM, 0, PY - 0.085 - s * 0.165, fz + pd + 0.42 + s * 0.62);
        // 校名牌 + 顶部红幅
        sign(g, '万象中学', 4.0, 0.95, 0, PY + ph + 0.82, fz + pd + 0.32, '#1f3a5c', '#f2d98c');
        sign(g, '勤学 · 善思 · 致远', 13.5, 1.25, 0, PY + H - 1.15, fz + 0.16, '#b5453a', '#fff1d0');
        flatten(g, root);
      }

      // ================= 城市塔楼 =================
      var CITY_SIGNS = ['万象中心', '云顶大厦', '环宇广场', '星河国际'];
      var GSTY = [
        { key: 'gA', base: '#3b5a78', hi: '#b4d6ef', lit: '#ffe0a0', frame: 0x76859a, podium: 0x3b4450, accent: 0xc9a24b },
        { key: 'gB', base: '#2f5a5a', hi: '#a6dcd2', lit: '#ffe4a6', frame: 0x75878a, podium: 0x454a44, accent: 0xc4ae6a },
        { key: 'gC', base: '#474d6b', hi: '#bcc9e8', lit: '#ffdca6', frame: 0x6a7392, podium: 0x353a4c, accent: 0xb8c3d8 },
        { key: 'gD', base: '#3f5240', hi: '#b9dcb0', lit: '#ffe9ae', frame: 0x73857a, podium: 0x3f463c, accent: 0xc9a24b }
      ];
      function glassMat(st){
        if (st.m) return st.m;
        var t = glassTex(st.key, st.base, st.hi, st.lit);
        st.m = new T.MeshStandardMaterial({ color: 0xffffff, map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: 0.24, roughness: 0.32, metalness: 0.35 });
        return st.m;
      }
      function cityTower(root, x, z, w, d, h, si){
        var st = GSTY[si % GSTY.length];
        var g = new T.Group(); root.add(g); g.position.set(x, 0, z);
        var gm = glassMat(st), fm = mat(st.frame, { metalness: 0.5, roughness: 0.4 }), pm = mat(st.podium, { roughness: 0.78 });
        var accM = mat(st.accent, { metalness: 0.55, roughness: 0.35 });
        var acM = mat(0x3a3f46, { metalness: 0.5, roughness: 0.5 });
        var pad = Math.max(0.4, Math.min(3.0, Math.abs(x) - 8.8 - w / 2));   // 裙楼不越出人行道（x=±8.3）
        var pw = w + pad * 2, pd = d + pad * 2, podH = 6.2;
        // 裙楼 + 檐口 + 底层玻璃带
        B(g, pw, podH, pd, pm, 0, podH / 2, 0);
        B(g, pw + 0.4, 0.32, pd + 0.4, accM, 0, podH + 0.1, 0);
        var pz = pd / 2;
        B(g, pw - 1.4, 2.9, 0.12, mat(0x24384a, { roughness: 0.22, metalness: 0.45, emissive: 0x2f4a5c, emissiveIntensity: 0.55 }), 0, 1.85, pz + 0.03);
        for (var q = 0; q <= 6; q++) B(g, 0.16, 2.9, 0.16, fm, -(pw - 1.4) / 2 + q * (pw - 1.4) / 6, 1.85, pz + 0.1);
        // 入口雨棚 + 柱
        B(g, 5.6, 0.22, 2.2, accM, 0, 4.15, pz + 1.1);
        CY(g, 0.24, 0.3, 4.05, 8, fm, -2.5, 2.02, pz + 2.0);
        CY(g, 0.24, 0.3, 4.05, 8, fm, 2.5, 2.02, pz + 2.0);
        // 塔楼（共享贴图，按尺寸缩放 uv）
        var sh = Math.max(8, h - podH), topY = podH + sh;
        put(g, uvScale(new T.BoxGeometry(w, sh, d), w / 7.2, sh / 8.8), gm, 0, podH + sh / 2, 0);
        // 四角肋 + 立面竖向肋
        [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function(s){ B(g, 0.44, sh, 0.44, fm, s[0] * (w / 2 + 0.02), podH + sh / 2, s[1] * (d / 2 + 0.02)); });
        var nx = Math.max(2, Math.round(w / 3.4));
        for (var f1 = 1; f1 < nx; f1++){ var fx = -w / 2 + f1 * w / nx; B(g, 0.16, sh, 0.22, fm, fx, podH + sh / 2, d / 2 + 0.06); B(g, 0.16, sh, 0.22, fm, fx, podH + sh / 2, -d / 2 - 0.06); }
        var nz2 = Math.max(2, Math.round(d / 3.4));
        for (var f2 = 1; f2 < nz2; f2++){ var fz2 = -d / 2 + f2 * d / nz2; B(g, 0.22, sh, 0.16, fm, w / 2 + 0.06, podH + sh / 2, fz2); B(g, 0.22, sh, 0.16, fm, -w / 2 - 0.06, podH + sh / 2, fz2); }
        // 顶部退台 + 冠 + 设备 + 天线 + 航空障碍灯
        var cw = w * 0.74, cd = d * 0.74, ch = 2.8;
        put(g, uvScale(new T.BoxGeometry(cw, ch, cd), cw / 7.2, ch / 8.8), gm, 0, topY + ch / 2, 0);
        B(g, cw + 0.55, 0.34, cd + 0.55, accM, 0, topY + ch + 0.1, 0);
        B(g, cw * 0.44, 1.5, cd * 0.44, acM, 0, topY + ch + 0.27 + 0.75, 0);
        CY(g, 0.05, 0.09, 3.6, 6, fm, 0, topY + ch + 0.27 + 1.5 + 1.8, 0);
        SP(g, 0.17, mat(0xff4433, { emissive: 0xff3322, emissiveIntensity: 2.4, roughness: 0.4 }), 0, topY + ch + 0.27 + 1.5 + 3.6, 0);
        // 门头招牌（4 种共享）
        sign(g, CITY_SIGNS[si % CITY_SIGNS.length], 4.6, 0.85, 0, 5.15, pz + 0.1, '#12202e', '#e9c76d');
        flatten(g, root);
      }
      function city(root){
        var spots = [[-16,-4],[-18,-18],[-15,-32],[-20,-48],[16,-6],[18,-20],[15,-34],[20,-50],[-30,-10],[-32,-30],[30,-12],[32,-34],[-28,-52],[28,-54],[-16,-62],[16,-62],[-40,-24],[40,-28]];
        for (var k = 0; k < spots.length; k++){
          var p = spots[k];
          cityTower(root, p[0], p[1], rnd(9, 12), rnd(9, 12), rnd(26, 54), k);
        }
      }

      // ================= 乡道民居 =================
      function countryHouse(root, x, z, w, h, d, k, ry){
        var g = new T.Group(); root.add(g); g.position.set(x, 0, z); g.rotation.y = ry || 0;
        var fz = d / 2;
        var wallM = mat(k % 2 ? 0xe9e0cc : 0xdfd4bd), stoneM = mat(0x8a8174), woodM = mat(0x5a3b28, { roughness: 0.8 });
        var roofM = tileMat('c'), ridgeM = mat(0x3d434b);
        var warm = mat(0xffe0a6, { emissive: 0xffc267, emissiveIntensity: 0.62, roughness: 0.4 });
        var gold = mat(0xd9b45a, { metalness: 0.6, roughness: 0.3 });
        // 石基 + 墙身
        B(g, w + 0.36, 0.55, d + 0.36, stoneM, 0, 0.275, 0);
        B(g, w, h - 0.55, d, wallM, 0, 0.55 + (h - 0.55) / 2, 0);
        // 四角木柱 + 腰枋
        [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function(s){ B(g, 0.2, h - 0.55, 0.2, woodM, s[0] * (w / 2 - 0.02), 0.55 + (h - 0.55) / 2, s[1] * (d / 2 - 0.02)); });
        B(g, w + 0.12, 0.2, d + 0.12, woodM, 0, h - 0.12, 0);
        // 双坡瓦顶 + 正脊 + 脊端
        var rise = 1.8, half = d / 2, ang = Math.atan2(rise, half);
        var slopeLen = Math.sqrt(half * half + rise * rise) + 0.55;
        var r1 = B(g, w + 1.5, 0.14, slopeLen, roofM, 0, h + rise / 2 + 0.06, half / 2 + 0.16); r1.rotation.x = ang;
        var r2 = B(g, w + 1.5, 0.14, slopeLen, roofM, 0, h + rise / 2 + 0.06, -half / 2 - 0.16); r2.rotation.x = -ang;
        B(g, w + 1.6, 0.28, 0.34, ridgeM, 0, h + rise + 0.12, 0);
        B(g, 0.44, 0.44, 0.44, ridgeM, -(w + 1.5) / 2 + 0.1, h + rise + 0.2, 0);
        B(g, 0.44, 0.44, 0.44, ridgeM, (w + 1.5) / 2 - 0.1, h + rise + 0.2, 0);
        // 山墙（三角）
        var tri = new T.Shape(); tri.moveTo(-half, 0); tri.lineTo(half, 0); tri.lineTo(0, rise); tri.lineTo(-half, 0);
        var triGeo = new T.ShapeGeometry(tri);
        var gw1 = new T.Mesh(triGeo, wallM); gw1.position.set(w / 2, h, 0); gw1.rotation.y = Math.PI / 2; g.add(gw1);
        var gw2 = new T.Mesh(triGeo, wallM); gw2.position.set(-w / 2, h, 0); gw2.rotation.y = -Math.PI / 2; g.add(gw2);
        // 门：门框 + 门扇 + 门缝 + 门环 + 春联 + 台阶
        var dw = 1.1, dh = 2.05;
        B(g, dw + 0.3, dh + 0.24, 0.1, woodM, 0, 0.55 + (dh + 0.24) / 2, fz + 0.03);
        B(g, dw, dh, 0.1, mat(0x3c2a1c, { roughness: 0.75 }), 0, 0.55 + dh / 2, fz + 0.06);
        B(g, 0.05, dh, 0.04, mat(0x24170f), 0, 0.55 + dh / 2, fz + 0.12);
        SP(g, 0.055, gold, -0.2, 0.55 + dh * 0.52, fz + 0.12, 1, 1, 0.5);
        SP(g, 0.055, gold, 0.2, 0.55 + dh * 0.52, fz + 0.12, 1, 1, 0.5);
        B(g, 0.2, 1.35, 0.03, mat(0xb8402e), -dw / 2 - 0.3, 0.55 + 1.32, fz + 0.05);
        B(g, 0.2, 1.35, 0.03, mat(0xb8402e), dw / 2 + 0.3, 0.55 + 1.32, fz + 0.05);
        B(g, dw * 0.9, 0.2, 0.03, mat(0xb8402e), 0, 0.55 + dh + 0.34, fz + 0.08);
        B(g, dw + 0.9, 0.16, 0.8, stoneM, 0, 0.08, fz + 0.58);
        // 两扇木格窗（暖光）
        [-1, 1].forEach(function(s){
          var wx = s * (w / 2 - 1.2), wy = 0.55 + 1.55;
          B(g, 1.34, 1.34, 0.1, woodM, wx, wy, fz + 0.03);
          B(g, 1.06, 1.06, 0.08, warm, wx, wy, fz + 0.07);
          B(g, 0.05, 1.06, 0.04, woodM, wx - 0.28, wy, fz + 0.12);
          B(g, 0.05, 1.06, 0.04, woodM, wx + 0.28, wy, fz + 0.12);
          B(g, 1.06, 0.05, 0.04, woodM, wx, wy, fz + 0.12);
          B(g, 1.5, 0.1, 0.2, stoneM, wx, wy - 0.74, fz + 0.06);
        });
        // 檐下挂玉米串
        [-(w * 0.3), w * 0.3].forEach(function(cx2){
          for (var c = 0; c < 3; c++) CY(g, 0.075, 0.09, 0.23, 6, mat(0xe2a83c), cx2 + (c % 2 ? 0.055 : -0.055), h - 0.44 - c * 0.2, fz + 0.2);
        });
        // 烟囱
        B(g, 0.55, 1.5, 0.55, mat(0x9b8f80), w * 0.28, h + rise * 0.55 + 0.6, -half * 0.32);
        B(g, 0.7, 0.16, 0.7, ridgeM, w * 0.28, h + rise * 0.55 + 1.4, -half * 0.32);
        flatten(g, root);
      }
      function country(root){
        var houses = [[-10, -8, 6, 4.4, 5], [11, -14, 7, 4.8, 5.5], [-13, -28, 6, 4.2, 5], [12, -36, 8, 5.2, 6], [-9, -46, 6, 4.4, 5]];
        for (var k = 0; k < houses.length; k++){
          var hh = houses[k];
          countryHouse(root, hh[0], hh[1], hh[2], hh[3], hh[4], k, hh[0] < 0 ? 0.42 : -0.42);
        }
      }

      // ================= 祠堂：庑殿式重檐屋顶 + 格扇 =================
      function templeRoof(root, cx, cz){
        var g = new T.Group(); root.add(g); g.position.set(cx, 0, cz);
        var tileM = mat(0x2f343a, { roughness: 0.74, metalness: 0.1 });
        var tileM2 = mat(0x3a424b, { roughness: 0.74, metalness: 0.1 });
        var woodM = mat(0x5a3a2a), goldM = mat(0xd9b45a, { metalness: 0.6, roughness: 0.3 });
        var hornM = mat(0x2a2f36, { roughness: 0.7 });
        var Y = new T.Vector3(0, 1, 0);
        // 凹曲庑殿面：Lathe(4 段) → 正方；再按 hx/hz 压成长方；非索引化求平面法线
        function hip(hx, hz, h, y0, m){
          var prof = [[1.0, 0.0], [0.86, 0.12], [0.70, 0.28], [0.52, 0.50], [0.34, 0.72], [0.17, 0.90], [0.03, 1.0]];
          var pts = [];
          for (var i = 0; i < prof.length; i++) pts.push(new T.Vector2(Math.max(0.012, prof[i][0]), prof[i][1] * h));
          var geo = new T.LatheGeometry(pts, 4);
          geo.rotateY(Math.PI / 4);
          geo = geo.toNonIndexed(); geo.computeVertexNormals();
          var me = put(g, geo, m, 0, y0, 0);
          me.scale.set(hx / 0.7071, 1, hz / 0.7071);
          return me;
        }
        // 翘角：沿对角方向上扬的短角饰
        function horn(px, py, pz, dx, dy, dz, len, rad){
          var dir = new T.Vector3(dx, dy, dz).normalize();
          var me = new T.Mesh(new T.ConeGeometry(rad, len, 6), hornM);
          me.position.set(px + dir.x * len * 0.42, py + dir.y * len * 0.42, pz + dir.z * len * 0.42);
          me.quaternion.setFromUnitVectors(Y, dir);
          g.add(me); return me;
        }
        // 垂脊 / 斜脊：两点之间的细条
        function bar(p1, p2, rad, m){
          var a = new T.Vector3(p1[0], p1[1], p1[2]), b2 = new T.Vector3(p2[0], p2[1], p2[2]);
          var d = b2.clone().sub(a), len = d.length();
          var me = new T.Mesh(new T.CylinderGeometry(rad, rad * 1.3, len, 5), m);
          me.position.copy(a).add(b2).multiplyScalar(0.5);
          me.quaternion.setFromUnitVectors(Y, d.normalize());
          g.add(me); return me;
        }
        // ---- 下檐（腰檐）----
        var hx1 = 8.2, hz1 = 5.7, y1 = 5.16, h1 = 2.45;
        hip(hx1, hz1, h1, y1, tileM);
        B(g, hx1 * 2 + 0.3, 0.18, 0.28, hornM, 0, y1 + 0.02, hz1); B(g, hx1 * 2 + 0.3, 0.18, 0.28, hornM, 0, y1 + 0.02, -hz1);
        B(g, 0.28, 0.18, hz1 * 2 + 0.3, hornM, hx1, y1 + 0.02, 0); B(g, 0.28, 0.18, hz1 * 2 + 0.3, hornM, -hx1, y1 + 0.02, 0);
        // 斗拱（前后檐，架在额枋上）+ 彩画额枋
        for (var bx = -6.5; bx <= 6.51; bx += 1.3){
          B(g, 0.34, 0.2, 0.8, woodM, bx, 5.1, 3.5); B(g, 0.34, 0.2, 0.8, woodM, bx, 5.1, -3.5);
          B(g, 0.5, 0.14, 0.42, woodM, bx, 5.26, 3.5); B(g, 0.5, 0.14, 0.42, woodM, bx, 5.26, -3.5);
        }
        B(g, 13.9, 0.24, 0.14, mat(0x2b5c58), 0, 4.76, 3.58); B(g, 13.9, 0.24, 0.14, mat(0x2b5c58), 0, 4.76, -3.58);
        // 下檐四角翘角
        [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function(s){
          horn(s[0] * hx1, y1 + 0.06, s[1] * hz1, s[0] * 0.8, 0.9, s[1] * 0.55, 0.95, 0.15);
        });
        // ---- 上檐（重檐）：坐在下檐坡面上（0.585 半径处高度 ≈ y1 + 0.46*h1）----
        var hx2 = 4.8, hz2 = 3.35, y2 = 6.24, h2 = 1.72;
        hip(hx2, hz2, h2, y2, tileM2);
        B(g, hx2 * 2 + 0.24, 0.15, 0.24, hornM, 0, y2 + 0.02, hz2); B(g, hx2 * 2 + 0.24, 0.15, 0.24, hornM, 0, y2 + 0.02, -hz2);
        B(g, 0.24, 0.15, hz2 * 2 + 0.24, hornM, hx2, y2 + 0.02, 0); B(g, 0.24, 0.15, hz2 * 2 + 0.24, hornM, -hx2, y2 + 0.02, 0);
        // 上檐斗拱带（一圈短木块）
        for (var ux = -3.9; ux <= 3.91; ux += 0.78){ B(g, 0.26, 0.2, 0.42, woodM, ux, y2 - 0.1, hz2 - 0.55); B(g, 0.26, 0.2, 0.42, woodM, ux, y2 - 0.1, -hz2 + 0.55); }
        // 下檐四角 → 上檐 的斜脊；上檐四角翘角
        [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function(s){
          bar([s[0] * hx1 * 0.97, y1 + 0.13, s[1] * hz1 * 0.97], [s[0] * hx2 * 0.88, y2 + 0.28, s[1] * hz2 * 0.88], 0.1, hornM);
          horn(s[0] * hx2, y2 + 0.06, s[1] * hz2, s[0] * 0.8, 0.9, s[1] * 0.55, 0.66, 0.115);
        });
        // ---- 正脊（阶梯脊座 + 脊身）+ 鸱吻 + 宝顶 ----
        var ry = y2 + h2 - 0.06;
        B(g, 3.6, 0.16, 0.66, tileM2, 0, ry - 0.42, 0);
        B(g, 3.0, 0.16, 0.5, tileM2, 0, ry - 0.28, 0);
        B(g, 2.3, 0.16, 0.4, tileM2, 0, ry - 0.14, 0);
        B(g, 3.3, 0.4, 0.32, tileM2, 0, ry + 0.1, 0);
        B(g, 0.46, 0.62, 0.36, tileM2, -1.62, ry + 0.34, 0);
        B(g, 0.46, 0.62, 0.36, tileM2, 1.62, ry + 0.34, 0);
        [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function(s){
          bar([s[0] * hx2 * 0.96, y2 + 0.1, s[1] * hz2 * 0.96], [s[0] * 1.5, ry + 0.02, 0], 0.085, hornM);
        });
        CY(g, 0.22, 0.3, 0.36, 10, goldM, 0, ry + 0.5, 0);
        SP(g, 0.28, goldM, 0, ry + 0.84, 0);
        SP(g, 0.13, goldM, 0, ry + 1.12, 0);
        flatten(g, root);
      }
      function templeDoor(root){
        var woodM = mat(0x6b2c1e, { roughness: 0.7 }), barM = mat(0x2c1810), panelM = mat(0x241a14);
        [[-3.95, 2.7], [3.95, 2.7]].forEach(function(b){
          var cx = b[0], bw = b[1], z = -11.6;
          B(root, bw, 0.24, 0.26, woodM, cx, 4.7, z);
          B(root, bw, 0.3, 0.26, woodM, cx, 0.72, z);
          B(root, 0.22, 4.2, 0.26, woodM, cx - bw / 2 + 0.11, 2.66, z);
          B(root, 0.22, 4.2, 0.26, woodM, cx + bw / 2 - 0.11, 2.66, z);
          B(root, 0.16, 4.2, 0.26, woodM, cx, 2.66, z);
          B(root, bw - 0.3, 3.7, 0.06, panelM, cx, 2.6, z - 0.06);
          for (var q = 0; q < 7; q++) B(root, bw - 0.36, 0.06, 0.08, barM, cx, 1.08 + q * 0.52, z + 0.04);
          [-0.45, 0.45].forEach(function(dx){ B(root, 0.06, 3.7, 0.08, barM, cx + dx, 2.6, z + 0.04); });
        });
      }

      // ================= 雨隘牌坊 =================
      function gateBuild(gate){
        var T2 = THREE;
        var mStone = new T2.MeshStandardMaterial({ color: 0x2c3540, roughness: 0.86, metalness: 0.12 });
        var mDark = new T2.MeshStandardMaterial({ color: 0x1d2630, roughness: 0.9, metalness: 0.12 });
        var mGold = new T2.MeshStandardMaterial({ color: 0xd9b45a, roughness: 0.32, metalness: 0.62 });
        var mTeal = new T2.MeshStandardMaterial({ color: 0x25505a, roughness: 0.6, metalness: 0.15 });
        var mTile = new T2.MeshStandardMaterial({ color: 0xffffff, map: tileTex('tile_r', '#333d49', '#232b36', '#404c5a'), roughness: 0.74, metalness: 0.1 });
        function b(w, h, d, m, x, y, z){ var me = new T2.Mesh(new T2.BoxGeometry(w, h, d), m); me.position.set(x, y, z); gate.add(me); return me; }
        function cyl(rt, rb, h, seg, m, x, y, z){ var me = new T2.Mesh(new T2.CylinderGeometry(rt, rb, h, seg), m); me.position.set(x, y, z); gate.add(me); return me; }
        // 两根主柱：须弥座 + 柱身 + 柱头
        [-3.4, 3.4].forEach(function(x){
          b(2.0, 0.5, 2.0, mDark, x, 0.25, 0);
          b(1.6, 0.42, 1.6, mStone, x, 0.71, 0);
          b(1.3, 0.9, 1.3, mDark, x, 1.37, 0);
          b(1.02, 0.18, 1.02, mGold, x, 1.9, 0);
          b(0.92, 5.5, 0.92, mStone, x, 4.72, 0);
          b(1.06, 0.24, 1.06, mDark, x, 7.55, 0);
          b(1.2, 0.22, 1.2, mStone, x, 7.78, 0);
          // 抱鼓石（前后）
          [1, -1].forEach(function(s){
            var me = new T2.Mesh(new T2.SphereGeometry(0.42, 12, 10), mStone); me.scale.set(1, 1, 0.5); me.position.set(x, 1.05, s * 0.82); gate.add(me);
            b(0.9, 0.34, 0.3, mStone, x, 0.62, s * 0.72);
          });
        });
        // 额枋两道 + 花板 + 雀替
        b(8.9, 0.55, 0.78, mDark, 0, 6.62, 0);
        b(10.2, 0.62, 0.94, mStone, 0, 7.98, 0);
        b(10.6, 0.2, 1.06, mGold, 0, 8.34, 0);
        [-2.95, 2.95].forEach(function(x){
          b(1.5, 0.92, 0.2, mTeal, x, 7.18, 0.36);
          b(1.1, 0.12, 0.06, mGold, x, 7.18, 0.48);
          b(0.6, 0.5, 0.22, mTeal, x * 0.86 + (x < 0 ? 0.3 : -0.3), 6.24, 0.34);   // 雀替
        });
        // 匾额「雨隘」金匾
        b(3.7, 1.34, 0.2, mDark, 0, 7.16, 0.44);
        b(3.9, 0.12, 0.26, mGold, 0, 7.86, 0.46);
        b(3.9, 0.12, 0.26, mGold, 0, 6.46, 0.46);
        var pt = tex(512, 180, function(c, W, H){
          var g2 = c.createLinearGradient(0, 0, 0, H); g2.addColorStop(0, '#1a2530'); g2.addColorStop(1, '#0d151d');
          c.fillStyle = g2; c.fillRect(0, 0, W, H);
          c.fillStyle = '#e8c66a'; c.textAlign = 'center'; c.textBaseline = 'middle';
          c.font = 'bold 112px "Noto Serif CJK SC","Source Han Serif SC","KaiTi",serif';
          c.fillText('雨 隘', W / 2, H / 2 + 6);
        });
        var pm2 = new T2.Mesh(new T2.PlaneGeometry(3.4, 1.16), new T2.MeshBasicMaterial({ map: pt }));
        pm2.position.set(0, 7.16, 0.56); gate.add(pm2);
        // 斗拱（柱头上方两组 + 中间两组）
        [-3.4, -1.3, 1.3, 3.4].forEach(function(x){
          b(0.5, 0.24, 0.86, mDark, x, 8.2, 0);
          b(0.7, 0.16, 0.5, mTeal, x, 8.38, 0);
          b(0.3, 0.3, 1.02, mDark, x, 8.56, 0);
        });
        // 屋顶：双坡瓦面 + 正脊 + 脊端翘起 + 四角翘檐
        var rise = 1.25, half = 1.62, ang = Math.atan2(rise, half);
        var slopeLen = Math.sqrt(half * half + rise * rise) + 0.35;
        var rr = 9.92;
        var rA = b(11.4, 0.16, slopeLen, mTile, 0, rr + rise / 2, half / 2 + 0.12); rA.rotation.x = ang;
        var rB = b(11.4, 0.16, slopeLen, mTile, 0, rr + rise / 2, -half / 2 - 0.12); rB.rotation.x = -ang;
        // 檐下椽子（前后两排）
        for (var rx = -5.4; rx <= 5.41; rx += 0.4){
          var ra = b(0.1, 0.1, 1.55, mDark, rx, rr + rise / 2 - 0.17, half / 2 + 0.16); ra.rotation.x = ang;
          var rb2 = b(0.1, 0.1, 1.55, mDark, rx, rr + rise / 2 - 0.17, -half / 2 - 0.16); rb2.rotation.x = -ang;
        }
        b(11.7, 0.34, 0.36, mDark, 0, rr + rise + 0.08, 0);
        b(0.55, 0.56, 0.42, mDark, -5.6, rr + rise + 0.3, 0);
        b(0.55, 0.56, 0.42, mDark, 5.6, rr + rise + 0.3, 0);
        [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(function(s){
          var h1 = new T2.Mesh(new T2.ConeGeometry(0.13, 0.95, 5), mDark); h1.position.set(s[0] * 5.75, rr + 0.34, s[1] * half); h1.rotation.z = -s[0] * 1.0; gate.add(h1);
          var h2 = new T2.Mesh(new T2.ConeGeometry(0.13, 0.95, 5), mDark); h2.position.set(s[0] * 5.6, rr + 0.34, s[1] * (half + 0.16)); h2.rotation.x = s[1] * 1.0; gate.add(h2);
        });
        // 檐下挂角灯（静态暖光小球，给夜色里一点人气）
        var mLamp = new T2.MeshStandardMaterial({ color: 0xffd28a, emissive: 0xffb050, emissiveIntensity: 1.4, roughness: 0.5 });
        [-4.5, 4.5].forEach(function(x){
          cyl(0.02, 0.02, 0.3, 5, mDark, x, 8.2, 0.82);
          var lb = new T2.Mesh(new T2.SphereGeometry(0.17, 10, 8), mLamp); lb.scale.set(1, 1.2, 1); lb.position.set(x, 7.98, 0.82); gate.add(lb);
          var lc = new T2.Mesh(new T2.CylinderGeometry(0.08, 0.1, 0.08, 8), mDark); lc.position.set(x, 8.2, 0.82); gate.add(lc);
        });
      }
      return { town: town, school: school, city: city, country: country, templeRoof: templeRoof, templeDoor: templeDoor, gateBuild: gateBuild };
    })();