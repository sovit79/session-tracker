# 검증 — 설치 후 이 스크립트 한 번이면 왕복 확인이 끝난다.
$ErrorActionPreference = "Stop"
$fail = 0
Write-Host "=== sessiontracker verify ==="

$stCmd = Get-Command sessiontracker -ErrorAction SilentlyContinue
if ($stCmd) { $st = $stCmd.Source }
else {
    $st = Join-Path ([Environment]::GetFolderPath('Desktop')) "session-tracker\bin\sessiontracker.cmd"
    if (-not (Test-Path $st)) { $st = Join-Path $env:USERPROFILE "session-tracker\bin\sessiontracker.cmd" }
}
if (-not (Test-Path $st)) { Write-Host "[FAIL] shim 없음 — install.ps1 실행"; exit 1 }
Write-Host "[OK] shim: $st"
$prevEnc = [Console]::OutputEncoding
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$DATA = (& $st path | Select-Object -Last 1).Trim()
[Console]::OutputEncoding = $prevEnc
Write-Host "[OK] 데이터: $DATA"

& $st sync
if ($LASTEXITCODE -ne 0) { Write-Host "[FAIL] sync 종료코드 $LASTEXITCODE"; $fail = 1 }

$months = Get-ChildItem (Join-Path $DATA "*\*.md") -ErrorAction SilentlyContinue
if (-not $months) { Write-Host "[FAIL] 월 파일 0개"; $fail = 1 }
else { Write-Host ("[OK] 월 파일 {0}개: {1}" -f $months.Count, (($months | ForEach-Object { ($_.FullName -replace [regex]::Escape($DATA), '') }) | Select-Object -First 6)) }

$cur = Get-Date -Format "yyyy-MM"
$curFiles = @(Get-ChildItem (Join-Path $DATA "*\$cur.md") -ErrorAction SilentlyContinue)
if ($curFiles.Count -gt 0) {
    $n = 0; foreach ($cf in $curFiles) { $n += (Select-String -Path $cf.FullName -Pattern "^### ").Count }
    Write-Host "[OK] $cur 세션 $n 개 ($($curFiles.Count)개 에이전트 파일)"
    if ($n -eq 0) { $fail = 1 }
} else { Write-Host "[WARN] 이번 달 세션 아직 없음 ($DATA\*\$cur.md)" }

$t = schtasks /query /tn SessionTracker-Sync 2>&1
if ($LASTEXITCODE -eq 0) { Write-Host "[OK] 30분 작업 등록됨" } else { Write-Host "[FAIL] 스케줄 작업 없음 — sessiontracker install 재실행"; $fail = 1 }

if ($curFiles.Count -gt 0) {
    $sample = Select-String -Path $curFiles[0].FullName -Pattern "^- 재개: ``" | Select-Object -First 1
    if ($sample) { Write-Host "[OK] 재개 명령 샘플: $($sample.Line.Trim())" } else { Write-Host "[WARN] 재개 라인 없음" }
}

if ($fail -eq 0) { Write-Host "`n통과 — sessiontracker 명령을 바로 쓸 수 있다." }
exit $fail
