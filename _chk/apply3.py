p=r'F:\Daodao\src\桌面分身\pet.cs'; s=open(p,encoding='utf-8').read()
old='''                if (rw > 0 && rh > 0)
                    SetWindowPos(this.Handle, IntPtr.Zero, rx, ry, rw, rh, 0x0004 | 0x0010 | 0x0040);'''
new='''                if (rw > 0 && rh > 0)
                {
                    // 2026-12-18 高标准：系统给的 DPI 建议矩形可能落在屏外（旧逻辑坐标被放大 1.5 倍），
                    // 先按目标屏工作区夹回整窗可见范围，再落位
                    Rectangle wad = Screen.FromHandle(this.Handle).WorkingArea;
                    if (rw > wad.Width) rw = wad.Width;
                    if (rh > wad.Height) rh = wad.Height;
                    if (rx + rw > wad.Right - 8) rx = wad.Right - rw - 8;
                    if (rx < wad.Left + 8) rx = wad.Left + 8;
                    if (ry + rh > wad.Bottom - 8) ry = wad.Bottom - rh - 8;
                    if (ry < wad.Top + 8) ry = wad.Top + 8;
                    SetWindowPos(this.Handle, IntPtr.Zero, rx, ry, rw, rh, 0x0004 | 0x0010 | 0x0040);
                }'''
assert old in s
s=s.replace(old,new,1)
open(p,'w',encoding='utf-8',newline='').write(s)
print('PATCH3_OK')
