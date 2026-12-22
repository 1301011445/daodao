# -*- coding: utf-8 -*-
# v4.3 实时生态 Live + 形象随生态 EcoLook + v4.2 昼夜/湖畔/天候回归 功能自检（Edge 无头）
import os, asyncio, datetime, json
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

def lum(hx):
    r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    return 0.299 * r + 0.587 * g + 0.114 * b

async def main():
    ok, bad = [], []
    def chk(c, tag): (ok if c else bad).append(tag)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox","--ignore-gpu-blocklist"])
        page = await b.new_page(viewport={"width": 1280, "height": 760})
        errs = []
        page.on("pageerror", lambda e: errs.append("[pageerror] " + str(e)[:300]))
        page.on("console", lambda m: errs.append("[console] " + m.text[:200]) if m.type == "error" else None)
        await page.goto(Path(os.path.join(HERE, "万象世界_v43.html")).as_uri(), timeout=180000)
        await page.wait_for_function("window.__dao && window.__dao.Seasons && window.__dao.Weather && window.__dao.DayNight && window.__dao.World && window.__dao.Live && window.__dao.EcoLook", timeout=90000)
        await page.wait_for_timeout(1000)
        ev = page.evaluate
        # ---------- A 初始态：实时生态已接入 ----------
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

        # ---------- B 天候回归（白天） ----------
        await ev("() => __dao.setZone('country')"); await page.wait_for_timeout(3800)
        p_w = await ev("() => __dao.Weather.probe()")
        await ev("() => __dao.Seasons.setSeason('summer', true)"); await page.wait_for_timeout(1500)
        p_s = await ev("() => ({ p:__dao.Weather.probe(), w:__dao.Weather.cur(), auto:__dao.Weather.auto() })")
        chk(p_s["p"]["skyTop"] != p_w["skyTop"] and p_s["p"]["skyBot"] != p_w["skyBot"], "B1 换季天空跟随：%s→%s" % (p_w["skyTop"], p_s["p"]["skyTop"]))
        chk(p_s["auto"] and p_s["w"] == "sun", "B2 随天时跟着换季：夏→烈日（%s auto=%s）" % (p_s["w"], p_s["auto"]))
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(700)
        N = await ev("() => ({ p:__dao.Weather.probe(), s:__dao.Weather.state() })")
        chk(not N["s"]["sun"] and not N["s"]["rain"] and not N["s"]["snow"] and N["s"]["clouds"] == 9, "B3 夏·晴：无太阳/雨/雪，薄云 %d" % N["s"]["clouds"])
        res = {}
        for w in ["warm","sun","overcast","wind","rain","snow"]:
            await ev("(w) => __dao.Weather.setWeather(w, true)", w); await page.wait_for_timeout(650)
            res[w] = await ev("() => ({ p:__dao.Weather.probe(), s:__dao.Weather.state() })")
        chk(res["sun"]["s"]["sun"] and res["sun"]["s"]["clouds"] == 5 and res["sun"]["p"]["moonI"] > N["p"]["moonI"] * 1.3 and res["sun"]["p"]["fogD"] < N["p"]["fogD"], "B4 烈日：太阳显影、光强×%.2f、雾×%.2f" % (res["sun"]["p"]["moonI"] / N["p"]["moonI"], res["sun"]["p"]["fogD"] / N["p"]["fogD"]))
        chk(res["overcast"]["s"]["clouds"] == 16 and not res["overcast"]["s"]["sun"] and res["overcast"]["p"]["moonI"] < N["p"]["moonI"] * 0.5 and res["overcast"]["p"]["fogD"] > N["p"]["fogD"] * 1.4, "B5 阴：满云 16、日光×%.2f、雾×%.2f" % (res["overcast"]["p"]["moonI"] / N["p"]["moonI"], res["overcast"]["p"]["fogD"] / N["p"]["fogD"]))
        chk(res["rain"]["s"]["clouds"] == 16 and res["rain"]["s"]["rain"] and res["rain"]["p"]["fogD"] > N["p"]["fogD"] * 1.7, "B6 雨：云 16 + 雨丝 + 雾×%.2f" % (res["rain"]["p"]["fogD"] / N["p"]["fogD"]))
        chk(res["snow"]["s"]["snow"] and res["snow"]["s"]["clouds"] == 15, "B7 雪：雪片 + 云 15 top=%s" % res["snow"]["p"]["skyTop"])
        chk(res["wind"]["s"]["wind"] >= 3.8 and res["wind"]["s"]["clouds"] == 14 and res["wind"]["s"]["sun"], "B8 风：风强 %.2f、云 14" % res["wind"]["s"]["wind"])
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(600)
        C = await ev("() => __dao.Weather.probe()")
        chk(C["skyTop"] == N["p"]["skyTop"] and C["fogD"] == N["p"]["fogD"] and C["moonI"] == N["p"]["moonI"] and C["ambI"] == N["p"]["ambI"], "B9 晴恢复中性基线（sky %s）" % C["skyTop"])

        # ---------- C 昼夜：夏·乡道·晴 ----------
        D0 = await ev("() => ({ p:__dao.Weather.probe(), s:__dao.Weather.state(), d:__dao.DayNight.state() })")
        chk(D0["d"]["phase"] == "day" and (not D0["d"]["stars"]) and (not D0["d"]["moon"]) and (not D0["s"]["sun"]), "C1 昼：无星无月，晴日不出光斑")
        await ev("() => __dao.DayNight.setPhase('dawn', true)"); await page.wait_for_timeout(700)
        DA = await ev("() => ({ p:__dao.Weather.probe(), s:__dao.Weather.state(), d:__dao.DayNight.state() })")
        chk(DA["p"]["skyTop"] != D0["p"]["skyTop"] and DA["p"]["skyBot"] != D0["p"]["skyBot"], "C2 晨：天色改（%s→%s / %s→%s）" % (D0["p"]["skyTop"], DA["p"]["skyTop"], D0["p"]["skyBot"], DA["p"]["skyBot"]))
        chk(DA["s"]["sun"] and (not DA["d"]["stars"]) and (not DA["d"]["moon"]) and DA["p"]["moonI"] < D0["p"]["moonI"] * 0.95, "C3 晨：低日暖橙光斑在、星月未出、光强×%.2f" % (DA["p"]["moonI"] / D0["p"]["moonI"]))
        chk(int(DA["p"]["amb"][0:2], 16) > int(DA["p"]["amb"][4:6], 16), "C4 晨：环境光偏暖 amb=%s" % DA["p"]["amb"])
        await ev("() => __dao.DayNight.setPhase('dusk', true)"); await page.wait_for_timeout(700)
        DU = await ev("() => ({ p:__dao.Weather.probe(), s:__dao.Weather.state(), d:__dao.DayNight.state() })")
        chk(DU["p"]["skyTop"] != D0["p"]["skyTop"] and DU["p"]["skyTop"] != DA["p"]["skyTop"] and DU["s"]["sun"] and DU["p"]["moonI"] < D0["p"]["moonI"] * 0.95, "C5 暮：天色与晨不同、日斑仍在、光强×%.2f（top %s vs 晨 %s）" % (DU["p"]["moonI"] / D0["p"]["moonI"], DU["p"]["skyTop"], DA["p"]["skyTop"]))
        chk(lum(DU["p"]["skyBot"]) < lum(D0["p"]["skyBot"]), "C6 暮：地色暖暗 bot %s→%s" % (D0["p"]["skyBot"], DU["p"]["skyBot"]))
        await ev("() => __dao.DayNight.setPhase('night', true)"); await page.wait_for_timeout(800)
        NI = await ev("() => ({ p:__dao.Weather.probe(), s:__dao.Weather.state(), d:__dao.DayNight.state(), amb:__dao.Amb.style({}) })")
        chk(NI["d"]["stars"] and NI["d"]["moon"] and (not NI["s"]["sun"]), "C7 夜：星野+月轮出现，太阳光斑收起")
        chk(lum(NI["p"]["skyTop"]) < 0x45 and lum(NI["p"]["skyBot"]) < 0x55, "C8 夜：天色深蓝 top=%s bot=%s" % (NI["p"]["skyTop"], NI["p"]["skyBot"]))
        chk(NI["p"]["moonI"] < D0["p"]["moonI"] * 0.6 and NI["p"]["ambI"] < D0["p"]["ambI"] * 0.6, "C9 夜：月光×%.2f、环境光×%.2f" % (NI["p"]["moonI"] / D0["p"]["moonI"], NI["p"]["ambI"] / D0["p"]["ambI"]))
        chk(NI["p"]["fogD"] > D0["p"]["fogD"] * 1.05, "C10 夜：雾更浓 ×%.2f" % (NI["p"]["fogD"] / D0["p"]["fogD"]))
        # 夜里选烈日 → 自动改晴
        await ev("() => __dao.Weather.setWeather('sun')"); await page.wait_for_timeout(500)
        wco = await ev("() => ({ w:__dao.Weather.cur(), s:__dao.Weather.state() })")
        chk(wco["w"] == "clear" and (not wco["s"]["sun"]), "C11 夜里点烈日→改晴（%s）" % wco["w"])
        # 夜 + 阴 / 雨 / 雪：星月收起，天候正常
        await ev("() => __dao.Weather.setWeather('overcast', true)"); await page.wait_for_timeout(600)
        no = await ev("() => ({ d:__dao.DayNight.state(), s:__dao.Weather.state() })")
        chk((not no["d"]["stars"]) and (not no["d"]["moon"]) and no["s"]["clouds"] == 16, "C12 夜·阴：星月隐、暗云 16")
        await ev("() => __dao.Weather.setWeather('rain', true)"); await page.wait_for_timeout(600)
        nr = await ev("() => ({ d:__dao.DayNight.state(), s:__dao.Weather.state(), p:__dao.Weather.probe() })")
        chk((not nr["d"]["stars"]) and nr["s"]["rain"] and nr["p"]["fogD"] > NI["p"]["fogD"] * 1.4, "C13 夜·雨：雨丝起、雾×%.2f" % (nr["p"]["fogD"] / NI["p"]["fogD"]))
        await ev("() => __dao.Weather.setWeather('snow', true)"); await page.wait_for_timeout(600)
        ns = await ev("() => ({ d:__dao.DayNight.state(), s:__dao.Weather.state() })")
        chk((not ns["d"]["stars"]) and ns["s"]["snow"] and ns["s"]["clouds"] == 15, "C14 夜·雪：雪片+云 15")
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(500)
        # 回昼：精确恢复基线
        await ev("() => __dao.DayNight.setPhase('day', true)"); await page.wait_for_timeout(700)
        D1 = await ev("() => ({ p:__dao.Weather.probe(), d:__dao.DayNight.state(), s:__dao.Weather.state() })")
        chk(D1["p"]["skyTop"] == D0["p"]["skyTop"] and D1["p"]["fogD"] == D0["p"]["fogD"] and D1["p"]["moonI"] == D0["p"]["moonI"] and D1["p"]["ambI"] == D0["p"]["ambI"] and (not D1["d"]["stars"]) and (not D1["d"]["moon"]), "C15 夜→昼：天色/雾/灯精确还原基线")
        # 键盘 U / 点按钮 / 随现实
        await page.keyboard.press("u"); await page.wait_for_timeout(500)
        u1 = await ev("() => ({ p:__dao.DayNight.cur(), a:__dao.DayNight.auto() })")
        chk(u1["p"] == "dusk" and (not u1["a"]), "C16 按 U：昼→暮（%s auto=%s）" % (u1["p"], u1["a"]))
        await page.click("#dnBar button[data-p='night']"); await page.wait_for_timeout(600)
        u2 = await ev("() => __dao.DayNight.cur()")
        chk(u2 == "night", "C17 点「夜」按钮生效（%s）" % u2)
        await page.click("#dnBar button[data-p='_auto']"); await page.wait_for_timeout(600)
        u3 = await ev("() => ({ p:__dao.DayNight.cur(), a:__dao.DayNight.auto(), h:(new Date().getHours()+new Date().getMinutes()/60) })")
        h = u3["h"]; ep = 'dawn' if 5 <= h < 8 else 'day' if 8 <= h < 17 else 'dusk' if 17 <= h < 20 else 'night'
        chk(u3["a"] and u3["p"] == ep, "C18 点「随现实」：%s → %s" % (ep, u3["p"]))

        # ---------- D 夜底场景：城镇 / 异域 也能变白昼 ----------
        await ev("() => __dao.setZone('town')"); await page.wait_for_timeout(3600)
        await ev("() => { __dao.Weather.setWeather('clear', true); __dao.DayNight.setPhase('night', true); }"); await page.wait_for_timeout(800)
        tn = await ev("() => ({ p:__dao.Weather.probe(), d:__dao.DayNight.state(), s:__dao.Weather.state() })")
        await ev("() => __dao.DayNight.setPhase('day', true)"); await page.wait_for_timeout(800)
        td = await ev("() => ({ p:__dao.Weather.probe(), d:__dao.DayNight.state(), s:__dao.Weather.state() })")
        chk(tn["d"]["stars"] and tn["d"]["moon"], "D1 城镇·夜：星月可见")
        chk(lum(td["p"]["skyTop"]) > lum(tn["p"]["skyTop"]) + 30 and td["p"]["moonI"] > tn["p"]["moonI"] * 1.6 and td["p"]["ambI"] > tn["p"]["ambI"] * 1.1, "D2 城镇·昼：提亮 top %s→%s(亮度%.0f→%.0f)、光强×%.2f、环境×%.2f" % (tn["p"]["skyTop"], td["p"]["skyTop"], lum(tn["p"]["skyTop"]), lum(td["p"]["skyTop"]), td["p"]["moonI"] / tn["p"]["moonI"], td["p"]["ambI"] / tn["p"]["ambI"]))
        chk((not td["d"]["stars"]) and (not td["d"]["moon"]) and td["s"]["sun"], "D3 城镇·昼：星月收、日斑出")
        await ev("() => __dao.DayNight.setPhase('dusk', true)"); await page.wait_for_timeout(700)
        tk = await ev("() => ({ p:__dao.Weather.probe(), d:__dao.DayNight.state() })")
        chk(tk["p"]["skyTop"] != tn["p"]["skyTop"] and tk["p"]["skyTop"] != td["p"]["skyTop"], "D4 城镇·暮：暖紫天光（top %s）" % tk["p"]["skyTop"])
        await ev("() => __dao.DayNight.setPhase('night', true)"); await page.wait_for_timeout(700)
        tn2 = await ev("() => __dao.Weather.probe()")
        chk(tn2["skyTop"] == tn["p"]["skyTop"] and tn2["moonI"] == tn["p"]["moonI"], "D5 城镇·夜回到原夜景基线")
        await ev("() => __dao.setZone('exotic')"); await page.wait_for_timeout(3600)
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(500)
        exn = await ev("() => ({ p:__dao.Weather.probe(), d:__dao.DayNight.state() })")
        await ev("() => __dao.DayNight.setPhase('day', true)"); await page.wait_for_timeout(700)
        exd = await ev("() => ({ p:__dao.Weather.probe(), d:__dao.DayNight.state() })")
        chk(lum(exd["p"]["skyTop"]) > lum(exn["p"]["skyTop"]) + 25 and exn["d"]["stars"] and (not exd["d"]["stars"]), "D6 异域 昼/夜天色不同 top %s→%s、夜有星" % (exn["p"]["skyTop"], exd["p"]["skyTop"]))

        # ---------- E 雨隘不受影响 ----------
        await ev("() => { __dao.DayNight.setPhase('night', true); __dao.setZone('rain'); }"); await page.wait_for_timeout(1600)
        rs = await ev("() => ({ w:__dao.Weather.state(), d:__dao.DayNight.state() })")
        chk((not rs["d"]["stars"]) and (not rs["d"]["moon"]) and (not rs["w"]["rain"]) and rs["w"]["clouds"] == 0, "E1 雨隘：昼夜不插手，天候特效仍关")

        # ---------- F 新场景「湖畔」 ----------
        await ev("() => { __dao.DayNight.setPhase('day', true); __dao.Seasons.setSeason('spring', true); __dao.setZone('lake'); }"); await page.wait_for_timeout(3800)
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(700)
        lk = await ev("""() => { var W=__dao.World, l=W.list(), i=-1; for(var k=0;k<l.length;k++) if(l[k].key==='lake') i=k;
            var inf=W.info(i), root=inf.root, shim=0, wave=0, tr=0, br=0, meshes=0;
            root.traverse(function(o){ if(o.isMesh) meshes++; if(o.userData && o.userData.shimmer) shim++; if(o.userData && o.userData.wave) wave++; if(o.userData && o.userData.tree) tr++; });
            return { i:i, name:inf.name, desc:inf.desc, root:!!root, shim:shim, wave:wave, trees:tr, meshes:meshes, amb:__dao.Amb.cur(), st:__dao.Seasons.state(), ws:__dao.Weather.state() }; }""")
        chk(lk["i"] == 12 and lk["name"] == "湖畔" and lk["root"] and lk["shim"] >= 1 and lk["wave"] >= 1 and lk["trees"] >= 5, "F1 湖畔建成：第13景、水面反射 %d、波动 %d、树 %d、网格 %d" % (lk["shim"], lk["wave"], lk["trees"], lk["meshes"]))
        chk(lk["amb"] == "lake" and lk["st"]["zone"] == "lake" and lk["st"]["trees"] >= 5, "F2 湖畔氛围粒子与季相登记：amb=%s trees=%d" % (lk["amb"], lk["st"]["trees"]))
        await ev("() => __dao.Weather.setWeather('sun', true)"); await page.wait_for_timeout(700)
        ls = await ev("() => __dao.Weather.state()")
        chk(ls["sun"] and ls["clouds"] == 5 and (not ls["dark"]), "F3 湖畔·夏烈日：太阳显影、云 %d" % ls["clouds"])
        # 水波在动
        w0 = await ev("""() => { var l=__dao.World.list(), i=0; for(var k=0;k<l.length;k++) if(l[k].key==='lake') i=k; var wm=null; __dao.World.info(i).root.traverse(function(o){ if(!wm && o.userData && o.userData.wave) wm=o; }); var a=wm.geometry.attributes.position.array, s=0; for(var j=0;j<a.length;j+=97) s+=a[j]; return s; }""")
        await page.wait_for_timeout(900)
        w1 = await ev("""() => { var l=__dao.World.list(), i=0; for(var k=0;k<l.length;k++) if(l[k].key==='lake') i=k; var wm=null; __dao.World.info(i).root.traverse(function(o){ if(!wm && o.userData && o.userData.wave) wm=o; }); var a=wm.geometry.attributes.position.array, s=0; for(var j=0;j<a.length;j+=97) s+=a[j]; return s; }""")
        chk(abs(w1 - w0) > 1e-4, "F4 湖面起伏在动 Δ=%.4f" % (w1 - w0))
        # 湖畔·冬：落叶树露枝 + 岸地变白
        await ev("() => __dao.Seasons.setSeason('winter', true)"); await page.wait_for_timeout(1500)
        lw = await ev("""() => { var l=__dao.World.list(), i=0; for(var k=0;k<l.length;k++) if(l[k].key==='lake') i=k; var br=0, sn=0; __dao.World.info(i).root.traverse(function(o){ if(o.userData && o.userData.tree){ if(o.userData.tree.br.visible) br++; if(o.userData.tree.snow.visible) sn++; } }); return { br:br, sn:sn }; }""")
        chk(lw["br"] >= 1, "F5 湖畔·冬：落叶树露光枝 %d 株、常绿挂雪 %d 株" % (lw["br"], lw["sn"]))
        # 湖畔·夜：星月 + 时节切换
        await ev("() => { __dao.Seasons.setSeason('summer', true); __dao.DayNight.setPhase('night', true); }"); await page.wait_for_timeout(800)
        ln = await ev("() => ({ d:__dao.DayNight.state(), p:__dao.DayNight.probe() })")
        chk(ln["d"]["stars"] and ln["d"]["moon"] and int(ln["p"]["amb"][0:2], 16) < int(ln["p"]["amb"][4:6], 16), "F6 湖畔·夏夜：星月+冷调环境光 amb=%s" % ln["p"]["amb"])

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
        print("PASS", len(ok), "FAIL", len(bad))
        for t in ok: print("  OK", t)
        for t in bad: print("  XX", t)
        for e in errs[:8]: print("  ERR", e)
        await b.close()

asyncio.run(main())