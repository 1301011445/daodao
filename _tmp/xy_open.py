import subprocess, time, os, json, sys
from playwright.sync_api import sync_playwright
CHROME = os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")
PROF = r"F:\Daodao\_tmp\xy_prof"
PORT = 9333
subprocess.Popen([CHROME, "--user-data-dir=" + PROF, "--remote-debugging-port=%d" % PORT, "--no-first-run", "--no-default-browser-check", "--start-maximized", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(4)
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:%d" % PORT)
    ctx = b.contexts[0]
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    pg.set_viewport_size({"width": 1280, "height": 800})
    pg.goto("https://www.goofish.com/im", timeout=60000)
    pg.wait_for_timeout(8000)
    print("URL:", pg.url)
    print("TITLE:", pg.title())
    txt = pg.inner_text("body")[:1500]
    print("TEXT:", txt.replace("\n", " | ")[:1500])
    pg.screenshot(path=r"F:\Daodao\_tmp\xy_im.png")
    print("cookies goofish:", len([c for c in ctx.cookies() if "goofish" in c["domain"]]))
    # 不关浏览器，留给后续脚本复用？先退出
    b.close()