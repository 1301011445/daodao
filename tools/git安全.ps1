# 程序版本：v0.1 | 2026-12-15 | git 安全封装：只做「锁没了才动」的 add/commit/push，并在提交后核对树文件数，防再次把 2 万文件记成删除
# 用法：powershell -NoProfile -File F:\Daodao\tools\git安全.ps1 -Message "提交说明" [-WaitSeconds 120]
param(
  [string]$Message = "自动提交",
  [int]$WaitSeconds = 120
)
$ErrorActionPreference = 'Continue'   # git 会把 warning 写到 stderr，Stop 会误判成致命错误
$git = 'E:\Git\cmd\git.exe'
$repo = 'F:\Daodao'
$locks = @("$repo\.git\index.lock", "$repo\.git\HEAD.lock", "$repo\.git\refs\heads\main.lock")

function Locks-Free {
  foreach ($l in $locks) { if (Test-Path $l) { return $false } }
  return $true
}

# 1) 等锁消失（自动备份会周期性占用锁，硬删会删到别人正在写的锁，坚决不删）
$deadline = (Get-Date).AddSeconds($WaitSeconds)
while (-not (Locks-Free) -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 800 }
if (-not (Locks-Free)) {
  $held = ($locks | Where-Object { Test-Path $_ }) -join ' , '
  "GIT_SAFE|LOCK_BUSY|held=$held|action=未做任何改动，等下一轮巡检或自动备份跑完再来"
  exit 2
}

# 2) 提交前先记树文件数，提交后对比，跌幅超过 5% 视为危险提交（上次 24,145 文件被记删除就是这样出的）
$before = (& $git -C $repo rev-parse --short HEAD).Trim()
$treeBefore = ((& $git -C $repo ls-tree -r --name-only HEAD | Measure-Object).Count)

& $git -C $repo add -A 2>$null
$staged = ((& $git -C $repo diff --cached --name-only | Measure-Object).Count)
if ($staged -eq 0) { "GIT_SAFE|NOTHING|HEAD=$before|无改动，跳过提交"; exit 0 }

& $git -C $repo -c user.name=Dao -c user.email=dao@local commit -m $Message 2>&1 | Out-Null
$after = (& $git -C $repo rev-parse --short HEAD).Trim()
$treeAfter = ((& $git -C $repo ls-tree -r --name-only HEAD | Measure-Object).Count)

$shrink = ($treeBefore -gt 0) -and (($treeAfter / [double]$treeBefore) -lt 0.95)
if ($shrink) {
  "GIT_SAFE|TREE_SHRINK|before=$treeBefore after=$treeAfter|已提交 $after 但树变瘦，立刻 git reset --soft $before 并查为什么读不到文件"
  exit 3
}

& $git -C $repo push origin main 2>&1 | Out-Null
$remote = ((& $git -C $repo ls-remote origin main 2>&1) -split "`t")[0]
$head = (& $git -C $repo rev-parse HEAD).Trim()
$sameBranch = $head.StartsWith($remote)
"GIT_SAFE|PASS|head=$after|files=$treeAfter|staged=$staged|push=$sameBranch|commit=$Message"
