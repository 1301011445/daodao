# -*- coding: utf-8 -*-
# v4.0 四时 功能自检（Edge 无头）
import os, asyncio
from pathlib import Path
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
async def main():
    ok, bad = [], []
    def chk(c, tag): (ok if c else bad).append(tag)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=EDGE, headless=True, args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox","--ignore-gpu-blocklist"])
        page = await b.new_page(viewport={"width": 1100, "height": 720})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:300]))
        page.on("console", lambda m: errs.append("[c] " + m.text[:200]) if m.type == "error" else None)
        await page.goto(Path(os.path.join(HERE, "万象世界_v40.html")).as_uri(), timeout=180000)
        await page.wait_for_function("window.__dao && window.__dao.Seasons", timeout=90000)
        await page.wait_for_timeout(800)
        r = await page.evaluate("""() => ({ ord:__dao.Seasons.order, cur:__dao.Seasons.cur(), auto:__dao.Seasons.auto(), st:__dao.Seasons.state(),
            bar:[].map.call(document.querySelectorAll('#seasonBar button'), function(b){ return b.textContent; }) })""")
        import datetime
        m = datetime.date.today().month
        exp = 'spring' if 3 <= m <= 5 else 'summer' if 6 <= m <= 8 else 'autumn' if 9 <= m <= 11 else 'winter'
        chk(r["cur"] == exp and r["auto"], "A1 默认随节气：%s（auto=%s）" % (r["cur"], r["auto"]))
        chk(r["bar"] == ["春","夏","秋","冬","随节气"], "A2 季节栏 5 键 %s" % r["bar"])
        # 先换季再换场景：验证 onZone 直接套用当季
        await page.evaluate("() => { __dao.setZone('temple'); __dao.Seasons.setSeason('autumn', true); }")
        await page.wait_for_timeout(3500)
        await page.evaluate("() => { __dao.setZone('country'); }")
        await page.wait_for_timeout(3500)
        r2 = await page.evaluate("""() => { var inf=__dao.World.info(__dao.curZone()), out={}; inf.root.traverse(function(o){ if(o.isMesh && o.material && o.material.color && o.material.userData.__sb!=null){ out[o.material.userData.__sb.toString(16)]=o.material.color.getHexString(); } }); return { st:__dao.Seasons.state(), col:out }; }""")
        chk(r2["col"].get("3f7a4a") == "d08a2a" and r2["col"].get("6d8a4e") == "b39a52", "B1 先秋后进乡道：树 d08a2a / 地 b39a52 → %s %s" % (r2["col"].get("3f7a4a"), r2["col"].get("6d8a4e")))
        chk(r2["st"]["season"] == "autumn" and r2["st"]["trees"] > 0, "B2 onZone 套用当季 autumn，trees=%s" % r2["st"]["trees"])
        # 冬：雪盖/光枝/地面白
        await page.evaluate("() => { __dao.Seasons.setSeason('winter', true); }")
        await page.wait_for_timeout(2500)
        r3 = await page.evaluate("""() => { var inf=__dao.World.info(__dao.curZone()), bare=0, ever=0, cols={}; inf.root.traverse(function(o){ if(o.userData && o.userData.tree){ var u=o.userData.tree; if(!u.ca.visible && u.br.visible) bare++; if(u.ca.visible && u.snow.visible) ever++; } if(o.isMesh && o.material && o.material.userData.__sb!=null) cols[o.material.userData.__sb.toString(16)]=o.material.color.getHexString(); }); return { bare:bare, ever:ever, cols:cols }; }""")
        chk(r3["bare"] > 0 and r3["ever"] > 0, "C1 冬树：光枝 %d 株 / 常绿覆雪 %d 株" % (r3["bare"], r3["ever"]))
        chk(r3["cols"].get("6d8a4e") == "e8eef2" and r3["cols"].get("7a4b3a") == "e3ebf2", "C2 冬：乡道地 e8eef2 / 屋顶雪 e3ebf2 → %s %s" % (r3["cols"].get("6d8a4e"), r3["cols"].get("7a4b3a")))
        # 键盘 T 循环 & 随节气按钮
        await page.keyboard.press("t")
        await page.wait_for_timeout(400)
        s1 = await page.evaluate("() => __dao.Seasons.cur()")
        chk(s1 == "spring", "D1 按 T 从冬→春：%s" % s1)
        await page.click("#seasonBar button[data-s='_auto']")
        await page.wait_for_timeout(400)
        s2 = await page.evaluate("() => ({ c:__dao.Seasons.cur(), a:__dao.Seasons.auto() })")
        chk(s2["c"] == exp and s2["a"], "D2 点「随节气」回到 auto/%s" % exp)
        # 春：花/新绿
        await page.evaluate("() => { __dao.Seasons.setSeason('spring', true); }")
        await page.wait_for_timeout(1800)
        await page.evaluate("() => { __dao.setZone('temple'); }")
        await page.wait_for_timeout(3500)
        r4 = await page.evaluate("""() => { var inf=__dao.World.info(__dao.curZone()), fl=0, tot=0, cols={}; inf.root.traverse(function(o){ if(o.userData && o.userData.tree){ tot++; if(o.userData.tree.fl.visible) fl++; } if(o.isMesh && o.material && o.material.userData.__sb!=null) cols[o.material.userData.__sb.toString(16)]=o.material.color.getHexString(); }); return { fl:fl, tot:tot, cols:cols }; }""")
        chk(r4["fl"] > 0 and r4["cols"].get("4c6a44") == "6c8c4e", "E1 春祠堂：开花树 %d/%d，草坪 6c8c4e → %s" % (r4["fl"], r4["tot"], r4["cols"].get("4c6a44")))
        chk(len(errs) == 0, "F1 无脚本报错（%d）" % len(errs))
        print("PASS", len(ok), "FAIL", len(bad))
        for t in ok: print("  OK", t)
        for t in bad: print("  XX", t)
        for e in errs[:6]: print("  ERR", e)
        await b.close()
asyncio.run(main())