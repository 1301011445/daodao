p=r'F:\Daodao\src\_apk\assets\dao.html'; s=open(p,encoding='utf-8').read()
for key in ('WPN_AX =','WPN_AY =','-wpW *'):
    i=s.find(key); print('---',key); print(s[max(0,i-160):i+300])
