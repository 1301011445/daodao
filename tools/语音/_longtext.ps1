# 一次性测试：本机 SAPI 对不同长度中文整句合成的耗时与产物（每例新建合成器，避开 0 字节坑）
Add-Type -AssemblyName System.Speech
[Threading.Thread]::CurrentThread.CurrentUICulture = [Globalization.CultureInfo]::GetCultureInfo('zh-CN')
[Threading.Thread]::CurrentThread.CurrentCulture = [Globalization.CultureInfo]::GetCultureInfo('zh-CN')
$base = 'F:\Daodao\_lt'
if (-not (Test-Path $base)) { New-Item -ItemType Directory -Path $base | Out-Null }

$unit = '今天风从山口那边吹过来，带着一点草的味道，我坐在门槛上把鞋上的土磕干净，想着下午还要去地里看看水路有没有堵。'
$cases = @(
  @{ n = 'u1'; t = $unit },
  @{ n = 'u2'; t = ($unit + $unit) },
  @{ n = 'u3'; t = ($unit + $unit + $unit) },
  @{ n = 'u4'; t = ($unit + $unit + $unit + $unit) },
  @{ n = 'u6'; t = ($unit * 6) }
)
foreach ($c in $cases) {
  $p = Join-Path $base ($c.n + '.wav')
  if (Test-Path $p) { Remove-Item $p -Force }
  $sp = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $voice = 'default'
  try {
    try { $sp.SelectVoice('Microsoft Yaoyao'); $voice = 'Yaoyao' } catch { $voice = 'default' }
    $sp.Rate = 0
    $sp.SetOutputToWaveFile($p)
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $sp.Speak($c.t)
    $sw.Stop()
    $sp.SetOutputToNull()
  } finally { $sp.Dispose() }
  $bytes = if (Test-Path $p) { (Get-Item $p).Length } else { 0 }
  $secs = [Math]::Round(($bytes - 44) / (22050 * 2), 2)
  $ms = $sw.ElapsedMilliseconds
  $rtf = if ($secs -gt 0) { [Math]::Round($ms / 1000 / $secs, 3) } else { -1 }
  "CASE|{0}|voice={1}|字数={2}|耗时={3}ms|字节={4}|音频={5}s|RTF={6}" -f $c.n, $voice, $c.t.Length, $ms, $bytes, $secs, $rtf
}
'DONE'
