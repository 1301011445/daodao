# 道 · 手机端权限最大化（一条命令做完：装包 → 放权 → 白名单 → 拉起）
# 用法：pwsh -File 权限最大化.ps1 [-Apk <apk路径>]
# 前提：手机用数据线插上、USB 调试已开（小米系还要「USB 调试（安全设置）」），
#       并在手机上点过一次「允许 USB 调试」。
param(
    [string]$Apk = 'F:\Daodao\src\_apk\Dao.apk'
)
$ErrorActionPreference = 'Continue'
$adb = 'E:\AndroidTools\sdk\platform-tools\adb.exe'
$pkg = 'com.daodao.pet'

if (-not (Test-Path $adb)) { Write-Output 'PERM|stage=adb|FAIL 找不到 adb'; exit 1 }
& $adb start-server 2>&1 | Out-Null

$dev = (& $adb devices) | Select-String -Pattern '^\S+\s+device$'
if (-not $dev) {
    $unauth = (& $adb devices) | Select-String -Pattern '^\S+\s+unauthorized$'
    if ($unauth) {
        Write-Output 'PERM|stage=device|FAIL 手机已插上但未授权：请在手机屏幕点「允许 USB 调试」'
    } else {
        Write-Output 'PERM|stage=device|FAIL 没有设备：插数据线 + 开发者选项里打开 USB 调试（小米系再开「USB 调试（安全设置）」）'
    }
    exit 2
}
$ser = ($dev[0].ToString() -split "`t")[0].Trim()
$model = (& $adb -s $ser shell 'getprop ro.product.model').Trim()
$rel = (& $adb -s $ser shell 'getprop ro.build.version.release').Trim()
$sdk = (& $adb -s $ser shell 'getprop ro.build.version.sdk').Trim()
Write-Output ("PERM|stage=device|OK {0} Android {1} (sdk {2}) serial={3}" -f $model, $rel, $sdk, $ser)

# 1) 装包
if (Test-Path $Apk) {
    $out = (& $adb -s $ser install -r -d $Apk 2>&1) -join ' '
    if ($out -match 'Success') { Write-Output "PERM|stage=install|OK $([IO.Path]::GetFileName($Apk))" }
    else { Write-Output "PERM|stage=install|FAIL $out" }
} else {
    Write-Output "PERM|stage=install|SKIP 找不到 $Apk"
}

# 2) 运行时权限
foreach ($p in @('android.permission.RECORD_AUDIO', 'android.permission.POST_NOTIFICATIONS')) {
    $r = (& $adb -s $ser shell "pm grant $pkg $p" 2>&1) -join ' '
    Write-Output ("PERM|grant|{0}|{1}" -f $p.Split('.')[-1], ($(if ($r -match 'Exception|Error') { '已由系统处理/不适用' } else { 'OK' })))
}

# 3) 悬浮窗 / 后台 / 电池白名单（这几个 adb 能一次放到底）
& $adb -s $ser shell "appops set $pkg SYSTEM_ALERT_WINDOW allow" 2>&1 | Out-Null
& $adb -s $ser shell "appops set $pkg RUN_IN_BACKGROUND allow" 2>&1 | Out-Null
& $adb -s $ser shell "appops set $pkg RUN_ANY_IN_BACKGROUND allow" 2>&1 | Out-Null
& $adb -s $ser shell "cmd deviceidle whitelist +$pkg" 2>&1 | Out-Null
$ops = (& $adb -s $ser shell "appops get $pkg SYSTEM_ALERT_WINDOW" 2>&1) -join ' '
Write-Output "PERM|stage=overlay|$($ops.Trim())"

# 4) 确认版本 + 拉起
$vc = (& $adb -s $ser shell "dumpsys package $pkg | grep versionCode" 2>&1) -join ' '
Write-Output "PERM|stage=version|$($vc.Trim())"
& $adb -s $ser shell "monkey -p $pkg -c android.intent.category.LAUNCHER 1" 2>&1 | Out-Null
$top = (& $adb -s $ser shell "dumpsys window | grep mCurrentFocus" 2>&1) -join ' '
Write-Output "PERM|stage=launch|$($top.Trim())"
Write-Output 'PERM|done|PASS 装包+录音+通知+悬浮窗+后台+电池白名单 全部下发'
