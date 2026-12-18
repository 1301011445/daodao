import ctypes, time, sys
ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
from PIL import ImageGrab
out=sys.argv[1] if len(sys.argv)>1 else r'F:\Daodao\_chk\real.png'
x0,y0,x1,y1=652,363,1222,715
im=ImageGrab.grab(bbox=(x0,y0,x1,y1), all_screens=True)
im.save(out); print('saved',out,im.size)