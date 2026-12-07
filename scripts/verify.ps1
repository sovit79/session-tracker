# 검증 — 설치 후 이 스크립트 한 번이면 왕복 확인이 끝난다.
$ErrorActionPreference = "Stop"
$fail = 0
Write-Host "=== sessiontracker verify ==="

$bin = Join-Path $env:USERPROFILE "session-tracker\bin"
$st = Join-Path $bin "sessiontracker.cmd"
if (-not (Test-Path $st)) { Write-Host "[FAIL] shim 없음: $st"; $fail = 1 } else { Write-Host "[OK] shim: $st" }

& $st sync
if ($LASTEXITCODE -ne 0) { Write-Host "[FAIL] sync 종료코드 $LASTEXITCODE"; $fail = 1 }

$months = Get-ChildItem (Join-Path $env:USERPROFILE "session-tracker\months\*.md") -ErrorAction SilentlyContinue
if (-not $months) { Write-Host "[FAIL] 월 파일 0개"; $fail = 1 }
else { Write-Host ("[OK] 월 파일 {0}개: {1}" -f $months.Count, (($months | ForEach-Object { $_.BaseName }) -join ", ")) }

$cur = Get-Date -Format "yyyy-MM"
$curFile = Join-Path $env:USERPROFILE "session-tracker\months\$cur.md"
if (Test-Path $curFile) {
    $n = (Select-String -Path $curFile -Pattern "^### " ).Count
    Write-Host "[OK] $cur 세션 $n 개"
    if ($n -eq 0) { $fail = 1 }
} else { Write-Host "[FAIL] 이번 달 파일 없음: $curFile"; $fail = 1 }

$t = schtasks /query /tn SessionTracker-Sync 2>&1
if ($LASTEXITCODE -eq 0) { Write-Host "[OK] 30분 작업 등록됨" } else { Write-Host "[FAIL] 스케줄 작업 없음 — sessiontracker install 재실행"; $fail = 1 }

$resume = Select-String -Path $curFile -Pattern "^- 재개: ``" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($resume) { Write-Host "[OK] 재개 명령 샘플: $($resume.Line.Trim())" } else { Write-Host "[WARN] 재개 명령 라인 없음"; }

if ($fail -eq 0) { Write-Host "`n통과 — sessiontracker 명령을 바로 쓸 수 있다." }
exit $fail
