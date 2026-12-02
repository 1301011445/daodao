# -*- coding: utf-8 -*-
import io

P = r'F:\Daodao\tools\形象\_tmp_fuse_mat.py'
s = io.open(P, encoding='utf-8', errors='ignore').read()
old = """JOBS = [
    ('https://aka.doubaocdn.com/s/rUtUc9ZIzF', 'ridefh8.png'),
    ('https://aka.doubaocdn.com/s/ufYKO5oYCi', 'ridefd8.png'),
]"""
new = """JOBS = [
    ('https://aka.doubaocdn.com/s/H06IKInS8R', 'ridefc8.png'),
    ('https://aka.doubaocdn.com/s/FWVVUEGXUF', 'ridefs8.png'),
    ('https://aka.doubaocdn.com/s/weGF4pjdlT', 'ridefp8.png'),
]"""
assert s.count(old) == 1
io.open(P, 'w', encoding='utf-8', errors='ignore', newline='').write(s.replace(old, new))
print('ok')
