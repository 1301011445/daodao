import os, hashlib
A = 'F:/Daodao/src/_apk/assets'
B = 'F:/Daodao/src/桌面分身/_bundle'
files = ['ridef_10.png','ridefc10.png','ridefh10.png','ridefs10.png','ridefd10.png','ridefp10.png']
def md5(p):
    return hashlib.md5(open(p,'rb').read()).hexdigest()[:10]
for f in files:
    pa, pb = os.path.join(A,f), os.path.join(B,f)
    ea = os.path.exists(pa); eb = os.path.exists(pb)
    ha = md5(pa) if ea else '-'
    hb = md5(pb) if eb else '-'
    print(f, 'apk' if ea else 'NO-apk', ha, 'bundle' if eb else 'NO-bun', hb, 'SAME' if ha==hb else 'DIFF')
