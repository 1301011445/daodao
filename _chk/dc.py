import ctypes, ctypes.wintypes as wt
from PIL import Image
u=ctypes.windll.user32; g=ctypes.windll.gdi32
u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
h=12452920; w,hgt=570,352
for srcname,src in [('win',u.GetDC(h)),('desk',u.GetDC(0))]:
    mdc=g.CreateCompatibleDC(src); bmp=g.CreateCompatibleBitmap(src,w,hgt); g.SelectObject(mdc,bmp)
    g.BitBlt(mdc,0,0,w,hgt,src,0,0,0x00CC0020|0x40000000)
    class BIH(ctypes.Structure):
        _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
    bi=BIH(); bi.biSize=ctypes.sizeof(bi); bi.biWidth=w; bi.biHeight=-hgt; bi.biPlanes=1; bi.biBitCount=32
    buf=ctypes.create_string_buffer(w*hgt*4); g.GetDIBits(mdc,bmp,0,hgt,buf,ctypes.byref(bi),0)
    im=Image.frombuffer('RGBA',(w,hgt),buf.raw,'raw','BGRA',0,1).convert('RGB'); print(srcname, im.getextrema()); im.save(rf'F:\Daodao\_chk\dc_{srcname}.png')
    g.DeleteObject(bmp); g.DeleteDC(mdc); u.ReleaseDC(h if srcname=='win' else 0,src)