import ctypes, ctypes.wintypes as wt
u=ctypes.windll.user32
try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception as e: print('dpierr',e)
print('screen',u.GetSystemMetrics(0),u.GetSystemMetrics(1))
EnumProc=ctypes.WINFUNCTYPE(ctypes.c_bool,wt.HWND,wt.LPARAM)
res=[]
def cb(h,l):
    if not u.IsWindowVisible(h): return True
    buf=ctypes.create_unicode_buffer(256); u.GetWindowTextW(h,buf,256)
    pid=wt.DWORD(); u.GetWindowThreadProcessId(h,ctypes.byref(pid))
    cls=ctypes.create_unicode_buffer(256); u.GetClassNameW(h,cls,256)
    if buf.value=='道' or 'WindowsForms' in cls.value:
        r=wt.RECT(); u.GetWindowRect(h,ctypes.byref(r))
        ex=u.GetWindowLongW(h,-20)
        res.append((h,pid.value,buf.value,cls.value,(r.left,r.top,r.right,r.bottom),hex(ex&0xffffffff)))
    return True
u.EnumWindows(EnumProc(cb),0)
for x in res: print(x)
