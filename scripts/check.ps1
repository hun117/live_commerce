# 백엔드 테스트 + 프론트 빌드. 하나라도 실패하면 종료 코드 1.
$root = Split-Path $PSScriptRoot -Parent

Push-Location "$root\backend"
& "$root\.venv\Scripts\python.exe" -m pytest -q
$py = $LASTEXITCODE
Pop-Location

Push-Location "$root\frontend"
npm run build --silent
$fe = $LASTEXITCODE
Pop-Location

if ($py -ne 0 -or $fe -ne 0) { Write-Host "CHECK FAILED (pytest=$py, build=$fe)"; exit 1 }
Write-Host "CHECK OK"
