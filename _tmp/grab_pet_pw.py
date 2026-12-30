# -*- coding: utf-8 -*-
"""用 PrintWindow(PW_RENDERFULLCONTENT) 抓分层窗口内容，抓不到再由 PIL 合成桌面底图"""
import ctypes, sys
from ctypes import wintypes
import numpy as np
from PIL import Image

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
                ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD)]

def find_pet(pid):
    found = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lparam):
        p = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == pid and user32.IsWindowVisible(hwnd):
            r = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            found.append((hwnd, r.left, r.top, r.right - r.left, r.bottom - r.top))
        return True
    user32.EnumWindows(cb, 0)
    return found

def grab_window(hwnd, w, h):
    hdc = user32.GetDC(0)
    mdc = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mdc, bmp)
    ok = user32.PrintWindow(hwnd, mdc, 2)  # PW_RENDERFULLCONTENT
    bi = BITMAPINFOHEADER()
    bi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bi.biWidth = w
    bi.biHeight = -h
    bi.biPlanes = 1
    bi.biBitCount = 32
    bi.biCompression = 0
    buf = (ctypes.c_ubyte * (w * h * 4))()
    gdi32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    arr = np.frombuffer(buf, dtype=np.uint8).reshape(h, w, 4).copy()
    img = Image.fromarray(arr[:, :, [2, 1, 0, 3]], "RGBA")
    gdi32.DeleteObject(bmp); gdi32.DeleteDC(mdc); user32.ReleaseDC(0, hdc)
    return ok, img

if __name__ == "__main__":
    pid = int(sys.argv[1]); out = sys.argv[2]
    wins = find_pet(pid)
    print(wins)
    for hwnd, x, y, w, h in wins:
        if w > 200 and h > 120:
            ok, img = grab_window(hwnd, w, h)
            a = np.array(img)
            print("PrintWindow ok=", ok, "alpha_max=", int(a[:, :, 3].max()), "nonzero_alpha=", int((a[:, :, 3] > 0).sum()))
            img.save(out)
            print("saved", out, w, h)
            break
