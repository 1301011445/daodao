import ctypes, ctypes.wintypes as wt
from PIL import Image
u=ctypes.windll.user32; g=ctypes.windll.gdi32
u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
h=12452920
r=wt.RECT(); u.GetWindowRect(h,ctypes.byref(r)); w,hgt=r.right-r.left,r.bottom-r.top
print('visible',u.IsWindowVisible(h),'w,h',w,hgt,'style',hex(u.GetWindowLongW(h,-16)&0xffffffff),'ex',hex(u.GetWindowLongW(h,-20)&0xffffffff))
for flag in (0,1,2):
    hdc=u.GetDC(0); mdc=g.CreateCompatibleDC(hdc); bmp=g.CreateCompatibleBitmap(hdc,w,hgt); g.SelectObject(mdc,bmp)
    ok=u.PrintWindow(h,mdc,flag)
    class BIH(ctypes.Structure):
        _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
    bi=BIH(); bi.biSize=ctypes.sizeof(bi); bi.biWidth=w; bi.biHeight=-hgt; bi.biPlanes=1; bi.biBitCount=32
    buf=ctypes.create_string_buffer(w*hgt*4); g.GetDIBits(mdc,bmp,0,hgt,buf,ctypes.byref(bi),0)
    im=Image.frombuffer('RGBA',(w,hgt),buf.raw,'raw','BGRA',0,1).convert('RGB')
    ex=im.getextrema(); print('flag',flag,'ok',ok,'extrema',ex)
    im.save(rf'F:\Daodao\_chk\pw_{flag}.png')
    g.DeleteObject(bmp); g.DeleteDC(mdc); u.ReleaseDC(0,hdc)