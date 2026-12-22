# -*- coding: utf-8 -*-
# 生成 _test_v43.py：拷 _test_v42.py 并替换 A 段、注入 H 段
import io, os
D = os.path.dirname(os.path.abspath(__file__))
V42 = os.path.join(os.path.dirname(D), '游戏界面_v42_20261222', '_test_v42.py')
s = io.open(V42, encoding='utf-8').read()

def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)

rep('v4.2 昼夜 DayNight + 新场景湖畔 + v4.1 天候回归 功能自检（Edge 无头）',
    'v4.3 实时生态 Live + 形象随生态 EcoLook + v4.2 昼夜/湖畔/天候回归 功能自检（Edge 无头）')
rep('"万象世界_v42.html"', '"万象世界_v43.html"')
rep('window.__dao.DayNight && window.__dao.World"', 'window.__dao.DayNight && window.__dao.World && window.__dao.Live && window.__dao.EcoLook"')

A_OLD_START = '        # ---------- A 初始态 ----------'
A_OLD_END = "        await ev(\"() => __dao.DayNight.setPhase('day', true)\"); await page.wait_for_timeout(500)\n"
i0 = s.index(A_OLD_START); i1 = s.index(A_OLD_END) + len(A_OLD_END)
A_NEW = '''        # ---------- A 初始态：实时生态已接入 ----------
        await page.wait_for_timeout(600)
        r = await ev("""() => ({ dn:__dao.DayNight.state(), live:__dao.Live.state(), eco:__dao.EcoLook.probe(),
            bar:document.getElementById('liveBar') ? document.getElementById('liveBar').textContent : '',
            barTop:document.getElementById('liveBar') ? getComputedStyle(document.getElementById('liveBar')).top : '',
            dbar:[].map.call(document.querySelectorAll('#dnBar button'), b=>b.textContent),
            wbar:[].map.call(document.querySelectorAll('#wxBar button'), b=>b.textContent),
            zones:__dao.zones().map(z=>z.key), zbar:[].map.call(document.querySelectorAll('#zoneBar button'), b=>b.textContent) })""")
        lv = r["live"]
        chk(lv["city"] == "梅州" and lv["enabled"] and lv["src"] in ("open-meteo", "offline"), "A1 实时生态在线：src=%s 温度=%s 风=%s" % (lv["src"], lv["temp"], lv["wind"]))
        chk(len(lv["sunrise"]) == 5 and len(lv["sunset"]) == 5 and lv["sunrise"] != "--:--", "A2 真实日出日落：日出 %s 日落 %s（%s）" % (lv["sunrise"], lv["sunset"], lv["date"]))
        chk("梅州" in r["bar"] and "日出" in r["bar"] and r["barTop"] == "142px", "A3 实时条显示：%s（top %s）" % (r["bar"][:70], r["barTop"]))
        chk(r["dbar"] == ["晨","昼","暮","夜","随现实"], "A4 时辰栏 5 键 %s" % r["dbar"])
        chk(r["wbar"] == ["晴","暖阳","烈日","阴","风","雨","雪","随天时"], "A5 天候栏 8 键仍在")
        chk(len(r["zones"]) == 13 and "lake" in r["zones"] and "湖畔" in r["zbar"], "A6 十三景含湖畔：%d 景" % len(r["zones"]))
        chk(lv["phase"] == r["dn"]["phase"] and r["eco"]["grp"] and r["eco"]["scarf"], "A7 现实时辰/形象已生效：phase=%s 冬围巾=%s 灯=%s" % (lv["phase"], r["eco"]["scarf"], r["eco"]["lantern"]))
        # —— 以下回归 v4.2：先关实时同步，退回固定钟点 + 当季节律（与 v4.2 行为一致）——
        await ev("() => __dao.Live.setMock({enabled:false})"); await page.wait_for_timeout(300)
        w0 = await ev("() => ({ w:__dao.Weather.cur(), auto:__dao.Weather.auto(), s:__dao.Seasons.cur(), off:__dao.Weather.autoOf('spring')+'/'+__dao.Weather.autoOf('summer')+'/'+__dao.Weather.autoOf('autumn')+'/'+__dao.Weather.autoOf('winter') })")
        m = datetime.date.today().month
        exp_s = 'spring' if 3 <= m <= 5 else 'summer' if 6 <= m <= 8 else 'autumn' if 9 <= m <= 11 else 'winter'
        chk(w0["auto"] and w0["s"] == exp_s and w0["off"] == "warm/sun/clear/snow", "A8 关实时后按节气当季：%s，天候表 %s" % (w0["s"], w0["off"]))
        await ev("() => __dao.DayNight.setPhase('day', true)"); await page.wait_for_timeout(500)
'''
s = s[:i0] + A_NEW + s[i1:]

