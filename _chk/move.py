import ctypes, ctypes.wintypes as wt, time
u=ctypes.windll.user32; u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
h=22545690
r=wt.RECT(); u.GetWindowRect(h,ctypes.byref(r)); print('before',r.left,r.top,r.right,r.bottom)
u.SetWindowPos(h,0,1200,350,0,0,0x0001|0x0004|0x0010)
for i in range(4):
    time.sleep(1); u.GetWindowRect(h,ctypes.byref(r)); print(i,r.left,r.top,r.right,r.bottom)
