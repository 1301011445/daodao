# 程序版本：v1.0 | 2026-12-18 | 纯标准库 CDP 客户端：连已开的 Chrome(remote-debugging)，读页面文本/截图/点击/输入
# 用法：
#   chrome.exe --remote-debugging-port=9333 --user-data-dir=F:\Daodao\.local\chrome_xy
#   python cdp.py list
#   python cdp.py text  <port> [tabIndex]
#   python cdp.py shot  <port> <out.png> [tabIndex]
#   python cdp.py goto  <port> <url> [tabIndex]
#   python cdp.py eval  <port> "<js>" [tabIndex]
#   python cdp.py click <port> "<cssSelector>" [tabIndex]
#   python cdp.py fill  <port> "<cssSelector>" "文本" [tabIndex]
#   python cdp.py key   <port> "Enter" [tabIndex]
import base64, json, os, socket, struct, sys, time, urllib.request

class WS:
    def __init__(self, url, timeout=20):
        assert url.startswith('ws://')
        rest = url[5:]
        hostport, path = rest.split('/', 1)
        path = '/' + path
        host, port = hostport.split(':')
        self.s = socket.create_connection((host, int(port)), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        req = ("GET %s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n") % (path, hostport, key)
        self.s.sendall(req.encode())
        buf = b''
        while b'\r\n\r\n' not in buf:
            buf += self.s.recv(4096)
        head, _, self.buf = buf.partition(b'\r\n\r\n')
        if b' 101 ' not in head.split(b'\r\n')[0]:
            raise RuntimeError('handshake failed: ' + head.decode('latin1')[:200])
        self.mid = 0

    def _send_frame(self, payload, opcode=1):
        b = payload if isinstance(payload, bytes) else payload.encode()
        n = len(b)
        hdr = bytearray([0x80 | opcode])
        mask = os.urandom(4)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126); hdr += struct.pack('>H', n)
        else:
            hdr.append(0x80 | 127); hdr += struct.pack('>Q', n)
        hdr += mask
        self.s.sendall(bytes(hdr) + bytes(x ^ mask[i % 4] for i, x in enumerate(b)))

    def _recv_exact(self, n):
        while len(self.buf) < n:
            chunk = self.s.recv(65536)
            if not chunk:
                raise RuntimeError('socket closed')
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv_msg(self):
        while True:
            b1, b2 = self._recv_exact(2)
            op = b1 & 0x0F
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack('>H', self._recv_exact(2))[0]
            elif ln == 127:
                ln = struct.unpack('>Q', self._recv_exact(8))[0]
            payload = self._recv_exact(ln)
            if op == 8:
                raise RuntimeError('closed by peer')
            if op == 9:
                self._send_frame(payload, opcode=10); continue
            if op in (1, 2):
                return payload.decode('utf-8', 'replace')

    def call(self, method, params=None, timeout=30):
        self.mid += 1
        mid = self.mid
        self._send_frame(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
        t0 = time.time()
        while time.time() - t0 < timeout:
            msg = json.loads(self.recv_msg())
            if msg.get('id') == mid:
                if 'error' in msg:
                    raise RuntimeError(json.dumps(msg['error'], ensure_ascii=False))
                return msg.get('result', {})
        raise RuntimeError('timeout waiting %s' % method)

def targets(port):
    with urllib.request.urlopen('http://127.0.0.1:%d/json/list' % port, timeout=8) as r:
        return json.loads(r.read().decode('utf-8'))

def pick(port, idx=0):
    ts = [t for t in targets(port) if t.get('type') == 'page']
    if not ts:
        raise RuntimeError('no page target')
    t = ts[idx]
    return t, WS(t['webSocketDebuggerUrl'])

def js(ws, expr):
    r = ws.call('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
    if r.get('exceptionDetails'):
        raise RuntimeError(json.dumps(r['exceptionDetails'], ensure_ascii=False)[:400])
    return r['result'].get('value')

def page_text(ws):
    expr = r"""(() => {
      const t = document.body ? document.body.innerText : '';
      return t;
    })()"""
    return js(ws, expr)

def main():
    if len(sys.argv) < 2:
        print(__doc__ or 'usage: cdp.py <cmd>'); return 1
    cmd = sys.argv[1]
    if cmd == 'list':
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 9333
        for i, t in enumerate(targets(port)):
            print(i, t.get('type'), '|', t.get('title'), '|', t.get('url'))
        return 0
    port = int(sys.argv[2])
    if cmd == 'text':
        idx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        t, ws = pick(port, idx)
        print('URL:', t.get('url'))
        print(page_text(ws))
        return 0
    if cmd == 'shot':
        out = sys.argv[3]; idx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        t, ws = pick(port, idx)
        r = ws.call('Page.captureScreenshot', {'format': 'png'})
        with open(out, 'wb') as f:
            f.write(base64.b64decode(r['data']))
        print('SHOT|%s|%d' % (out, os.path.getsize(out)))
        return 0
    if cmd == 'goto':
        url = sys.argv[3]; idx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        t, ws = pick(port, idx)
        ws.call('Page.navigate', {'url': url})
        time.sleep(0.5)
        return 0
    if cmd == 'eval':
        expr = sys.argv[3]; idx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        t, ws = pick(port, idx)
        v = js(ws, expr)
        print(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
        return 0
    if cmd == 'click':
        sel = sys.argv[3]; idx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        t, ws = pick(port, idx)
        expr = "(() => { const e = document.querySelector(%s); if(!e) return 'NOELEM'; e.scrollIntoView({block:'center'}); e.click(); return 'OK'; })()" % json.dumps(sel)
        print(js(ws, expr))
        return 0
    if cmd == 'fill':
        sel = sys.argv[3]; txt = sys.argv[4]; idx = int(sys.argv[5]) if len(sys.argv) > 5 else 0
        t, ws = pick(port, idx)
        expr = ("(() => { const e = document.querySelector(%s); if(!e) return 'NOELEM';"
                "e.focus(); const d = Object.getOwnPropertyDescriptor(e.__proto__, 'value');"
                "if(d&&d.set){d.set.call(e, %s);} else {e.value = %s;}"
                "e.dispatchEvent(new Event('input',{bubbles:true}));"
                "e.dispatchEvent(new Event('change',{bubbles:true})); return 'OK'; })()") % (json.dumps(sel), json.dumps(txt), json.dumps(txt))
        print(js(ws, expr))
        return 0
    if cmd == 'key':
        key = sys.argv[3]; idx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        t, ws = pick(port, idx)
        for typ in ('keyDown', 'keyUp'):
            ws.call('Input.dispatchKeyEvent', {'type': typ, 'key': key, 'code': key,
                                               'windowsVirtualKeyCode': 13 if key == 'Enter' else 0,
                                               'nativeVirtualKeyCode': 13 if key == 'Enter' else 0})
        print('KEY|' + key)
        return 0
    print('unknown cmd ' + cmd)
    return 1

if __name__ == '__main__':
    sys.exit(main())