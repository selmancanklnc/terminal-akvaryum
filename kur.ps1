# terminal-akvaryum kurulumu (Windows)
#   powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/selmancanklnc/terminal-akvaryum/main/kur.ps1 | iex"
$ErrorActionPreference = "Stop"
$Repo = "selmancanklnc/terminal-akvaryum"

function Bilgi($Metin) { Write-Host "-> $Metin" -ForegroundColor Cyan }

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Bilgi "uv (Python paket yöneticisi) kuruluyor..."
    powershell -ExecutionPolicy ByPass -NoProfile -c "irm https://astral.sh/uv/install.ps1 | iex"
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}

# Prefer the released wheel: no git needed. Fall back to the main branch.
$Url = $null
try {
    $Release = Invoke-RestMethod "https://api.github.com/repos/$Repo/releases/latest"
    $Url = ($Release.assets | Where-Object { $_.name -like "*.whl" } | Select-Object -First 1).browser_download_url
} catch { }
if (-not $Url) { $Url = "git+https://github.com/$Repo" }

Bilgi "terminal-akvaryum kuruluyor..."
uv tool install --force "terminal-akvaryum @ $Url"
if ($LASTEXITCODE -ne 0) { throw "Kurulum başarısız oldu." }
uv tool update-shell | Out-Null

Write-Host ""
Write-Host "Kurulum tamam. Yeni bir terminal aç ve şunu yaz:" -ForegroundColor Green
Write-Host ""
Write-Host "    terminal-akvaryum"
Write-Host ""
Write-Host "Yardım: terminal-akvaryum -h   ·   Kaldırmak: terminal-akvaryum kaldir"
