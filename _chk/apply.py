import os, shutil
root=r'F:\Daodao'; bak=os.path.join(root,'_bak'); os.makedirs(bak,exist_ok=True)
# backup key sources
for p,name in [(os.path.join(root,'src','桌面分身','pet.cs'),'pet_20261218_高标准武器前.cs.bak'),
               (os.path.join(root,'道-随身版.html'),'道-随身版_20261218_高标准武器前.html.bak'),
               (os.path.join(root,'src','_apk','assets','dao.html'),'dao_20261218_高标准武器前.html.bak')]:
    dst=os.path.join(bak,name)
    if not os.path.exists(dst): shutil.copy2(p,dst)
# copy derived single assets
for src,dst in [('single_hira.png','weapon_hiramekarei_single.png'),('single_kiba.png','weapon_kiba_single.png')]:
    shutil.copy2(os.path.join(root,'_chk',src), os.path.join(root,'武器系统','素材',dst))
# pet.cs
p=os.path.join(root,'src','桌面分身','pet.cs'); s=open(p,encoding='utf-8').read()
old_ax='static readonly float[] WPN_AX = { 0.7326f, 0.7292f, 0.7197f, 0.7378f, 0.7108f, 0.7278f, 0.6452f, 0.7532f, 0.7143f, 0.7537f, 0.7580f, 0.8482f, 0.6893f, 0.7536f };'
new_ax='static readonly float[] WPN_AX = { 0.7326f, 0.3900f, 0.5500f, 0.7378f, 0.7108f, 0.7278f, 0.6452f, 0.7532f, 0.6900f, 0.7537f, 0.4600f, 0.8482f, 0.6893f, 0.7536f };'
old_ay='static readonly float[] WPN_AY = { 0.5400f, 0.5601f, 0.5391f, 0.5255f, 0.5092f, 0.5242f, 0.5195f, 0.5349f, 0.5455f, 0.5157f, 0.5352f, 0.5455f, 0.5509f, 0.5349f };'
new_ay='static readonly float[] WPN_AY = { 0.5400f, 0.4400f, 0.3650f, 0.5255f, 0.5092f, 0.5242f, 0.5195f, 0.5349f, 0.5250f, 0.5157f, 0.4250f, 0.5455f, 0.5509f, 0.5349f };'
old_gx='static readonly float[] WPN_GX = { 0.79f, 0.32f, 0.44f, 0.20f, 0.50f, 0.53f, 0.20f, 0.29f, 0.73f, 0.77f, 0.75f, 0.82f, 0.80f, 0.84f, 0.70f, 0.24f, 0.16f, 0.88f, 0.15f };'
new_gx='static readonly float[] WPN_GX = { 0.79f, 0.24f, 0.375f, 0.20f, 0.50f, 0.53f, 0.20f, 0.29f, 0.73f, 0.77f, 0.75f, 0.50f, 0.66f, 0.73f, 0.70f, 0.24f, 0.16f, 0.84f, 0.15f };'
old_gy='static readonly float[] WPN_GY = { 0.19f, 0.30f, 0.69f, 0.28f, 0.75f, 0.55f, 0.25f, 0.69f, 0.21f, 0.24f, 0.20f, 0.80f, 0.78f, 0.72f, 0.27f, 0.76f, 0.29f, 0.11f, 0.79f };'
new_gy='static readonly float[] WPN_GY = { 0.19f, 0.17f, 0.65f, 0.28f, 0.75f, 0.55f, 0.25f, 0.69f, 0.21f, 0.24f, 0.20f, 0.90f, 0.88f, 0.60f, 0.27f, 0.76f, 0.29f, 0.18f, 0.79f };'
old_rot='static readonly float[] WPN_ROT = { -53f, 30f, 15f, 25f, -150f, -30f, 35f, 113f, -57f, -56f, -56f, -151f, -160f, -130f, -57f, -45f, 44f, -55f, 124f };'
new_rot='static readonly float[] WPN_ROT = { -53f, 30f, -15f, 50f, -150f, -30f, 35f, 113f, -57f, -56f, -56f, 170f, 170f, -125f, -57f, 193f, 44f, -55f, 124f };'
for a,b in [(old_ax,new_ax),(old_ay,new_ay),(old_gx,new_gx),(old_gy,new_gy),(old_rot,new_rot)]:
    assert a in s, a[:40]
    s=s.replace(a,b,1)
old_path='''    string p = Path.Combine(d, "武器系统", "素材", "weapon_" + id + ".png");
    if (File.Exists(p)) return p;'''
new_path='''    string pSingle = Path.Combine(d, "武器系统", "素材", "weapon_" + id + "_single.png");
    if (File.Exists(pSingle)) return pSingle;
    string p = Path.Combine(d, "武器系统", "素材", "weapon_" + id + ".png");
    if (File.Exists(p)) return p;'''
assert old_path in s
s=s.replace(old_path,new_path,1)
old_cmt='// 2026-12-18 武器姿势重做：每件武器按自身图案定握点与垂手角度（索引同 WPN_NAMES）'
if old_cmt in s: s=s.replace(old_cmt,'// 2026-12-18 武器姿势高标准版：按角色真实手位 + 每件武器握点/角度/单剑化（索引同 WPN_NAMES）',1)
open(p,'w',encoding='utf-8',newline='').write(s)
# html files
for fp in [os.path.join(root,'道-随身版.html'), os.path.join(root,'src','_apk','assets','dao.html')]:
    h=open(fp,encoding='utf-8').read()
    h=h.replace('var WPN_AX = [0.7326,0.7292,0.7197,0.7378,0.7108,0.7278,0.6452,0.7532,0.7143,0.7537,0.758,0.8482,0.6893,0.7536];',
                'var WPN_AX = [0.7326,0.39,0.55,0.7378,0.7108,0.7278,0.6452,0.7532,0.69,0.7537,0.46,0.8482,0.6893,0.7536];')
    h=h.replace('var WPN_AY = [0.54,0.5601,0.5391,0.5255,0.5092,0.5242,0.5195,0.5349,0.5455,0.5157,0.5352,0.5455,0.5509,0.5349];',
                'var WPN_AY = [0.54,0.44,0.365,0.5255,0.5092,0.5242,0.5195,0.5349,0.525,0.5157,0.425,0.5455,0.5509,0.5349];')
    h=h.replace('// 2026-12-18 武器姿势重做：握柄点 (0.79,0.19) 落在手心，剑身自然垂下（GDI 同为顺时针 -53°）',
                '// 2026-12-18 武器姿势高标准版：角色真实手位对齐，握柄点 (0.79,0.19) 落在手心，剑身自然垂下（GDI 同为顺时针 -53°）')
    open(fp,'w',encoding='utf-8',newline='').write(h)
print('PATCH_OK')
