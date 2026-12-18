p=r'F:\Daodao\src\桌面分身\pet.cs'; s=open(p,encoding='utf-8').read()
old='''            if (tx != int.MinValue)
            {
                int ty = wr.Bottom - FullH;              // 脚踩在窗口底边那一线上'''
new='''            if (tx != int.MinValue)
            {
                // 2026-12-18 高标准：贴窗站位也必须整窗留在屏内，不能为躲前景窗把自己挤出屏幕
                int maxTx = wa.Right - FullW - 8;
                if (maxTx < wa.Left + 8) maxTx = wa.Left + 8;
                if (tx > maxTx) tx = maxTx;
                if (tx < wa.Left + 8) tx = wa.Left + 8;
                int ty = wr.Bottom - FullH;              // 脚踩在窗口底边那一线上'''
assert old in s
s=s.replace(old,new,1)
open(p,'w',encoding='utf-8',newline='').write(s)
print('PATCH2_OK')
