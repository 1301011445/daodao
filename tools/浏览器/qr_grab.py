# 取登录页二维码：用 CDP 截取 canvas 元素区域（canvas 被跨域污染，不能 toDataURL）
import base64, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import pick, js

port = int(sys.argv[1]) if len(sys.argv) > 1 else 9333
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ['TEMP'], 'qr.png')

t, ws = pick(port, 0)
rect = js(ws, "(() => { const c = document.querySelector('canvas'); if(!c) return null; const r = c.getBoundingClientRect(); return {x:r.x, y:r.y, w:r.width, h:r.height}; })()")
if not rect:
    print('NO_CANVAS'); sys.exit(1)
# 提高设备像素比，让二维码按真实像素渲染（原 canvas 264px，显示仅 148px）
try:
    ws.call('Emulation.setDeviceMetricsOverride', {
        'width': 1280, 'height': 800, 'deviceScaleFactor': 3, 'mobile': False})
    import time as _t
    _t.sleep(1.0)
    rect = js(ws, "(() => { const c = document.querySelector('canvas'); if(!c) return null; const r = c.getBoundingClientRect(); return {x:r.x, y:r.y, w:r.width, h:r.height}; })()") or rect
except Exception as e:
    print('dpr_warn=' + str(e)[:80])
r = ws.call('Page.captureScreenshot', {'format': 'png', 'clip': {
    'x': max(0, rect['x'] - 4), 'y': max(0, rect['y'] - 4),
    'width': rect['w'] + 8, 'height': rect['h'] + 8, 'scale': 1}})
try:
    ws.call('Emulation.clearDeviceMetricsOverride')
except Exception:
    pass
with open(out, 'wb') as f:
    f.write(base64.b64decode(r['data']))
print('QR|%s|%d|rect=%.0fx%.0f' % (out, os.path.getsize(out), rect['w'], rect['h']))