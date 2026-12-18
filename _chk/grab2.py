import ctypes, ctypes.wintypes as wt, sys
u=ctypes.windll.user32; g=ctypes.windll.gdi32
u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
x0,y0,x1,y1=652,363,1222,715
w,h=x1-x0,y1-y0
hdc=u.GetDC(0); mdc=g.CreateCompatibleDC(hdc); bmp=g.CreateCompatibleBitmap(hdc,w,h); g.SelectObject(mdc,bmp)
g.BitBlt(mdc,0,0,w,h,hdc,x0,y0,0x00CC0020|0x40000000)
class BITMAPINFOHEADER(ctypes.Structure):
    _fields_=[('biSize',wt.DWORD),('biWidth',wt.LONG),('biHeight',wt.LONG),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('biXPelsPerMeter',wt.LONG),('biYPelsPerMeter',wt.LONG),('biClrUsed',wt.DWORD),('biClrImportant',wt.DWORD)]
bi=BITMAPINFOHEADER(); bi.biSize=ctypes.sizeof(bi); bi.biWidth=w; bi.biHeight=-h; bi.biPlanes=1; bi.biBitCount=32; bi.biCompression=0
buf=ctypes.create_string_buffer(w*h*4)
g.GetDIBits(mdc,bmp,0,h,buf,ctypes.byref(bi),0)
from PIL import Image
im=Image.frombuffer('RGBA',(w,h),buf.raw,'raw','BGRA',0,1).convert('RGB')
out=sys.argv[1] if len(sys.argv)>1 else r'F:\Daodao\_chk\real2.png'
im.save(out); print('saved',out)