H_BLOCK = '''
        # ---------- H 实时生态 Live ----------
        await ev("() => { __dao.setZone('country'); __dao.Seasons.setSeason('summer', true); __dao.Weather.setAuto(true); }"); await page.wait_for_timeout(1600)
        # H1 日出日落算法（梅州：夏至日出~5:29 日落~19:04；冬至日出~6:55 日落~17:33）
        st = await ev("() => ({ s:__dao.Live.sunTimes(new Date(2026,5,21)), w:__dao.Live.sunTimes(new Date(2026,11,22)) })")
        chk(5.0 < st["s"]["rise"] < 5.9 and 18.7 < st["s"]["set"] < 19.4, "H1a 夏至日出 %.2f 日落 %.2f" % (st["s"]["rise"], st["s"]["set"]))
        chk(6.6 < st["w"]["rise"] < 7.3 and 17.2 < st["w"]["set"] < 17.9, "H1b 冬至日出 %.2f 日落 %.2f" % (st["w"]["rise"], st["w"]["set"]))
        # H2 WMO 码 → 七候
        mp = await ev("() => ({ a:__dao.Live.mapCode(0,'winter'), b:__dao.Live.mapCode(0,'summer'), c:__dao.Live.mapCode(3,'winter'), d:__dao.Live.mapCode(61,'summer'), e:__dao.Live.mapCode(73,'winter'), f:__dao.Live.mapCode(95,'autumn'), g:__dao.Live.mapCode(2,'winter',30), h:__dao.Live.mapCode(1,'winter') })")
        chk(mp == {"a":"warm","b":"sun","c":"overcast","d":"rain","e":"snow","f":"rain","g":"wind","h":"warm"}, "H2 天气码映射：%s" % json.dumps(mp, ensure_ascii=False))
        # H3 现实钟点 → 晨/昼/暮/夜（按真实日出 06:55 日落 17:33）
        for hh, ep in [(6.5, "dawn"), (12.0, "day"), (17.5, "dusk"), (22.0, "night")]:
            await ev("(hh) => __dao.Live.setMock({hour:hh, sunrise:'06:55', sunset:'17:33', weather:'clear', temp:26, wind:6})", hh); await page.wait_for_timeout(350)
            r3 = await ev("() => ({ p:__dao.DayNight.cur(), a:__dao.DayNight.auto(), lp:__dao.Live.state().phase })")
            chk(r3["p"] == ep == r3["lp"] and r3["a"], "H3 %s→时辰 %s（Live %s auto=%s）" % (hh, ep, r3["lp"], r3["a"]))
        # H4 现实天气码 → 游戏天候（白天）
        for wk, exp in [("rain", "rain"), ("snow", "snow"), ("overcast", "overcast"), ("clear", "clear")]:
            await ev("(w) => __dao.Live.setMock({hour:12, sunrise:'06:55', sunset:'17:33', weather:w, temp:(w==='snow'?0:20), wind:6})", wk); await page.wait_for_timeout(500)
            r4 = await ev("() => ({ w:__dao.Weather.cur(), a:__dao.Weather.auto(), s:__dao.Weather.state() })")
            chk(r4["w"] == exp and r4["a"], "H4 现实天候 %s → 游戏 %s（auto=%s）" % (wk, r4["w"], r4["a"]))
        # H5 夜里现实为晴/暖阳 → 游戏不烈日
        await ev("() => __dao.Live.setMock({hour:22, sunrise:'06:55', sunset:'17:33', weather:'sun'})"); await page.wait_for_timeout(500)
        r5 = await ev("() => ({ w:__dao.Weather.cur(), p:__dao.DayNight.cur() })")
        chk(r5["p"] == "night" and r5["w"] == "clear", "H5 夜·烈日→改晴：%s / %s" % (r5["p"], r5["w"]))
        # H6 现实风力 → 风势加成
        await ev("() => { __dao.Live.setMock({hour:12, weather:'clear', wind:4}); }"); await page.wait_for_timeout(300)
        wA = await ev("() => ({ k:__dao.Weather.state().wind, m:__dao.Live.state().windMul })")
        await ev("() => { __dao.Live.setMock({hour:12, weather:'clear', wind:40}); }"); await page.wait_for_timeout(300)
        wB = await ev("() => ({ k:__dao.Weather.state().wind, m:__dao.Live.state().windMul })")
        chk(wB["m"] > 1.8 and wB["k"] > wA["k"] * 1.7, "H6 大风加成：风4→%s(×%.2f)，风40→%s(×%.2f)" % (wA["k"], wA["m"], wB["k"], wB["m"]))
        # H7 同步开关：键盘 I / 点实时条
        await page.keyboard.press("i"); await page.wait_for_timeout(400)
        t1 = await ev("() => ({ e:__dao.Live.state().enabled, cls:document.getElementById('liveBar').className, txt:document.getElementById('liveTxt').textContent })")
        chk((not t1["e"]) and "off" in t1["cls"] and "手动" in t1["txt"], "H7a 按 I 关同步：enabled=%s class=%s" % (t1["e"], t1["cls"]))
        await page.click("#liveBar"); await page.wait_for_timeout(400)
        t2 = await ev("() => ({ e:__dao.Live.state().enabled, cls:document.getElementById('liveBar').className })")
        chk(t2["e"] and "off" not in t2["cls"], "H7b 点实时条开同步：enabled=%s" % t2["e"])

        # ---------- I 形象随生态 EcoLook ----------
        def eco():
            return ev("() => __dao.EcoLook.probe()")
        await ev("() => { __dao.setZone('country'); __dao.Seasons.setSeason('summer', true); __dao.Live.setMock({hour:12, sunrise:'06:55', sunset:'17:33', weather:'clear', temp:29, wind:6}); }"); await page.wait_for_timeout(900)
        e1 = await eco()
        chk(e1["hat"] and (not e1["umbrella"]) and (not e1["scarf"]) and (not e1["lantern"]), "I1 夏·晴·昼·29℃ → 草帽")
        await ev("() => __dao.Live.setMock({hour:12, sunrise:'06:55', sunset:'17:33', weather:'rain', temp:22, wind:10})"); await page.wait_for_timeout(800)
        e2 = await eco()
        chk(e2["umbrella"] and e2["umbrellaMat"] == "青绿" and (not e2["hat"]) and e2["grp"], "I2 夏·雨 → 青油纸伞、收草帽")
        await ev("() => { __dao.Seasons.setSeason('winter', true); __dao.Live.setMock({hour:12, sunrise:'06:55', sunset:'17:33', weather:'snow', temp:-1, wind:6}); }"); await page.wait_for_timeout(1500)
        e3 = await eco()
        chk(e3["umbrella"] and e3["umbrellaMat"] == "朱红" and e3["scarf"] and (not e3["hat"]), "I3 冬·雪·-1℃ → 朱红伞 + 红围巾")
        await ev("() => { __dao.Seasons.setSeason('autumn', true); __dao.Live.setMock({hour:22, sunrise:'06:55', sunset:'17:33', weather:'clear', temp:6, wind:6}); }"); await page.wait_for_timeout(1500)
        e4 = await eco()
        chk(e4["scarf"] and e4["lantern"] and e4["light"] and (not e4["umbrella"]) and (not e4["hat"]), "I4 秋·夜·6℃ → 提灯（点光源）+ 围巾")
        await ev("() => __dao.Live.setMock({hour:12, sunrise:'06:55', sunset:'17:33', weather:'clear', temp:20, wind:6})"); await page.wait_for_timeout(800)
        e5 = await eco()
        chk((not e5["lantern"]) and (not e5["scarf"]) and (not e5["umbrella"]) and (not e5["hat"]) and (not e5["grp"]), "I5 秋·昼·20℃ → 配件全收")
        await ev("() => __dao.Live.setMock({hour:12, weather:'clear', temp:20})"); await page.wait_for_timeout(300)
        pl = await ev("() => ({ px:+__dao.player.x.toFixed(2), pz:+__dao.player.z.toFixed(2), yaw:+__dao.look.yaw.toFixed(2) })")
        await ev("() => { __dao.Live.setMock({hour:22, weather:'clear', temp:20}); }"); await page.wait_for_timeout(700)
        e6 = await ev("() => ({ p:__dao.EcoLook.probe(), px:+__dao.player.x.toFixed(2), pz:+__dao.player.z.toFixed(2), yaw:+__dao.look.yaw.toFixed(2) })")
        chk(abs(e6["p"]["pos"][0] - pl["px"]) < 0.05 and abs(e6["p"]["pos"][2] - pl["pz"]) < 0.05 and abs(e6["p"]["yaw"] - pl["yaw"]) < 0.05, "I6 配件跟随主角：pos %s ≈ (%s,%s) yaw %s" % (e6["p"]["pos"], pl["px"], pl["pz"], e6["p"]["yaw"]))
        await ev("() => __dao.setZone('rain')"); await page.wait_for_timeout(1800)
        e7 = await eco()
        chk(e7["umbrella"] and e7["umbrellaMat"] == "青绿" and e7["lantern"], "I7 雨隘（常年夜雨）→ 撑伞 + 提灯")
        await ev("() => { __dao.Live.setMock({enabled:false}); __dao.setZone('country'); }"); await page.wait_for_timeout(1200)

        chk(len(errs) == 0, "G1 无脚本报错（%d）" % len(errs))
'''
rep('        chk(len(errs) == 0, "G1 无脚本报错（%d）" % len(errs))\n', H_BLOCK)

io.open(os.path.join(D, '_test_v43.py'), 'w', encoding='utf-8', newline='\n').write(s)
print('WROTE _test_v43.py', len(s))