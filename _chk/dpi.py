import ctypes, ctypes.wintypes as wt
u=ctypes.windll.user32
u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
print('screen',u.GetSystemMetrics(0),u.GetSystemMetrics(1),'virt',u.GetSystemMetrics(78),u.GetSystemMetrics(79))
h=15139942
try: print('dpi',u.GetDpiForWindow(h))
except Exception as e: print(e)
r=wt.RECT(); u.GetWindowRect(h,ctypes.byref(r)); print('rect',r.left,r.top,r.right,r.bottom)
# check monitor info
mi=ctypes.create_string_buffer(104); ctypes.c_uint32.from_buffer(mi,0).value=104
u.GetMonitorInfoW(ctypes.c_void_p(0),mi)
import struct
print('monitor rc',struct.unpack_from('iiii',mi.raw,4+16),'work',struct.unpack_from('iiii',mi.raw,4+16+16))
