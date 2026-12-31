import io, os, shutil
SRC_GUIDE=r'F:\Daodao\引导页_src\index.html'
SRC_MAN=r'F:\Daodao\版本清单_src\index.html'
LAND=r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html'
LOCAL_MAN=r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\vermanifest\index.html'
OLD_EXE='https://aka.doubaocdn.com/s/vWX2VHdevr'
OLD_APK='https://aka.doubaocdn.com/s/5ISRcfVWc2'
NEW_EXE='https://aka.doubaocdn.com/s/AsGWMqylAI'
NEW_APK='https://aka.doubaocdn.com/s/10UPcN4tyU'
BAK=r'F:\Daodao\_bak\v256_20261231'
os.makedirs(BAK,exist_ok=True)
def backup(p):
    dst=os.path.join(BAK,os.path.basename(p)+'.bak_20261231_v256')
    if not os.path.exists(dst): shutil.copy2(p,dst)
def rep(s,old,new,cnt=1):
    assert s.count(old)==cnt,(old[:60],s.count(old),cnt)
    return s.replace(old,new,cnt)
def patch_guide(path):
    s=io.open(path,encoding='utf-8',newline='').read(); backup(path)
    s=rep(s,'data-ver="255"','data-ver="256"')
    s=rep(s,OLD_EXE,NEW_EXE); s=rep(s,OLD_APK,NEW_APK)
    s=rep(s,'道.exe · v2.55','道.exe · v2.56')
    s=rep(s,'道.apk · v2.55','道.apk · v2.56')
    s=rep(s,'版本 2.55 · 2026-12-31','版本 2.56 · 2026-12-31')
    io.open(path,'w',encoding='utf-8',newline='').write(s); print('patched',path,len(s))
def patch_manifest(path):
    s=io.open(path,encoding='utf-8',newline='').read(); backup(path)
    s=rep(s,'data-ver="255"','data-ver="256"')
    s=rep(s,OLD_EXE,NEW_EXE); s=rep(s,OLD_APK,NEW_APK)
    note=('<p>本次更新：2.56——画面统一：11 号机械少年不再显示黑底 Q 版机器人，改用成人比例机甲立绘；'
          '4 号恐龙少女、6 号蓝发少女停用画风不一致的旧动作图，恢复各自 3D 手办立绘；'
          '并重标 4/6/7/11 号武器手位，剑柄贴住右手掌心（手机端、电脑端同步）；更新于 2026-12-31。</p>\n')
    anchor='<p>本次更新：2.55——'
    assert s.count(anchor)==1
    s=s.replace(anchor,note+anchor,1)
    s=rep(s,'当前版本号：255（电脑 46354944 字节，手机 65144188 字节）','当前版本号：256（电脑 46354944 字节，手机 65144188 字节）')
    io.open(path,'w',encoding='utf-8',newline='').write(s); print('patched',path,len(s))
patch_guide(SRC_GUIDE); patch_guide(LAND); patch_manifest(SRC_MAN)
backup(LOCAL_MAN); shutil.copy2(SRC_MAN,LOCAL_MAN); print('synced',LOCAL_MAN)
