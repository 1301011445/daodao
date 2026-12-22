# -*- coding: utf-8 -*-
# v4.1 天候 + 换季天空修复 功能自检（Edge 无头）
import os, asyncio, datetime, json
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

async def main():
    ok, bad = [], []
    def chk(c, tag): (ok if c else bad).append(tag)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox","--ignore-gpu-blocklist"])
        page = await b.new_page(viewport={"width": 1280, "height": 760})
        errs = []
        page.on("pageerror", lambda e: errs.append("[pageerror] " + str(e)[:300]))
        page.on("console", lambda m: errs.append("[console] " + m.text[:200]) if m.type == "error" else None)
        await page.goto(Path(os.path.join(HERE, "万象世界_v41.html")).as_uri(), timeout=180000)
        await page.wait_for_function("window.__dao && window.__dao.Seasons && window.__dao.Weather && window.__dao.World", timeout=90000)
        await page.wait_for_timeout(900)
        ev = page.evaluate
        r = await ev("""() => ({ auto:__dao.Weather.auto(), w:__dao.Weather.cur(), bar:[].map.call(document.querySelectorAll('#wxBar button'), b=>b.textContent),
            sbar:[].map.call(document.querySelectorAll('#seasonBar button'), b=>b.textContent) })""")
        m = datetime.date.today().month
        exp_s = 'spring' if 3 <= m <= 5 else 'summer' if 6 <= m <= 8 else 'autumn' if 9 <= m <= 11 else 'winter'
        exp_w = {'spring':'warm','summer':'sun','autumn':'clear','winter':'snow'}[exp_s]
        chk(r["auto"] and r["w"] == exp_w, "A1 默认随天时：%s→%s" % (exp_s, r["w"]))
        chk(r["bar"] == ["晴","暖阳","烈日","阴","风","雨","雪","随天时"], "A2 天候栏 8 键 %s" % r["bar"])
        # 进乡道
        await ev("() => __dao.setZone('country')"); await page.wait_for_timeout(3600)
        # 修 v4.0：手动换季 → 天空/雾/灯必须跟着变
        p_w = await ev("() => __dao.Weather.probe()")
        await ev("() => __dao.Seasons.setSeason('summer', true)"); await page.wait_for_timeout(1500)
        p_s = await ev("() => ({ p:__dao.Weather.probe(), w:__dao.Weather.cur(), auto:__dao.Weather.auto() })")
        chk(p_s["p"]["skyTop"] != p_w["skyTop"] and p_s["p"]["skyBot"] != p_w["skyBot"], "B1 换季天空跟随：冬 %s/%s → 夏 %s/%s" % (p_w["skyTop"], p_w["skyBot"], p_s["p"]["skyTop"], p_s["p"]["skyBot"]))
        chk(p_s["p"]["moonI"] != p_w["moonI"] and p_s["p"]["ambI"] != p_w["ambI"], "B2 换季灯跟随：moonI %.2f→%.2f ambI %.2f→%.2f" % (p_w["moonI"], p_s["p"]["moonI"], p_w["ambI"], p_s["p"]["ambI"]))
        chk(p_s["auto"] and p_s["w"] == "sun", "B3 随天时跟着换季：夏→烈日（%s auto=%s）" % (p_s["w"], p_s["auto"]))
        # 中性基线（夏·晴）
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(700)
        N = await ev("() => ({ p:__dao.Weather.probe(), s:__dao.Weather.state() })")
        chk(not N["s"]["sun"] and not N["s"]["rain"] and not N["s"]["snow"] and N["s"]["clouds"] == 9, "B4 晴：无太阳/雨/雪，薄云 %d" % N["s"]["clouds"])
        res = {}
        for w in ["warm","sun","overcast","wind","rain","snow"]:
            await ev("(w) => __dao.Weather.setWeather(w, true)", w); await page.wait_for_timeout(650)
            res[w] = await ev("() => ({ p:__dao.Weather.probe(), s:__dao.Weather.state() })")
        chk(res["sun"]["s"]["sun"] and res["sun"]["s"]["clouds"] == 5 and res["sun"]["p"]["moonI"] > N["p"]["moonI"] * 1.3 and res["sun"]["p"]["fogD"] < N["p"]["fogD"], "C1 烈日：太阳显影、光强×%.2f、雾×%.2f" % (res["sun"]["p"]["moonI"] / N["p"]["moonI"], res["sun"]["p"]["fogD"] / N["p"]["fogD"]))
        chk(res["warm"]["s"]["sun"] and res["warm"]["p"]["moonI"] > N["p"]["moonI"] and int(res["warm"]["p"]["amb"][0:2], 16) > int(res["warm"]["p"]["amb"][4:6], 16), "C2 暖阳：太阳显影、暖光 amb=%s" % res["warm"]["p"]["amb"])
        chk(res["overcast"]["s"]["clouds"] == 16 and not res["overcast"]["s"]["sun"] and res["overcast"]["p"]["moonI"] < N["p"]["moonI"] * 0.5 and res["overcast"]["p"]["fogD"] > N["p"]["fogD"] * 1.4, "C3 阴：满云 16、日光×%.2f、雾×%.2f" % (res["overcast"]["p"]["moonI"] / N["p"]["moonI"], res["overcast"]["p"]["fogD"] / N["p"]["fogD"]))
        chk(res["rain"]["s"]["clouds"] == 16 and res["rain"]["s"]["rain"] and res["rain"]["p"]["fogD"] > N["p"]["fogD"] * 1.7, "C4 雨：云 16 + 雨丝 + 雾×%.2f" % (res["rain"]["p"]["fogD"] / N["p"]["fogD"]))
        chk(res["snow"]["s"]["snow"] and res["snow"]["s"]["clouds"] == 15 and res["snow"]["p"]["skyTop"] != N["p"]["skyTop"], "C5 雪：雪片 420 枚 + 云 15 + 天灰 top=%s" % res["snow"]["p"]["skyTop"])
        chk(res["wind"]["s"]["wind"] >= 3.8 and res["wind"]["s"]["clouds"] == 14 and res["wind"]["s"]["sun"], "C6 风：风强 %.2f、云 14" % res["wind"]["s"]["wind"])
        # 风：云在走 + 树摆幅明显增大
        await ev("() => __dao.Weather.setWeather('wind', true)"); await page.wait_for_timeout(300)
        c0 = await ev("() => __dao.Weather.probe().c0x"); await page.wait_for_timeout(1300); c1 = await ev("() => __dao.Weather.probe().c0x")
        chk(abs(c1 - c0) > 0.4, "D1 风天云漂移：Δx=%.2f（1.3s）" % (c1 - c0))
        w_amp = await ev("""() => new Promise(function(res){ var mx=0, n=0; var inf=__dao.World.info(__dao.World.cur()); function tick(){ inf.root.traverse(function(o){ if(o.userData && o.userData.tree){ var a=Math.abs(o.rotation.z), b=Math.abs(o.rotation.x); if(a>mx) mx=a; if(b>mx) mx=b; } }); if(++n<6) setTimeout(tick, 140); else res(mx); } tick(); })""")
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(300)
        c_amp0 = await ev("() => __dao.Weather.probe().c0x"); await page.wait_for_timeout(1300); c_amp1 = await ev("() => __dao.Weather.probe().c0x")
        cl_amp = await ev("""() => new Promise(function(res){ var mx=0, n=0; var inf=__dao.World.info(__dao.World.cur()); function tick(){ inf.root.traverse(function(o){ if(o.userData && o.userData.tree){ var a=Math.abs(o.rotation.z), b=Math.abs(o.rotation.x); if(a>mx) mx=a; if(b>mx) mx=b; } }); if(++n<6) setTimeout(tick, 140); else res(mx); } tick(); })""")
        chk(w_amp > 0.03 and w_amp > cl_amp * 1.6, "D2 风天树摆幅 %.3f rad vs 晴天 %.3f rad" % (w_amp, cl_amp))
        chk(abs(c_amp1 - c_amp0) < abs(c1 - c0) * 0.6, "D3 晴天云慢：Δx=%.2f vs 风天 %.2f" % (c_amp1 - c_amp0, c1 - c0))
        # 晴恢复中性
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(600)
        C = await ev("() => __dao.Weather.probe()")
        chk(C["skyTop"] == N["p"]["skyTop"] and C["fogD"] == N["p"]["fogD"] and C["moonI"] == N["p"]["moonI"] and C["ambI"] == N["p"]["ambI"], "E1 晴恢复中性基线（sky %s fogD %s moonI %s）" % (C["skyTop"], C["fogD"], C["moonI"]))
        # 雨丝在动（采样雨线 y 坐标变化）—— 用状态 flag 已验；再验切到雨隘天候特效全关
        await ev("() => { __dao.Weather.setWeather('rain', true); }"); await page.wait_for_timeout(500)
        await ev("() => __dao.setZone('rain')"); await page.wait_for_timeout(1600)
        rs = await ev("() => __dao.Weather.state()")
        chk((not rs["rain"]) and (not rs["snow"]) and (not rs["sun"]) and rs["clouds"] == 0, "F1 雨隘保持夜雨：天候特效关闭 %s" % json.dumps(rs, ensure_ascii=False))
        # 回白天场景：雨恢复
        await ev("() => __dao.setZone('country')"); await page.wait_for_timeout(3600)
        rs2 = await ev("() => __dao.Weather.state()")
        chk(rs2["rain"] and rs2["clouds"] == 16, "F2 回乡道雨恢复：rain=%s clouds=%s" % (rs2["rain"], rs2["clouds"]))
        # 夜景：阴云可见但太阳不显
        await ev("() => { __dao.setZone('town'); }"); await page.wait_for_timeout(3600)
        await ev("() => __dao.Weather.setWeather('overcast', true)"); await page.wait_for_timeout(700)
        ts = await ev("() => __dao.Weather.state()")
        await ev("() => __dao.Weather.setWeather('sun', true)"); await page.wait_for_timeout(500)
        ts2 = await ev("() => __dao.Weather.state()")
        chk(ts["dark"] and ts["clouds"] > 0 and (not ts2["sun"]) and ts2["clouds"] == 0, "G1 城镇夜：阴天暗云 %d、烈日不出太阳（sun=%s clouds=%d）" % (ts["clouds"], ts2["sun"], ts2["clouds"]))
        # 键盘 Y 循环 / 点按钮 / 随天时
        await ev("() => __dao.setZone('country')"); await page.wait_for_timeout(3600)
        await ev("() => __dao.Weather.setWeather('clear', true)"); await page.wait_for_timeout(300)
        await page.keyboard.press("y"); await page.wait_for_timeout(500)
        y1 = await ev("() => __dao.Weather.cur()")
        chk(y1 == "warm", "H1 按 Y：晴→暖阳（%s）" % y1)
        await page.click("#wxBar button[data-w='rain']"); await page.wait_for_timeout(500)
        h2 = await ev("() => ({ w:__dao.Weather.cur(), rain:__dao.Weather.state().rain })")
        chk(h2["w"] == "rain" and h2["rain"], "H2 点「雨」按钮生效")
        await page.click("#wxBar button[data-w='_auto']"); await page.wait_for_timeout(600)
        h3 = await ev("() => ({ w:__dao.Weather.cur(), a:__dao.Weather.auto(), s:__dao.Seasons.cur() })")
        chk(h3["a"] and h3["w"] == {"spring":"warm","summer":"sun","autumn":"clear","winter":"snow"}[h3["s"]], "H3 点「随天时」：%s → %s" % (h3["s"], h3["w"]))
        chk(len(errs) == 0, "I1 无脚本报错（%d）" % len(errs))
        print("PASS", len(ok), "FAIL", len(bad))
        for t in ok: print("  OK", t)
        for t in bad: print("  XX", t)
        for e in errs[:8]: print("  ERR", e)
        await b.close()

asyncio.run(main())