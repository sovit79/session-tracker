# sessiontracker 설치 — 링크 한 줄로 설치한다:
#   iwr https://raw.githubusercontent.com/sovit79/session-tracker/main/install.ps1 | iex
$ErrorActionPreference = "Stop"
$repo = "sovit79/session-tracker"
$root = Join-Path $env:LOCALAPPDATA "session-tracker"
$zip  = Join-Path $env:TEMP "sessiontracker.zip"

Write-Host "=== sessiontracker 설치 ==="

# 1) 저장소 받기 (git 있으면 clone, 없으면 zip)
New-Item -ItemType Directory -Force -Path $root | Out-Null
$src = Join-Path $root "src"
if (Get-Command git -ErrorAction SilentlyContinue) {
    if (Test-Path (Join-Path $src ".git")) {
        git -C $src pull --ff-only | Out-Null
    } else {
        git clone --depth 1 "https://github.com/$repo.git" $src | Out-Null
    }
} else {
    Invoke-WebRequest "https://codeload.github.com/$repo/zip/refs/heads/main" -OutFile $zip
    Expand-Archive $zip -DestinationPath $root -Force
    if (Test-Path $src) { Remove-Item $src -Recurse -Force }
    Move-Item (Join-Path $root "session-tracker-main") $src
}

# 2) 파이썬 찾기
$py = $null
$cands = @()
$g = Get-Command py -ErrorAction SilentlyContinue; if ($g) { $cands += (& py -3 -c "import sys;print(sys.executable)") }
$g = Get-Command python -ErrorAction SilentlyContinue; if ($g) { $cands += $g.Source }
$cands += "C:\Python313\python.exe"
$cands += (Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe")
$cands += (Join-Path $env:LOCALAPPDATA "hermes\tools\python-3.14.9+20261021-win32-x64\python3.exe")
foreach ($c in $cands) { if ($c -and (Test-Path "$c")) { $py = "$c"; break } }
if (-not $py) { throw "python 을 찾지 못했다 — https://python.org 에서 설치 후 재실행" }
Write-Host "python: $py"

# 3) 첫 동기화 + 30분 스케줄 등록
$env:PYTHONPATH = $src
& $py -X utf8 -m sessiontracker install
if ($LASTEXITCODE -ne 0) { throw "sessiontracker install 실패 ($LASTEXITCODE)" }

# 4) PATH 등록 (shim 폴더 — 데이터 위치는 도구가 답하게 한다, UTF-8 출력 주의)
$prevEnc = [Console]::OutputEncoding
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$data = (& $py -X utf8 -m sessiontracker path | Select-Object -Last 1).Trim()
[Console]::OutputEncoding = $prevEnc
$bin = Join-Path $data "bin"
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($userPath -notlike "*$bin*") {
    [Environment]::SetEnvironmentVariable("Path", "$userPath;$bin", "User")
    Write-Host "PATH 추가: $bin  (새 터미널부터 sessiontracker 명령 사용 가능)"
}
Write-Host ""
Write-Host "완료. 확인: sessiontracker status"
