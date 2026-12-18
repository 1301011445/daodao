import winreg, json
k=winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\DaoPet',0,winreg.KEY_READ|winreg.KEY_SET_VALUE)
vals={}
for name in ('X','Y','PetMode','AutoPeek'):
    try: vals[name]=winreg.QueryValueEx(k,name)[0]
    except Exception: vals[name]=None
json.dump(vals,open(r'F:\Daodao\_chk\reg_saved.json','w'))
winreg.SetValueEx(k,'PetMode',0,winreg.REG_DWORD,0)
winreg.SetValueEx(k,'AutoPeek',0,winreg.REG_DWORD,0)
winreg.CloseKey(k); print('saved',vals)