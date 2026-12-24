// ===== v4.7 车辆重构：手办质感 · 商业级城市车（两厢跨界，长 4.34m × 宽 1.80m × 高 1.55m）=====
    // 分体两段式车身：下车身（腰线以下轮廓挤出 + 倒角：前杠/机盖/尾箱）＋ 座舱（上窄下宽，玻璃内收成 A/B/C 柱）；
    // 玻璃（前挡/后窗/两侧窗）、裙边、格栅、前唇、扩散器、轮拱、门缝、门把手、排气、后视镜、天线、大灯（自发光暖白）、
    // 贯穿尾灯（自发光红）、牌照；轮胎=圆环胎 + 深色背板 + 合金唇圈 + 五辐 + 中心盖。
    // 前后车轴 Group（userData.spin）由 carRoll() 按位移滚动；根级按材质经 Bake.rigStatic 合并（11 网格/辆）。
    var CAR_SPEC = { W: 1.80, R: 0.335, AXZ: 1.34, HALF: 0.90, CAB: 0.755 };
    var CAR_M = null;
    function carMaterials(){
      if (CAR_M) return CAR_M;
      CAR_M = {
        tire:  mat(0x0f1114, { roughness:0.95, metalness:0.02 }),
        alloy: mat(0xd7dee7, { roughness:0.22, metalness:0.50 }),
        dark:  mat(0x191c21, { roughness:0.74, metalness:0.18 }),
        glass: mat(0x35536f, { roughness:0.07, metalness:0.45 }),
        head:  mat(0xfff4d8, { roughness:0.22, metalness:0.10, emissive:0xffd88a, emissiveIntensity:0.95 }),
        tail:  mat(0xff3a2a, { roughness:0.30, metalness:0.10, emissive:0xff2416, emissiveIntensity:1.0 }),
        plate: bmat(0xdde4ec),
        shadow: new G.MeshBasicMaterial({ map:_shTx, transparent:true, opacity:0.52, depthWrite:false, toneMapped:false })
      };
      return CAR_M;
    }
    function carLowerShape(){
      // 下车身侧面轮廓：shape.x = 车长方向（+ 车头），shape.y = 高；倒角外扩 0.04 后：底 0.21 / 腰线 1.06 / 前 2.16 / 后 −2.12
      var s = new G.Shape();
      s.moveTo(-1.62, 0.25);
      s.lineTo( 1.62, 0.25);
      s.lineTo( 1.98, 0.30);
      s.quadraticCurveTo( 2.13, 0.36,  2.12, 0.58);   // 前杠圆角
      s.lineTo( 2.06, 0.80);
      s.quadraticCurveTo( 2.01, 0.95,  1.84, 0.97);   // 机盖前缘
      s.lineTo( 1.08, 1.02);                          // 机盖 → 前挡根
      s.lineTo(-1.86, 0.99);                          // 腰线
      s.quadraticCurveTo(-2.05, 0.985, -2.06, 0.80);  // 尾角
      s.lineTo(-2.08, 0.54);
      s.quadraticCurveTo(-2.08, 0.35, -1.95, 0.30);   // 后杠圆角
      s.closePath();
      return s;
    }
    function carCabinShape(){
      // 座舱轮廓（上窄）：前挡 (1.04,0.97) → 车顶前 (0.30,1.46) → 车顶 (−0.54,1.50) → 后窗 (−0.72,1.46) → 后窗底 (−1.05,0.97)
      var s = new G.Shape();
      s.moveTo( 1.04, 0.97);
      s.lineTo( 0.33, 1.45);
      s.quadraticCurveTo( 0.28, 1.50,  0.18, 1.50);   // 车顶前圆角
      s.lineTo(-0.52, 1.50);                          // 车顶
      s.quadraticCurveTo(-0.64, 1.50, -0.71, 1.44);   // 车顶后圆角
      s.lineTo(-1.05, 0.97);                          // 后窗底
      s.closePath();
      return s;
    }
    function carPanel(parent, m, z0, y0, z1, y1, w, off, inset, th){
      // 沿 (z0,y0)→(z1,y1) 的斜面玻璃（外法线朝上/外）：薄盒局部 z 对齐斜面；off=离轮廓面的外偏；inset=两端收进比例
      var dz = z1 - z0, dy = y1 - y0, L = Math.sqrt(dz*dz + dy*dy);
      var geo = new G.BoxGeometry(w, th || 0.024, L * (1 - (inset || 0)));
      var me = new G.Mesh(geo, m);
      var ny = -dz / L, nz = dy / L;                  // 外法线
      me.position.set(0, (y0 + y1) / 2 + ny * off, (z0 + z1) / 2 + nz * off);
      me.rotation.x = Math.atan2(-dy, dz);
      parent.add(me); return me;
    }
    function carWheels(axle){
      // 轮胎 = 圆环胎（外 0.335 / 内孔 0.210，宽 0.228）；轮辋 = 深色背板 + 合金唇圈 + 五辐 + 中心盖
      var tg = new G.TorusGeometry(0.2725, 0.065, 10, 28);
      tg.rotateY(Math.PI / 2); tg.scale(1.75, 1, 1);          // 胎宽 0.065×1.75×2 ≈ 0.228，轮心处胎面 x = ±0.114
      [-1, 1].forEach(function(sx){
        var wx = sx * 0.79;
        var tire = new G.Mesh(tg.clone(), CAR_M.tire); tire.position.set(wx, 0, 0); axle.add(tire);
        var back = new G.Mesh(new G.CylinderGeometry(0.212, 0.212, 0.03, 24), CAR_M.tire);   // 轮辋深色背板
        back.rotation.z = Math.PI / 2; back.position.set(wx + sx * 0.070, 0, 0); axle.add(back);
        var lip = new G.Mesh(new G.TorusGeometry(0.205, 0.021, 8, 26), CAR_M.alloy);        // 轮辋唇圈
        lip.rotation.y = Math.PI / 2; lip.position.set(wx + sx * 0.088, 0, 0); axle.add(lip);
        for (var k = 0; k < 5; k++){                                                         // 五辐（从轮心到唇圈）
          var sg = new G.BoxGeometry(0.032, 0.155, 0.060); sg.translate(0, 0.118, 0);
          var sp = new G.Mesh(sg, CAR_M.alloy);
          sp.position.set(wx + sx * 0.088, 0, 0); sp.rotation.x = k * Math.PI * 2 / 5; axle.add(sp);
        }
        var hub = new G.Mesh(new G.CylinderGeometry(0.056, 0.056, 0.04, 16), CAR_M.alloy);   // 中心盖
        hub.rotation.z = Math.PI / 2; hub.position.set(wx + sx * 0.094, 0, 0); axle.add(hub);
      });
      tg.dispose();
    }
    function car(parent, color){
      var M = carMaterials(), g = new G.Group();
      var bodyM = mat(color, { roughness:0.34, metalness:0.38 });
      function dbox(w, h, d, x, y, z, m, rx){ var me = new G.Mesh(new G.BoxGeometry(w, h, d), m || M.dark); me.position.set(x, y, z); if (rx) me.rotation.x = rx; g.add(me); return me; }
      // 1) 下车身（轮廓挤出 + 倒角 0.04：总宽 1.68 + 2×0.06 = 1.80）
      var lg = new G.ExtrudeGeometry(carLowerShape(), { depth: 1.68, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.04, bevelSegments: 3, curveSegments: 14, steps: 1 });
      lg.translate(0, 0, -0.84); lg.rotateY(-Math.PI / 2);
      g.add(new G.Mesh(lg, bodyM));
      // 2) 座舱（上窄 1.51 宽：1.40 + 2×0.055；倒角外扩 0.045）
      var cg = new G.ExtrudeGeometry(carCabinShape(), { depth: 1.40, bevelEnabled: true, bevelThickness: 0.055, bevelSize: 0.045, bevelSegments: 3, curveSegments: 10, steps: 1 });
      cg.translate(0, 0, -0.70); cg.rotateY(-Math.PI / 2);
      g.add(new G.Mesh(cg, bodyM));
      // 3) 玻璃：前挡 / 后窗（斜面）+ 两侧窗（座舱侧面向外 6mm 的薄片）
      carPanel(g, M.glass, 1.035, 0.975, 0.335, 1.455, 1.24, 0.053, 0.06);       // 前挡
      carPanel(g, M.glass,-0.70, 1.45, -1.05, 0.975, 1.22, 0.053, 0.06);         // 后窗
      var sg2 = new G.Shape();
      sg2.moveTo(0.90, 1.035); sg2.lineTo(0.37, 1.395); sg2.quadraticCurveTo(0.345, 1.42, 0.305, 1.42);
      sg2.lineTo(-0.48, 1.42); sg2.quadraticCurveTo(-0.52, 1.42, -0.555, 1.39);
      sg2.lineTo(-0.88, 1.06); sg2.closePath();
      var sgGeo = new G.ExtrudeGeometry(sg2, { depth: 0.022, bevelEnabled: false, curveSegments: 5 });
      sgGeo.translate(0, 0, -0.011); sgGeo.rotateY(-Math.PI / 2);
      [-1, 1].forEach(function(sx){ var sm = new G.Mesh(sgGeo.clone(), M.glass); sm.position.x = sx * (CAR_SPEC.CAB + 0.002); g.add(sm); });
      sgGeo.dispose();
      // 4) 深色件：裙边 / 门缝 / 轮拱 / 前格栅 / 前唇 / 后扩散器 / B 柱黑条 / 后视镜镜面
      [-1, 1].forEach(function(sx){
        dbox(0.035, 0.13, 2.25, sx * 0.892, 0.275, -0.02);                       // 裙边
        dbox(0.012, 0.48, 0.028, sx * 0.903, 0.65, 0.50);                        // 前门缝
        dbox(0.012, 0.48, 0.028, sx * 0.903, 0.65, -0.56);                       // 后门缝
        [CAR_SPEC.AXZ, -CAR_SPEC.AXZ].forEach(function(az){                      // 轮拱亮条：深色圆环（内 0.348 / 外 0.412，略鼓出侧面）
          var arch = new G.Mesh(new G.TorusGeometry(0.38, 0.032, 8, 28), M.dark);
          arch.rotation.y = Math.PI / 2; arch.position.set(sx * 0.888, CAR_SPEC.R, az); g.add(arch);
        });
        dbox(0.03, 0.40, 0.09, sx * (CAR_SPEC.CAB + 0.011), 1.225, -0.02);       // B 柱黑条（压在两块侧窗之间）
        dbox(0.022, 0.058, 0.12, sx * (CAR_SPEC.CAB + 0.030), 1.06, 0.86);       // 后视镜镜面
      });
      dbox(1.08, 0.14, 0.07, 0, 0.435, 2.115);                                   // 前格栅
      dbox(1.50, 0.055, 0.13, 0, 0.265, 2.045);                                  // 前唇
      dbox(1.30, 0.11, 0.07, 0, 0.385, -2.085);                                  // 后扩散器
      // 5) 合金件：门把手 / 排气 / 格栅饰条
      [-1, 1].forEach(function(sx){
        dbox(0.026, 0.032, 0.15, sx * 0.908, 0.895, 0.30, M.alloy);
        dbox(0.026, 0.032, 0.15, sx * 0.908, 0.895, -0.40, M.alloy);
        var ex = new G.Mesh(new G.CylinderGeometry(0.045, 0.045, 0.09, 12), M.alloy);
        ex.rotation.x = Math.PI / 2; ex.position.set(sx * 0.46, 0.335, -2.095); g.add(ex);
      });
      dbox(0.90, 0.022, 0.03, 0, 0.505, 2.14, M.alloy);                           // 格栅上饰条
      // 6) 后视镜壳（车身色）+ 车顶鲨鱼鳍
      [-1, 1].forEach(function(sx){ dbox(0.08, 0.075, 0.15, sx * (CAR_SPEC.CAB + 0.02), 1.065, 0.84, bodyM); });
      dbox(0.035, 0.07, 0.22, 0, 1.558, -0.52, bodyM, -0.18);                    // 鲨鱼鳍（略后倾）
      // 7) 灯组 + 牌照
      [-1, 1].forEach(function(sx){
        dbox(0.38, 0.10, 0.14, sx * 0.56, 0.79, 2.06, M.head);                   // 前大灯
        dbox(0.17, 0.10, 0.08, sx * 0.635, 0.875, -2.035, M.tail);               // 尾灯两角
      });
      dbox(1.02, 0.07, 0.07, 0, 0.875, -2.05, M.tail);                            // 贯穿尾灯
      dbox(0.44, 0.125, 0.02, 0, 0.60, 2.135, M.plate);                          // 前牌
      dbox(0.44, 0.125, 0.02, 0, 0.60, -2.085, M.plate);                         // 后牌
      // 8) 车底柔影（贴地椭圆渐变，随车移动；透明材质不参与合批）
      var shp = new G.Mesh(new G.PlaneGeometry(2.75, 5.1), M.shadow);
      shp.rotation.x = -Math.PI / 2; shp.position.set(0, 0.012, 0); shp.renderOrder = 1; g.add(shp);
      // 9) 车轴（可滚动，Bake.rigStatic 保护）
      var axF = new G.Group(); axF.position.set(0, CAR_SPEC.R, CAR_SPEC.AXZ); g.add(axF);
      var axR = new G.Group(); axR.position.set(0, CAR_SPEC.R, -CAR_SPEC.AXZ); g.add(axR);
      carWheels(axF); carWheels(axR);
      g.userData.spin = [axF, axR]; g.userData.wheelR = CAR_SPEC.R;
      try { Bake.rigStatic(g, [axF, axR]); } catch(e){ if (window.console) console.warn('[car bake]', e); }
      parent.add(g); return g;
    }
    function carRoll(g, dx, dz){
      // 世界位移 (dx,dz) 投影到车头（本地 +z）方向：滚动角 = 沿车头位移 / 轮径（朝 −z、±x 行进的车轮也正转）
      var sp = g && g.userData && g.userData.spin; if (!sp) return;
      var ry = g.rotation.y, fw = dx * Math.sin(ry) + dz * Math.cos(ry);
      var a = fw / (g.userData.wheelR || 0.335);
      for (var i = 0; i < sp.length; i++) sp[i].rotation.x += a;
    }
