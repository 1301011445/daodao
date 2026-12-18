import os
root=r'F:\Daodao'
for dp,dn,fn in os.walk(root):
    if any(x in dp for x in ('_bak','bin','obj','.git','素材')): continue
    for f in fn:
        if f.endswith(('.html','.cs','.js')):
            p=os.path.join(dp,f)
            try:
                s=open(p,encoding='utf-8',errors='ignore').read()
                if 'WPN_AX' in s: print(p, s.count('WPN_AX'))
            except: pass
